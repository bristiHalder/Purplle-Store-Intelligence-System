import json
import requests
from datetime import datetime

class EventEmitter:
    def __init__(self, api_url: str = "http://localhost:8000/api/v1/events"):
        self.api_url = api_url
        
    def emit(self, event_type: str, store_id: str, camera_id: str, payload: dict):
        """
        Emit a structured event to the backend API.
        """
        event = {
            "event_type": event_type,
            "store_id": store_id,
            "camera_id": camera_id,
            "event_time": datetime.utcnow().isoformat(),
            **payload
        }
        
        try:
            # Fire and forget
            requests.post(self.api_url, json=event, timeout=1)
            # print(f"Emitted {event_type} for track {payload.get('track_id')}")
        except Exception as e:
            # Silently fail in demo or log
            pass
