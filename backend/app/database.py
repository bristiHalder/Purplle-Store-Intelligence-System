"""
SQLite-based append-only event store.
Seeds from sample_events.jsonl and POS CSV on startup.
"""

import json
import csv
import os
import sqlite3
from pathlib import Path
from datetime import datetime

DB_PATH = Path(__file__).parent.parent / "store_intelligence.db"
DATA_DIR = Path(__file__).parent.parent.parent  # project root

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def init_db():
    """Create all tables and seed data."""
    conn = get_connection()
    cursor = conn.cursor()

    # ── Create Tables ──────────────────────────────────────────────
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            payload JSON NOT NULL,
            store_id TEXT,
            camera_id TEXT,
            event_timestamp TEXT NOT NULL,
            created_at TEXT DEFAULT (datetime('now')),
            INDEX_hash TEXT
        );

        CREATE TABLE IF NOT EXISTS entry_exit_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            id_token TEXT NOT NULL,
            store_code TEXT,
            camera_id TEXT,
            event_timestamp TEXT NOT NULL,
            is_staff INTEGER DEFAULT 0,
            gender_pred TEXT,
            age_pred INTEGER,
            age_bucket TEXT,
            is_face_hidden INTEGER DEFAULT 0,
            group_id TEXT,
            group_size INTEGER
        );

        CREATE TABLE IF NOT EXISTS zone_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            track_id INTEGER,
            store_id TEXT,
            camera_id TEXT,
            zone_id TEXT,
            zone_name TEXT,
            zone_type TEXT,
            is_revenue_zone TEXT DEFAULT 'No',
            event_time TEXT NOT NULL,
            zone_hotspot_x REAL,
            zone_hotspot_y REAL,
            gender TEXT,
            age INTEGER,
            age_bucket TEXT
        );

        CREATE TABLE IF NOT EXISTS queue_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            queue_event_id TEXT UNIQUE,
            event_type TEXT NOT NULL,
            track_id INTEGER,
            store_id TEXT,
            camera_id TEXT,
            zone_id TEXT,
            zone_name TEXT,
            zone_type TEXT DEFAULT 'BILLING',
            is_revenue_zone TEXT DEFAULT 'Yes',
            queue_join_ts TEXT,
            queue_served_ts TEXT,
            queue_exit_ts TEXT,
            wait_seconds INTEGER DEFAULT 0,
            queue_position_at_join INTEGER DEFAULT 1,
            abandoned INTEGER DEFAULT 0,
            zone_hotspot_x REAL,
            zone_hotspot_y REAL,
            gender TEXT,
            age INTEGER,
            age_bucket TEXT
        );

        CREATE TABLE IF NOT EXISTS pos_transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            order_date TEXT,
            order_time TEXT,
            store_id TEXT,
            product_id INTEGER,
            brand_name TEXT,
            total_amount REAL
        );

        CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_token TEXT,
            store_code TEXT,
            entry_time TEXT,
            exit_time TEXT,
            dwell_seconds REAL,
            zones_visited INTEGER DEFAULT 0,
            reached_queue INTEGER DEFAULT 0,
            made_purchase INTEGER DEFAULT 0,
            gender TEXT,
            age INTEGER,
            age_bucket TEXT,
            is_staff INTEGER DEFAULT 0,
            group_id TEXT
        );

        CREATE TABLE IF NOT EXISTS anomalies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            anomaly_type TEXT NOT NULL,
            severity TEXT DEFAULT 'medium',
            description TEXT,
            details JSON,
            store_id TEXT,
            detected_at TEXT DEFAULT (datetime('now')),
            resolved INTEGER DEFAULT 0
        );

        CREATE INDEX IF NOT EXISTS idx_events_type ON events(event_type);
        CREATE INDEX IF NOT EXISTS idx_events_store ON events(store_id);
        CREATE INDEX IF NOT EXISTS idx_events_ts ON events(event_timestamp);
        CREATE INDEX IF NOT EXISTS idx_entry_exit_token ON entry_exit_events(id_token);
        CREATE INDEX IF NOT EXISTS idx_zone_events_zone ON zone_events(zone_id);
        CREATE INDEX IF NOT EXISTS idx_queue_events_store ON queue_events(store_id);
        CREATE INDEX IF NOT EXISTS idx_pos_store ON pos_transactions(store_id);
        CREATE INDEX IF NOT EXISTS idx_sessions_store ON sessions(store_code);
    """)

    conn.commit()

    # Check if data already seeded
    count = cursor.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    if count == 0:
        seed_sample_events(conn)
        seed_pos_transactions(conn)
        build_sessions(conn)

    conn.close()


def seed_sample_events(conn: sqlite3.Connection):
    """Load sample_events.jsonl into the database."""
    sample_file = DATA_DIR / "sample_eventsbe42122.jsonl"
    if not sample_file.exists():
        print(f"Warning: {sample_file} not found, skipping seed")
        return

    cursor = conn.cursor()
    with open(sample_file, "r") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            event = json.loads(line)
            event_type = event.get("event_type", "")

            # Determine store_id and timestamp
            store_id = event.get("store_code") or event.get("store_id", "")
            timestamp = event.get("event_timestamp") or event.get("event_time", "")

            # Insert into generic events table
            cursor.execute(
                "INSERT INTO events (event_type, payload, store_id, camera_id, event_timestamp) VALUES (?, ?, ?, ?, ?)",
                (event_type, json.dumps(event), store_id, event.get("camera_id", ""), timestamp)
            )

            # Insert into specific tables
            if event_type in ("entry", "exit"):
                cursor.execute("""
                    INSERT INTO entry_exit_events
                    (event_type, id_token, store_code, camera_id, event_timestamp, is_staff, gender_pred, age_pred, age_bucket, is_face_hidden, group_id, group_size)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    event_type, event.get("id_token"), event.get("store_code"), event.get("camera_id"),
                    event.get("event_timestamp"), int(event.get("is_staff", False)),
                    event.get("gender_pred"), event.get("age_pred"), event.get("age_bucket"),
                    int(event.get("is_face_hidden", False)), event.get("group_id"), event.get("group_size")
                ))

            elif event_type in ("zone_entered", "zone_exited"):
                cursor.execute("""
                    INSERT INTO zone_events
                    (event_type, track_id, store_id, camera_id, zone_id, zone_name, zone_type, is_revenue_zone, event_time, zone_hotspot_x, zone_hotspot_y, gender, age, age_bucket)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    event_type, event.get("track_id"), event.get("store_id"), event.get("camera_id"),
                    event.get("zone_id"), event.get("zone_name"), event.get("zone_type"),
                    event.get("is_revenue_zone", "No"), event.get("event_time"),
                    event.get("zone_hotspot_x"), event.get("zone_hotspot_y"),
                    event.get("gender"), event.get("age"), event.get("age_bucket")
                ))

            elif event_type in ("queue_completed", "queue_abandoned"):
                cursor.execute("""
                    INSERT INTO queue_events
                    (queue_event_id, event_type, track_id, store_id, camera_id, zone_id, zone_name, zone_type, is_revenue_zone, queue_join_ts, queue_served_ts, queue_exit_ts, wait_seconds, queue_position_at_join, abandoned, zone_hotspot_x, zone_hotspot_y, gender, age, age_bucket)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    event.get("queue_event_id"), event_type, event.get("track_id"),
                    event.get("store_id"), event.get("camera_id"), event.get("zone_id"),
                    event.get("zone_name"), event.get("zone_type", "BILLING"),
                    event.get("is_revenue_zone", "Yes"), event.get("queue_join_ts"),
                    event.get("queue_served_ts"), event.get("queue_exit_ts"),
                    event.get("wait_seconds", 0), event.get("queue_position_at_join", 1),
                    int(event.get("abandoned", False)),
                    event.get("zone_hotspot_x", 0), event.get("zone_hotspot_y", 0),
                    event.get("gender"), event.get("age"), event.get("age_bucket")
                ))

    conn.commit()
    print(f"Seeded events from {sample_file}")


def seed_pos_transactions(conn: sqlite3.Connection):
    """Load POS transaction CSV."""
    csv_file = DATA_DIR / "POS - sample transactionsb1e826f.csv"
    if not csv_file.exists():
        print(f"Warning: {csv_file} not found, skipping POS seed")
        return

    cursor = conn.cursor()
    with open(csv_file, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cursor.execute("""
                INSERT INTO pos_transactions (order_id, order_date, order_time, store_id, product_id, brand_name, total_amount)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                int(row["order_id"]), row["order_date"], row["order_time"],
                row["store_id"], int(row["product_id"]), row["brand_name"],
                float(row["total_amount"])
            ))

    conn.commit()
    print("Seeded POS transactions")


def build_sessions(conn: sqlite3.Connection):
    """Reconstruct visitor sessions from entry/exit events."""
    cursor = conn.cursor()

    # Get all entry events
    entries = cursor.execute(
        "SELECT * FROM entry_exit_events WHERE event_type = 'entry' ORDER BY event_timestamp"
    ).fetchall()

    for entry in entries:
        id_token = entry["id_token"]
        # Find matching exit
        exit_event = cursor.execute(
            "SELECT * FROM entry_exit_events WHERE event_type = 'exit' AND id_token = ? AND event_timestamp > ?",
            (id_token, entry["event_timestamp"])
        ).fetchone()

        entry_time = entry["event_timestamp"]
        exit_time = exit_event["event_timestamp"] if exit_event else None

        # Calculate dwell time
        dwell_seconds = 0
        if exit_time:
            try:
                fmt = "%Y-%m-%dT%H:%M:%S.%f"
                et = datetime.strptime(entry_time, fmt)
                xt = datetime.strptime(exit_time, fmt)
                dwell_seconds = (xt - et).total_seconds()
            except (ValueError, TypeError):
                dwell_seconds = 0

        # Count zones visited (approximate by track_id matching or time overlap)
        zones_visited = cursor.execute(
            "SELECT COUNT(DISTINCT zone_id) FROM zone_events WHERE store_id = ? AND event_time >= ? AND event_time <= ?",
            (entry["store_code"], entry_time, exit_time or "9999-12-31")
        ).fetchone()[0]

        # Check if reached queue
        reached_queue = 1 if cursor.execute(
            "SELECT COUNT(*) FROM queue_events WHERE store_id = ? AND queue_join_ts >= ? AND queue_join_ts <= ?",
            (entry["store_code"], entry_time, exit_time or "9999-12-31")
        ).fetchone()[0] > 0 else 0

        # Check if made purchase (completed queue without abandoning)
        made_purchase = 1 if cursor.execute(
            "SELECT COUNT(*) FROM queue_events WHERE store_id = ? AND event_type = 'queue_completed' AND queue_join_ts >= ? AND queue_join_ts <= ?",
            (entry["store_code"], entry_time, exit_time or "9999-12-31")
        ).fetchone()[0] > 0 else 0

        cursor.execute("""
            INSERT INTO sessions (id_token, store_code, entry_time, exit_time, dwell_seconds, zones_visited, reached_queue, made_purchase, gender, age, age_bucket, is_staff, group_id)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            id_token, entry["store_code"], entry_time, exit_time, dwell_seconds,
            zones_visited, reached_queue, made_purchase,
            entry["gender_pred"], entry["age_pred"], entry["age_bucket"],
            entry["is_staff"], entry["group_id"]
        ))

    conn.commit()
    print("Built visitor sessions")
