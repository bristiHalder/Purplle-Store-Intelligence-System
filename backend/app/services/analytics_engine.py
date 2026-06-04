"""
Analytics engine — computes footfall, dwell times, conversion funnels,
queue stats, demographics, heatmaps, and POS correlation.
"""

import json
import sqlite3
from datetime import datetime, timedelta
from collections import defaultdict
from ..database import get_connection


class AnalyticsEngine:
    """Stateless analytics engine that queries the event store."""

    @staticmethod
    def get_footfall(store_id: str = None, date: str = None) -> dict:
        conn = get_connection()
        cursor = conn.cursor()

        where_clauses = []
        params = []
        if store_id:
            where_clauses.append("store_code = ?")
            params.append(store_id)

        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

        # Total entries/exits
        entries = cursor.execute(
            f"SELECT COUNT(*) FROM entry_exit_events {where_sql} AND event_type = 'entry'" if where_clauses
            else "SELECT COUNT(*) FROM entry_exit_events WHERE event_type = 'entry'"
        ).fetchone()[0]

        exits = cursor.execute(
            f"SELECT COUNT(*) FROM entry_exit_events {where_sql} AND event_type = 'exit'" if where_clauses
            else "SELECT COUNT(*) FROM entry_exit_events WHERE event_type = 'exit'"
        ).fetchone()[0]

        # Staff vs visitor
        staff = cursor.execute(
            "SELECT COUNT(*) FROM entry_exit_events WHERE event_type = 'entry' AND is_staff = 1"
        ).fetchone()[0]

        visitors = entries - staff

        # Hourly breakdown
        rows = cursor.execute("""
            SELECT substr(event_timestamp, 12, 2) as hour, COUNT(*) as count
            FROM entry_exit_events WHERE event_type = 'entry'
            GROUP BY hour ORDER BY hour
        """).fetchall()

        hourly = [{"hour": r["hour"], "count": r["count"]} for r in rows]

        conn.close()
        return {
            "total_entries": entries,
            "total_exits": exits,
            "current_occupancy": max(0, entries - exits),
            "hourly_breakdown": hourly,
            "staff_count": staff,
            "visitor_count": visitors,
        }

    @staticmethod
    def get_dwell_times(zone_id: str = None) -> dict:
        conn = get_connection()
        cursor = conn.cursor()

        # Match zone_entered with zone_exited events
        query = """
            SELECT
                e.zone_id, e.zone_name, e.zone_type,
                e.event_time as enter_time,
                x.event_time as exit_time,
                e.gender, e.age, e.age_bucket
            FROM zone_events e
            JOIN zone_events x ON e.track_id = x.track_id AND e.zone_id = x.zone_id
            WHERE e.event_type = 'zone_entered' AND x.event_type = 'zone_exited'
        """
        if zone_id:
            query += " AND e.zone_id = ?"
            rows = cursor.execute(query, (zone_id,)).fetchall()
        else:
            rows = cursor.execute(query).fetchall()

        zone_stats = defaultdict(lambda: {"zone_name": "", "zone_type": "", "dwells": [], "total_seconds": 0})

        for row in rows:
            try:
                fmt = "%Y-%m-%dT%H:%M:%S.%f"
                enter = datetime.strptime(row["enter_time"], fmt)
                exit_ = datetime.strptime(row["exit_time"], fmt)
                dwell = (exit_ - enter).total_seconds()
            except (ValueError, TypeError):
                dwell = 0

            zid = row["zone_id"]
            zone_stats[zid]["zone_name"] = row["zone_name"]
            zone_stats[zid]["zone_type"] = row["zone_type"]
            zone_stats[zid]["dwells"].append(dwell)
            zone_stats[zid]["total_seconds"] += dwell

        result = []
        all_dwells = []
        for zid, stats in zone_stats.items():
            dwells = stats["dwells"]
            all_dwells.extend(dwells)
            avg = sum(dwells) / len(dwells) if dwells else 0
            result.append({
                "zone_id": zid,
                "zone_name": stats["zone_name"],
                "zone_type": stats["zone_type"],
                "avg_dwell_seconds": round(avg, 1),
                "max_dwell_seconds": round(max(dwells), 1) if dwells else 0,
                "min_dwell_seconds": round(min(dwells), 1) if dwells else 0,
                "visit_count": len(dwells),
                "total_dwell_seconds": round(stats["total_seconds"], 1),
            })

        conn.close()
        return {
            "zone_stats": result,
            "average_dwell_seconds": round(sum(all_dwells) / len(all_dwells), 1) if all_dwells else 0,
            "max_dwell_seconds": round(max(all_dwells), 1) if all_dwells else 0,
            "min_dwell_seconds": round(min(all_dwells), 1) if all_dwells else 0,
        }

    @staticmethod
    def get_conversion_funnel(store_id: str = None) -> dict:
        conn = get_connection()
        cursor = conn.cursor()

        total_entries = cursor.execute(
            "SELECT COUNT(*) FROM entry_exit_events WHERE event_type = 'entry' AND is_staff = 0"
        ).fetchone()[0]

        # Unique visitors who browsed zones
        browsed = cursor.execute(
            "SELECT COUNT(DISTINCT track_id) FROM zone_events WHERE event_type = 'zone_entered'"
        ).fetchone()[0]

        # Reached queue
        reached_queue = cursor.execute(
            "SELECT COUNT(DISTINCT track_id) FROM queue_events"
        ).fetchone()[0]

        # Completed purchase
        completed = cursor.execute(
            "SELECT COUNT(DISTINCT track_id) FROM queue_events WHERE event_type = 'queue_completed'"
        ).fetchone()[0]

        conversion_rate = round((completed / total_entries * 100), 1) if total_entries > 0 else 0

        funnel_stages = [
            {"stage": "Entry", "count": total_entries, "percentage": 100},
            {"stage": "Browsed Zones", "count": browsed,
             "percentage": round(browsed / total_entries * 100, 1) if total_entries > 0 else 0},
            {"stage": "Joined Queue", "count": reached_queue,
             "percentage": round(reached_queue / total_entries * 100, 1) if total_entries > 0 else 0},
            {"stage": "Purchase", "count": completed,
             "percentage": round(completed / total_entries * 100, 1) if total_entries > 0 else 0},
        ]

        conn.close()
        return {
            "total_entries": total_entries,
            "browsed_zones": browsed,
            "reached_queue": reached_queue,
            "completed_purchase": completed,
            "conversion_rate": conversion_rate,
            "funnel_stages": funnel_stages,
        }

    @staticmethod
    def get_queue_analytics() -> dict:
        conn = get_connection()
        cursor = conn.cursor()

        events = cursor.execute("SELECT * FROM queue_events ORDER BY queue_join_ts").fetchall()

        total = len(events)
        waits = [e["wait_seconds"] for e in events]
        abandoned = sum(1 for e in events if e["abandoned"])

        queue_list = []
        for e in events:
            queue_list.append({
                "queue_event_id": e["queue_event_id"],
                "event_type": e["event_type"],
                "track_id": e["track_id"],
                "wait_seconds": e["wait_seconds"],
                "abandoned": bool(e["abandoned"]),
                "queue_position": e["queue_position_at_join"],
                "gender": e["gender"],
                "age": e["age"],
                "join_time": e["queue_join_ts"],
                "exit_time": e["queue_exit_ts"],
            })

        conn.close()
        return {
            "total_queue_events": total,
            "avg_wait_seconds": round(sum(waits) / len(waits), 1) if waits else 0,
            "max_wait_seconds": max(waits) if waits else 0,
            "abandonment_rate": round(abandoned / total * 100, 1) if total > 0 else 0,
            "queue_events": queue_list,
        }

    @staticmethod
    def get_demographics() -> dict:
        conn = get_connection()
        cursor = conn.cursor()

        # Gender distribution
        gender_rows = cursor.execute("""
            SELECT gender_pred, COUNT(*) as count
            FROM entry_exit_events
            WHERE event_type = 'entry' AND is_staff = 0
            GROUP BY gender_pred
        """).fetchall()

        gender_dist = {r["gender_pred"] or "Unknown": r["count"] for r in gender_rows}

        # Age distribution
        age_rows = cursor.execute("""
            SELECT age_bucket, COUNT(*) as count
            FROM entry_exit_events
            WHERE event_type = 'entry' AND is_staff = 0
            GROUP BY age_bucket
        """).fetchall()

        age_dist = {r["age_bucket"] or "Unknown": r["count"] for r in age_rows}

        total = cursor.execute(
            "SELECT COUNT(*) FROM entry_exit_events WHERE event_type = 'entry' AND is_staff = 0"
        ).fetchone()[0]

        conn.close()
        return {
            "gender_distribution": gender_dist,
            "age_distribution": age_dist,
            "total_visitors": total,
        }

    @staticmethod
    def get_heatmap() -> dict:
        conn = get_connection()
        cursor = conn.cursor()

        rows = cursor.execute("""
            SELECT zone_id, zone_name, zone_type,
                   AVG(zone_hotspot_x) as avg_x, AVG(zone_hotspot_y) as avg_y,
                   COUNT(*) as visit_count
            FROM zone_events
            WHERE event_type = 'zone_entered'
            GROUP BY zone_id
        """).fetchall()

        zones = []
        max_density = 0
        for r in rows:
            density = r["visit_count"]
            if density > max_density:
                max_density = density
            zones.append({
                "zone_id": r["zone_id"],
                "zone_name": r["zone_name"],
                "zone_type": r["zone_type"],
                "x": round(r["avg_x"], 1),
                "y": round(r["avg_y"], 1),
                "density": density,
            })

        conn.close()
        return {
            "zones": zones,
            "max_density": max_density,
        }

    @staticmethod
    def get_pos_correlation() -> dict:
        conn = get_connection()
        cursor = conn.cursor()

        # Total transactions and revenue
        stats = cursor.execute("""
            SELECT COUNT(DISTINCT order_id) as total_orders,
                   SUM(total_amount) as total_revenue,
                   AVG(total_amount) as avg_item_price
            FROM pos_transactions
        """).fetchone()

        total_transactions = stats["total_orders"]
        total_revenue = round(stats["total_revenue"] or 0, 2)

        # Basket size (items per order)
        basket = cursor.execute("""
            SELECT order_id, COUNT(*) as items, SUM(total_amount) as basket_total
            FROM pos_transactions GROUP BY order_id
        """).fetchall()

        avg_basket = round(sum(b["basket_total"] for b in basket) / len(basket), 2) if basket else 0

        # Brand breakdown
        brands = cursor.execute("""
            SELECT brand_name, COUNT(*) as item_count, SUM(total_amount) as revenue
            FROM pos_transactions
            GROUP BY brand_name
            ORDER BY revenue DESC
        """).fetchall()

        brand_list = [{"brand": b["brand_name"], "items": b["item_count"], "revenue": round(b["revenue"], 2)} for b in brands]

        # Hourly revenue
        hourly = cursor.execute("""
            SELECT substr(order_time, 1, 2) as hour, SUM(total_amount) as revenue, COUNT(DISTINCT order_id) as orders
            FROM pos_transactions GROUP BY hour ORDER BY hour
        """).fetchall()

        hourly_list = [{"hour": h["hour"], "revenue": round(h["revenue"], 2), "orders": h["orders"]} for h in hourly]

        # Conversion rate = unique orders / total entries
        total_entries = cursor.execute(
            "SELECT COUNT(*) FROM entry_exit_events WHERE event_type = 'entry' AND is_staff = 0"
        ).fetchone()[0]

        conversion = round(total_transactions / total_entries * 100, 1) if total_entries > 0 else 0

        conn.close()
        return {
            "total_transactions": total_transactions,
            "total_revenue": total_revenue,
            "avg_basket_size": avg_basket,
            "brand_breakdown": brand_list,
            "hourly_revenue": hourly_list,
            "conversion_rate": conversion,
        }

    @staticmethod
    def get_dashboard_summary() -> dict:
        footfall = AnalyticsEngine.get_footfall()
        conversion = AnalyticsEngine.get_conversion_funnel()
        queue = AnalyticsEngine.get_queue_analytics()
        demographics = AnalyticsEngine.get_demographics()
        pos = AnalyticsEngine.get_pos_correlation()
        heatmap = AnalyticsEngine.get_heatmap()
        dwell = AnalyticsEngine.get_dwell_times()

        # Recent events
        conn = get_connection()
        recent = conn.execute(
            "SELECT event_type, payload, event_timestamp FROM events ORDER BY event_timestamp DESC LIMIT 20"
        ).fetchall()
        recent_list = [{"event_type": r["event_type"], "timestamp": r["event_timestamp"], "data": json.loads(r["payload"])} for r in recent]

        # Anomaly count
        anomaly_count = conn.execute("SELECT COUNT(*) FROM anomalies WHERE resolved = 0").fetchone()[0]
        conn.close()

        return {
            "footfall": {
                "total_entries": footfall["total_entries"],
                "current_occupancy": footfall["current_occupancy"],
                "visitor_count": footfall["visitor_count"],
                "staff_count": footfall["staff_count"],
                "hourly_breakdown": footfall["hourly_breakdown"],
            },
            "conversion": {
                "rate": conversion["conversion_rate"],
                "funnel": conversion["funnel_stages"],
            },
            "queue": {
                "avg_wait": queue["avg_wait_seconds"],
                "max_wait": queue["max_wait_seconds"],
                "abandonment_rate": queue["abandonment_rate"],
                "total_events": queue["total_queue_events"],
            },
            "demographics": demographics,
            "anomaly_count": anomaly_count,
            "revenue": {
                "total": pos["total_revenue"],
                "avg_basket": pos["avg_basket_size"],
                "transactions": pos["total_transactions"],
                "top_brands": pos["brand_breakdown"][:5],
                "hourly": pos["hourly_revenue"],
            },
            "top_zones": dwell["zone_stats"][:5],
            "heatmap": heatmap,
            "recent_events": recent_list,
        }
