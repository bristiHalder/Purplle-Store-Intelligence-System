"""
YOLOv8-based person detector module.
"""

from ultralytics import YOLO
import supervision as sv
import numpy as np

class PersonDetector:
    def __init__(self, model_path: str = "yolov8n.pt"):
        # We use YOLOv8 nano for speed, but this can be swapped for a larger model
        self.model = YOLO(model_path)
        
    def detect(self, frame: np.ndarray) -> sv.Detections:
        """
        Run inference on a single frame and return supervision Detections object.
        Only keeps class 0 (person).
        """
        results = self.model(frame, classes=[0], verbose=False)[0]
        detections = sv.Detections.from_ultralytics(results)
        
        # Filter low confidence
        detections = detections[detections.confidence > 0.5]
        return detections
