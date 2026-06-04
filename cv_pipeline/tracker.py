"""
ByteTrack-based tracker module.
"""

import supervision as sv
import numpy as np

class PersonTracker:
    def __init__(self):
        # ByteTrack is robust for person tracking, handling occlusions well
        self.tracker = sv.ByteTrack()
        
    def update(self, detections: sv.Detections) -> sv.Detections:
        """
        Update tracker with new detections and return tracked detections.
        """
        # supervision's ByteTrack requires Detections object
        tracked_detections = self.tracker.update_with_detections(detections)
        return tracked_detections
