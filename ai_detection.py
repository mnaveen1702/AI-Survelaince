#!/usr/bin/env python3
"""
AI Detection Module for SurveilAI System
Handles computer vision and threat detection
"""

import cv2
import numpy as np
import logging
from typing import List, Dict, Any, Tuple
from datetime import datetime
import json

logger = logging.getLogger(__name__)

class ThreatDetector:
    """Main threat detection class"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize the threat detector"""
        self.config = config or {
            'confidence_threshold': 0.5,
            'nms_threshold': 0.4,
            'detection_classes': ['person', 'fire', 'smoke', 'weapon', 'vehicle'],
            'threat_levels': {
                'person': 'normal',
                'fire': 'high',
                'smoke': 'high',
                'weapon': 'critical',
                'vehicle': 'normal'
            }
        }
        
        # Initialize detection models
        self.person_detector = None
        self.fire_detector = None
        self.weapon_detector = None
        
        # Load pre-trained models
        self._load_models()
        
        logger.info("ThreatDetector initialized successfully")
    
    def _load_models(self):
        """Load pre-trained detection models"""
        try:
            # Load YOLO model for general object detection
            self.yolo_model = cv2.dnn.readNetFromDarknet(
                'models/yolov4.cfg',
                'models/yolov4.weights'
            )
            
            # Load custom models for specific threats
            # Note: In a real implementation, you would load actual trained models
            logger.info("Models loaded successfully")
            
        except Exception as e:
            logger.warning(f"Could not load models: {e}")
            logger.info("Running in mock mode")
    
    def detect_threats(self, frame: np.ndarray, camera_id: str = None) -> Dict[str, Any]:
        """
        Detect threats in the given frame
        
        Args:
            frame: Input image frame as numpy array
            camera_id: ID of the camera providing the frame
            
        Returns:
            Dictionary containing detection results
        """
        try:
            start_time = datetime.now()
            
            # Preprocess frame
            processed_frame = self._preprocess_frame(frame)
            
            # Run detections
            detections = self._run_detections(processed_frame)
            
            # Analyze threat levels
            threat_analysis = self._analyze_threats(detections)
            
            # Calculate processing time
            processing_time = (datetime.now() - start_time).total_seconds() * 1000
            
            result = {
                'detections': detections,
                'threat_analysis': threat_analysis,
                'processing_time': processing_time,
                'camera_id': camera_id,
                'timestamp': datetime.now().isoformat(),
                'frame_shape': frame.shape
            }
            
            logger.debug(f"Detection completed in {processing_time:.2f}ms")
            return result
            
        except Exception as e:
            logger.error(f"Error in threat detection: {e}")
            return {
                'error': str(e),
                'detections': [],
                'threat_analysis': {'overall_threat': 'unknown'},
                'processing_time': 0,
                'camera_id': camera_id,
                'timestamp': datetime.now().isoformat()
            }
    
    def _preprocess_frame(self, frame: np.ndarray) -> np.ndarray:
        """Preprocess frame for detection"""
        # Resize frame to standard size
        height, width = frame.shape[:2]
        target_size = (416, 416)  # YOLO standard input size
        
        # Resize maintaining aspect ratio
        scale = min(target_size[0] / width, target_size[1] / height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        
        resized = cv2.resize(frame, (new_width, new_height))
        
        # Create padded image
        padded = np.zeros((target_size[1], target_size[0], 3), dtype=np.uint8)
        padded[:new_height, :new_width] = resized
        
        return padded
    
    def _run_detections(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """Run all detection models on the frame"""
        detections = []
        
        # Mock detections for demonstration
        # In a real implementation, you would run actual ML models
        
        # Simulate person detection
        if np.random.random() > 0.3:  # 70% chance of detecting a person
            detections.append({
                'class': 'person',
                'confidence': np.random.uniform(0.7, 0.95),
                'bbox': [100, 100, 200, 300],
                'threat_level': 'normal'
            })
        
        # Simulate fire detection (rare)
        if np.random.random() > 0.95:  # 5% chance of detecting fire
            detections.append({
                'class': 'fire',
                'confidence': np.random.uniform(0.8, 0.95),
                'bbox': [300, 200, 400, 350],
                'threat_level': 'high'
            })
        
        # Simulate weapon detection (very rare)
        if np.random.random() > 0.98:  # 2% chance of detecting weapon
            detections.append({
                'class': 'weapon',
                'confidence': np.random.uniform(0.85, 0.95),
                'bbox': [150, 250, 250, 350],
                'threat_level': 'critical'
            })
        
        return detections
    
    def _analyze_threats(self, detections: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze detected objects and determine overall threat level"""
        if not detections:
            return {
                'overall_threat': 'normal',
                'threat_score': 0.0,
                'high_priority_detections': [],
                'recommendations': []
            }
        
        # Calculate threat score
        threat_scores = {
            'normal': 0.0,
            'medium': 0.3,
            'high': 0.7,
            'critical': 1.0
        }
        
        total_score = 0.0
        high_priority = []
        
        for detection in detections:
            threat_level = detection.get('threat_level', 'normal')
            confidence = detection.get('confidence', 0.0)
            
            # Weight score by confidence
            score = threat_scores.get(threat_level, 0.0) * confidence
            total_score += score
            
            # Track high priority detections
            if threat_level in ['high', 'critical']:
                high_priority.append(detection)
        
        # Normalize score
        avg_score = total_score / len(detections) if detections else 0.0
        
        # Determine overall threat level
        if avg_score >= 0.8:
            overall_threat = 'critical'
        elif avg_score >= 0.6:
            overall_threat = 'high'
        elif avg_score >= 0.3:
            overall_threat = 'medium'
        else:
            overall_threat = 'normal'
        
        # Generate recommendations
        recommendations = []
        if high_priority:
            recommendations.append("Immediate attention required")
        if overall_threat in ['high', 'critical']:
            recommendations.append("Alert emergency services")
        
        return {
            'overall_threat': overall_threat,
            'threat_score': avg_score,
            'high_priority_detections': high_priority,
            'recommendations': recommendations,
            'detection_count': len(detections)
        }
    
    def update_config(self, new_config: Dict[str, Any]):
        """Update detector configuration"""
        self.config.update(new_config)
        logger.info("Detector configuration updated")
    
    def get_status(self) -> Dict[str, Any]:
        """Get detector status"""
        return {
            'status': 'active',
            'models_loaded': self.yolo_model is not None,
            'config': self.config,
            'last_update': datetime.now().isoformat()
        }


class VideoProcessor:
    """Video processing utilities"""
    
    @staticmethod
    def extract_frame(video_path: str, frame_number: int = 0) -> np.ndarray:
        """Extract a specific frame from video"""
        cap = cv2.VideoCapture(video_path)
        cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            raise ValueError(f"Could not extract frame {frame_number} from {video_path}")
        
        return frame
    
    @staticmethod
    def process_video_stream(video_path: str, detector: ThreatDetector, 
                           callback=None) -> None:
        """Process video stream and detect threats"""
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {video_path}")
        
        frame_count = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Process every 10th frame for performance
                if frame_count % 10 == 0:
                    result = detector.detect_threats(frame)
                    
                    if callback:
                        callback(result)
                
                frame_count += 1
                
        finally:
            cap.release()
    
    @staticmethod
    def draw_detections(frame: np.ndarray, detections: List[Dict[str, Any]]) -> np.ndarray:
        """Draw detection boxes on frame"""
        result_frame = frame.copy()
        
        colors = {
            'normal': (0, 255, 0),    # Green
            'medium': (0, 255, 255),  # Yellow
            'high': (0, 165, 255),    # Orange
            'critical': (0, 0, 255)   # Red
        }
        
        for detection in detections:
            bbox = detection['bbox']
            class_name = detection['class']
            confidence = detection['confidence']
            threat_level = detection['threat_level']
            
            # Draw bounding box
            color = colors.get(threat_level, (255, 255, 255))
            cv2.rectangle(result_frame, 
                         (bbox[0], bbox[1]), 
                         (bbox[2], bbox[3]), 
                         color, 2)
            
            # Draw label
            label = f"{class_name}: {confidence:.2f}"
            cv2.putText(result_frame, label, 
                       (bbox[0], bbox[1] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return result_frame


# Utility functions
def create_alert(detection_result: Dict[str, Any]) -> Dict[str, Any]:
    """Create alert from detection result"""
    threat_analysis = detection_result.get('threat_analysis', {})
    
    if threat_analysis.get('overall_threat') in ['high', 'critical']:
        return {
            'id': f"alert_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'type': 'threat_detected',
            'severity': threat_analysis['overall_threat'],
            'camera_id': detection_result.get('camera_id'),
            'timestamp': detection_result['timestamp'],
            'status': 'active',
            'description': f"Threat detected: {threat_analysis.get('threat_score', 0):.2f}",
            'detections': detection_result.get('detections', [])
        }
    
    return None


def save_detection_result(result: Dict[str, Any], filepath: str):
    """Save detection result to file"""
    try:
        with open(filepath, 'w') as f:
            json.dump(result, f, indent=2, default=str)
        logger.info(f"Detection result saved to {filepath}")
    except Exception as e:
        logger.error(f"Error saving detection result: {e}")


# Example usage
if __name__ == "__main__":
    # Initialize detector
    detector = ThreatDetector()
    
    # Create a test frame
    test_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    
    # Run detection
    result = detector.detect_threats(test_frame, "test_camera")
    
    print("Detection Result:")
    print(json.dumps(result, indent=2))
    
    # Check for alerts
    alert = create_alert(result)
    if alert:
        print(f"\nAlert Created: {alert['id']}")


