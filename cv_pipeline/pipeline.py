"""
Main CV Pipeline Orchestrator.
Combines detector, tracker, zone manager, and event emitter.
"""

import cv2
from .detector import PersonDetector
from .tracker import PersonTracker
from .zone_manager import ZoneManager
from .event_emitter import EventEmitter

class CVPipeline:
    def __init__(self, config: dict):
        self.store_id = config["store_id"]
        self.camera_id = config["camera_id"]
        
        self.detector = PersonDetector()
        self.tracker = PersonTracker()
        self.zone_manager = ZoneManager(config.get("zones", []))
        self.emitter = EventEmitter()
        
    def process_video(self, video_path: str, skip_frames: int = 2):
        """Process a video file, extracting events."""
        cap = cv2.VideoCapture(video_path)
        frame_idx = 0
        
        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break
                
            # Process every Nth frame for performance
            if frame_idx % skip_frames == 0:
                # 1. Detect
                detections = self.detector.detect(frame)
                
                # 2. Track
                tracked = self.tracker.update(detections)
                
                # 3. Zone Logic
                events = self.zone_manager.process_detections(tracked)
                
                # 4. Emit Events
                for event in events:
                    self.emitter.emit(
                        event_type=event["event_type"],
                        store_id=self.store_id,
                        camera_id=self.camera_id,
                        payload=event
                    )
                    
            frame_idx += 1
            
        cap.release()

if __name__ == "__main__":
    # Example Config
    cfg = {
        "store_id": "ST1076",
        "camera_id": "CAM_MAIN",
        "zones": [
            {
                "zone_id": "Z_BILLING",
                "name": "Billing Counter",
                "type": "BILLING",
                "polygon": [[500, 200], [800, 200], [800, 400], [500, 400]]
            }
        ]
    }
    
    pipeline = CVPipeline(cfg)
    print("Pipeline initialized. Ready to process video.")
