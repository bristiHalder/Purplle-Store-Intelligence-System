"""
Anomaly detection engine — analyzes events to identify suspicious patterns
such as dead zones, queue spikes, and suspicious behaviors.
"""

from ..database import get_connection

class AnomalyDetector:

    @staticmethod
    def detect_anomalies() -> list[dict]:
        """Run anomaly detection rules against the database."""
        anomalies = []
        conn = get_connection()
        cursor = conn.cursor()
        
        try:
            # 1. Dead Zones (Zones with 0 visits today)
            zones = cursor.execute("""
                SELECT DISTINCT zone_id, zone_name FROM zone_events
            """).fetchall()
            
            for z in zones:
                zone_id = z["zone_id"]
                count = cursor.execute(
                    "SELECT COUNT(*) FROM zone_events WHERE zone_id = ?",
                    (zone_id,)
                ).fetchone()[0]
                if count == 0:
                    anomalies.append({
                        "anomaly_type": "DEAD_ZONE",
                        "severity": "high",
                        "description": f"Zone {z['zone_name']} has 0 recorded visits.",
                        "details": {"zone_id": zone_id}
                    })

            # 2. Queue Spikes (Wait time > 5 minutes)
            long_queues = cursor.execute("""
                SELECT queue_event_id, wait_seconds, zone_name
                FROM queue_events
                WHERE wait_seconds > 300
            """).fetchall()

            for q in long_queues:
                anomalies.append({
                    "anomaly_type": "QUEUE_SPIKE",
                    "severity": "medium",
                    "description": f"Long wait time ({q['wait_seconds']}s) detected in {q['zone_name']}.",
                    "details": {"queue_event_id": q["queue_event_id"], "wait_seconds": q["wait_seconds"]}
                })
                
            # 3. Suspicious Exits (Dwell time < 10 seconds or 0 zones visited but joined queue)
            suspicious = cursor.execute("""
                SELECT id_token, dwell_seconds, zones_visited, reached_queue
                FROM sessions
                WHERE (dwell_seconds < 10 AND dwell_seconds > 0)
                   OR (zones_visited = 0 AND reached_queue = 1)
            """).fetchall()

            for s in suspicious:
                anomalies.append({
                    "anomaly_type": "SUSPICIOUS_BEHAVIOR",
                    "severity": "low",
                    "description": f"Suspicious session detected for token {s['id_token']}.",
                    "details": {
                        "id_token": s["id_token"],
                        "dwell_seconds": s["dwell_seconds"],
                        "zones_visited": s["zones_visited"]
                    }
                })

            # Store detected anomalies in DB (simple upsert based on description to avoid duplicates)
            for a in anomalies:
                exists = cursor.execute(
                    "SELECT COUNT(*) FROM anomalies WHERE description = ?",
                    (a["description"],)
                ).fetchone()[0]
                
                if not exists:
                    cursor.execute("""
                        INSERT INTO anomalies (anomaly_type, severity, description, details)
                        VALUES (?, ?, ?, ?)
                    """, (a["anomaly_type"], a["severity"], a["description"], str(a["details"])))
                    
            conn.commit()

        except Exception as e:
            print(f"Error detecting anomalies: {e}")
        finally:
            conn.close()

        return anomalies

    @staticmethod
    def get_anomalies(resolved: bool = False) -> list[dict]:
        """Fetch anomalies from the database."""
        conn = get_connection()
        cursor = conn.cursor()
        
        status = 1 if resolved else 0
        rows = cursor.execute(
            "SELECT id, anomaly_type, severity, description, details, detected_at FROM anomalies WHERE resolved = ? ORDER BY detected_at DESC",
            (status,)
        ).fetchall()
        
        anomalies = []
        for r in rows:
            anomalies.append({
                "id": r["id"],
                "type": r["anomaly_type"],
                "severity": r["severity"],
                "description": r["description"],
                "details": r["details"],
                "detected_at": r["detected_at"]
            })
            
        conn.close()
        return anomalies
