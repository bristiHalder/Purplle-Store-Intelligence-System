"""
Zone Manager for checking point-in-polygon and managing zone state.
"""

import supervision as sv
import numpy as np
from typing import Dict, List

class ZoneManager:
    def __init__(self, zones_config: List[dict]):
        self.zones = {}
        self.zone_polygons = {}
        
        for z in zones_config:
            zone_id = z["zone_id"]
            polygon = np.array(z["polygon"]) # List of [x, y] coordinates
            
            self.zones[zone_id] = z
            self.zone_polygons[zone_id] = sv.PolygonZone(polygon=polygon)
            
        # Store state to detect entered/exited transitions
        # {track_id: current_zone_id}
        self.track_state: Dict[int, str] = {}
        
    def process_detections(self, detections: sv.Detections) -> List[dict]:
        """
        Check detections against zones. Return a list of events to emit.
        """
        events = []
        
        # Current active track IDs in this frame
        current_tracks = set()
        
        # Get bottom-center point of bounding boxes (foot position)
        if len(detections) > 0 and detections.tracker_id is not None:
            # supervision format: [x1, y1, x2, y2]
            boxes = detections.xyxy
            bottom_center_x = (boxes[:, 0] + boxes[:, 2]) / 2
            bottom_center_y = boxes[:, 3]
            points = np.column_stack((bottom_center_x, bottom_center_y))
            
            for i, track_id in enumerate(detections.tracker_id):
                current_tracks.add(track_id)
                point = points[i]
                
                # Check which zone this point is in
                in_zone_id = None
                for zid, polygon_zone in self.zone_polygons.items():
                    # trigger() returns boolean array, we check index i (Wait, supervision 0.18 trigger takes Detections)
                    # For simplicity, we just use cv2 point polygon test, or supervision's trigger
                    # Actually polygon_zone.trigger(detections) returns a boolean mask.
                    mask = polygon_zone.trigger(detections)
                    if mask[i]:
                        in_zone_id = zid
                        break
                        
                prev_zone = self.track_state.get(track_id)
                
                if in_zone_id != prev_zone:
                    # Exited previous zone
                    if prev_zone is not None:
                        events.append({
                            "event_type": "zone_exited",
                            "track_id": int(track_id),
                            "zone_id": prev_zone,
                            "zone_name": self.zones[prev_zone]["name"],
                            "zone_type": self.zones[prev_zone]["type"],
                            "zone_hotspot_x": float(point[0]),
                            "zone_hotspot_y": float(point[1])
                        })
                    
                    # Entered new zone
                    if in_zone_id is not None:
                        events.append({
                            "event_type": "zone_entered",
                            "track_id": int(track_id),
                            "zone_id": in_zone_id,
                            "zone_name": self.zones[in_zone_id]["name"],
                            "zone_type": self.zones[in_zone_id]["type"],
                            "zone_hotspot_x": float(point[0]),
                            "zone_hotspot_y": float(point[1])
                        })
                        
                    self.track_state[track_id] = in_zone_id

        # Check for tracks that disappeared
        disappeared = set(self.track_state.keys()) - current_tracks
        for track_id in disappeared:
            prev_zone = self.track_state[track_id]
            if prev_zone is not None:
                events.append({
                    "event_type": "zone_exited",
                    "track_id": int(track_id),
                    "zone_id": prev_zone,
                    "zone_name": self.zones[prev_zone]["name"],
                    "zone_type": self.zones[prev_zone]["type"],
                    "zone_hotspot_x": 0.0,
                    "zone_hotspot_y": 0.0
                })
            del self.track_state[track_id]
            
        return events
