from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from pydantic import BaseModel
import sqlite3
import json
from datetime import datetime

from ..models import (
    EntryExitEvent, ZoneEvent, QueueEvent, BaseEvent, EventType
)
from ..database import get_connection
from ..services.anomaly_detector import AnomalyDetector

router = APIRouter(prefix="/api/v1/events", tags=["events"])

class GenericEvent(BaseModel):
    event_type: str
    payload: dict

@router.post("")
async def ingest_event(event: dict):
    """Ingest a single event."""
    conn = get_connection()
    cursor = conn.cursor()
    
    event_type = event.get("event_type")
    if not event_type:
        raise HTTPException(status_code=400, detail="Missing event_type")
        
    store_id = event.get("store_code") or event.get("store_id")
    camera_id = event.get("camera_id")
    timestamp = event.get("event_timestamp") or event.get("event_time") or datetime.utcnow().isoformat()
    
    try:
        # Insert into raw events
        cursor.execute(
            "INSERT INTO events (event_type, payload, store_id, camera_id, event_timestamp) VALUES (?, ?, ?, ?, ?)",
            (event_type, json.dumps(event), store_id, camera_id, timestamp)
        )
        
        # Insert into specific tables based on type
        if event_type in ("entry", "exit"):
            cursor.execute("""
                INSERT INTO entry_exit_events 
                (event_type, id_token, store_code, camera_id, event_timestamp, is_staff, gender_pred, age_pred, age_bucket, is_face_hidden, group_id, group_size)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                event_type, event.get("id_token"), event.get("store_code"), camera_id,
                timestamp, int(event.get("is_staff", False)),
                event.get("gender_pred"), event.get("age_pred"), event.get("age_bucket"),
                int(event.get("is_face_hidden", False)), event.get("group_id"), event.get("group_size")
            ))
            
        elif event_type in ("zone_entered", "zone_exited"):
            cursor.execute("""
                INSERT INTO zone_events 
                (event_type, track_id, store_id, camera_id, zone_id, zone_name, zone_type, is_revenue_zone, event_time, zone_hotspot_x, zone_hotspot_y, gender, age, age_bucket)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                event_type, event.get("track_id"), store_id, camera_id,
                event.get("zone_id"), event.get("zone_name"), event.get("zone_type"),
                event.get("is_revenue_zone", "No"), timestamp,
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
                store_id, camera_id, event.get("zone_id"),
                event.get("zone_name"), event.get("zone_type", "BILLING"),
                event.get("is_revenue_zone", "Yes"), event.get("queue_join_ts"),
                event.get("queue_served_ts"), event.get("queue_exit_ts"),
                event.get("wait_seconds", 0), event.get("queue_position_at_join", 1),
                int(event.get("abandoned", False)),
                event.get("zone_hotspot_x", 0), event.get("zone_hotspot_y", 0),
                event.get("gender"), event.get("age"), event.get("age_bucket")
            ))
            
        conn.commit()
        
        # Trigger anomaly detection (async in real life, sync here for demo)
        # AnomalyDetector.detect_anomalies() 
        
        return {"status": "success", "event_id": cursor.lastrowid}
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        conn.close()

@router.get("")
async def get_events(limit: int = 100, event_type: Optional[str] = None):
    """Retrieve raw events."""
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT id, event_type, payload, event_timestamp FROM events"
    params = []
    if event_type:
        query += " WHERE event_type = ?"
        params.append(event_type)
        
    query += " ORDER BY event_timestamp DESC LIMIT ?"
    params.append(limit)
    
    rows = cursor.execute(query, params).fetchall()
    events = []
    for r in rows:
        events.append({
            "id": r["id"],
            "type": r["event_type"],
            "timestamp": r["event_timestamp"],
            "payload": json.loads(r["payload"])
        })
        
    conn.close()
    return events
