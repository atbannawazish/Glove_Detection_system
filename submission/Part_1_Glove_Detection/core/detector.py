"""
GloveDetector - Industry-Level Object Detection Module
=======================================================

This module implements a clean, production-ready detector for identifying
gloved and ungloved hands in images using YOLOv8.

Key Features:
- Modular design following SOLID principles
- Comprehensive error handling
- Type hints for better code clarity
- Detailed logging and documentation
- Performance optimizations

Author: Detection Pipeline Team
"""

import os
import logging
from typing import List, Dict, Tuple, Optional, Union
from pathlib import Path

import cv2
import numpy as np
from ultralytics import YOLO
from PIL import Image

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class Detection:
    """
    Data class representing a single detection result.
    
    Attributes:
        label (str): Class label ('gloved_hand' or 'bare_hand')
        confidence (float): Detection confidence score (0-1)
        bbox (List[float]): Bounding box coordinates [x1, y1, x2, y2]
        class_id (int): Numeric class identifier
    """
    
    def __init__(self, label: str, confidence: float, bbox: List[float], class_id: int = 0):
        """
        Initialize a Detection instance.
        
        Args:
            label: Human-readable class label
            confidence: Confidence score between 0 and 1
            bbox: Bounding box [x1, y1, x2, y2] in pixel coordinates
            class_id: Numeric class identifier
        """
        self.label = label
        self.confidence = confidence
        self.bbox = bbox
        self.class_id = class_id
    
    def to_dict(self) -> Dict:
        """
        Convert detection to dictionary format for JSON serialization.
        
        Returns:
            Dictionary with detection information
        """
        return {
            "label": self.label,
            "confidence": round(float(self.confidence), 4),
            "bbox": [round(float(coord), 2) for coord in self.bbox]
        }
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"Detection(label={self.label}, conf={self.confidence:.2f}, bbox={self.bbox})"


class GloveDetector:
    """
    Main detector class for gloved vs ungloved hand detection.
    
    This class handles:
    - Model loading and initialization
    - Image preprocessing
    - Inference and post-processing
    - Batch processing capabilities
    
    Example:
        >>> detector = GloveDetector(model_path='yolov8n.pt', confidence_threshold=0.5)
        >>> detections = detector.detect_image('image.jpg')
        >>> print(f"Found {len(detections)} hands")
    """
    
    # Class mapping for glove detection
    # Note: These will be updated based on your trained model
    DEFAULT_CLASS_NAMES = {
        0: 'bare_hand',
        1: 'gloved_hand'
    }
    
    def __init__(
        self,
        model_path: str = 'yolov8n.pt',
        confidence_threshold: float = 0.5,
        iou_threshold: float = 0.45,
        device: str = 'cpu'
    ):
        """
        Initialize the GloveDetector.
        
        Args:
            model_path: Path to YOLOv8 model weights (.pt file)
            confidence_threshold: Minimum confidence for detections (0-1)
            iou_threshold: IoU threshold for Non-Maximum Suppression
            device: Computing device ('cpu' or 'cuda')
        
        Raises:
            FileNotFoundError: If model file doesn't exist
            RuntimeError: If model loading fails
        """
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        self.iou_threshold = iou_threshold
        self.device = device
        
        # Load model
        self.model = self._load_model()
        
        # Get class names from model or use defaults
        self.class_names = self._get_class_names()
        
        logger.info(f"GloveDetector initialized with model: {model_path}")
        logger.info(f"Device: {device}, Confidence: {confidence_threshold}, IoU: {iou_threshold}")
    
    def _load_model(self) -> YOLO:
        """
        Load the YOLOv8 model.
        
        Returns:
            Loaded YOLO model
            
        Raises:
            FileNotFoundError: If model file doesn't exist
            RuntimeError: If model loading fails
        """
        try:
            # Check if model file exists (skip check for pretrained models like 'yolov8n.pt')
            if not self.model_path.startswith('yolov8') and not os.path.exists(self.model_path):
                raise FileNotFoundError(f"Model file not found: {self.model_path}")
            
            # Load model
            model = YOLO(self.model_path)
            
            # Set device
            if self.device == 'cuda':
                model.to('cuda')
            
            logger.info("Model loaded successfully")
            return model
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise RuntimeError(f"Model loading failed: {e}")
    
    def _get_class_names(self) -> Dict[int, str]:
        """
        Extract class names from the model.
        
        Returns:
            Dictionary mapping class IDs to names
        """
        try:
            # Try to get names from model
            if hasattr(self.model, 'names'):
                return self.model.names
            else:
                logger.warning("Model doesn't have class names, using defaults")
                return self.DEFAULT_CLASS_NAMES
        except:
            return self.DEFAULT_CLASS_NAMES
    
    def detect_image(
        self,
        image_source: Union[str, np.ndarray, Image.Image],
        conf_threshold: Optional[float] = None
    ) -> List[Detection]:
        """
        Detect gloved/ungloved hands in a single image.
        
        Args:
            image_source: Image as file path, numpy array, or PIL Image
            conf_threshold: Override default confidence threshold (optional)
        
        Returns:
            List of Detection objects
            
        Raises:
            ValueError: If image cannot be loaded
        """
        # Use instance threshold if not overridden
        conf = conf_threshold if conf_threshold is not None else self.confidence_threshold
        
        try:
            # Load image if it's a path
            if isinstance(image_source, str):
                if not os.path.exists(image_source):
                    raise ValueError(f"Image file not found: {image_source}")
                image = cv2.imread(image_source)
                if image is None:
                    raise ValueError(f"Failed to load image: {image_source}")
            elif isinstance(image_source, Image.Image):
                # Convert PIL to OpenCV format
                image = cv2.cvtColor(np.array(image_source), cv2.COLOR_RGB2BGR)
            else:
                image = image_source
            
            # Run inference
            results = self.model.predict(
                image,
                conf=conf,
                iou=self.iou_threshold,
                verbose=False
            )
            
            # Parse results
            detections = self._parse_results(results[0])
            
            logger.info(f"Detected {len(detections)} object(s)")
            return detections
            
        except Exception as e:
            logger.error(f"Detection failed: {e}")
            raise
    
    def detect_batch(
        self,
        image_paths: List[str],
        conf_threshold: Optional[float] = None
    ) -> Dict[str, List[Detection]]:
        """
        Perform batch detection on multiple images.
        
        Args:
            image_paths: List of image file paths
            conf_threshold: Override default confidence threshold (optional)
        
        Returns:
            Dictionary mapping image paths to detection lists
        """
        results = {}
        
        logger.info(f"Starting batch detection on {len(image_paths)} images")
        
        for img_path in image_paths:
            try:
                detections = self.detect_image(img_path, conf_threshold)
                results[img_path] = detections
            except Exception as e:
                logger.error(f"Failed to process {img_path}: {e}")
                results[img_path] = []
        
        return results
    
    def _parse_results(self, result) -> List[Detection]:
        """
        Parse YOLOv8 results into Detection objects.
        
        Args:
            result: YOLOv8 result object
        
        Returns:
            List of Detection objects
        """
        detections = []
        
        # Extract boxes, confidences, and class IDs
        if result.boxes is not None and len(result.boxes) > 0:
            boxes = result.boxes.xyxy.cpu().numpy()  # Bounding boxes
            confidences = result.boxes.conf.cpu().numpy()  # Confidence scores
            class_ids = result.boxes.cls.cpu().numpy().astype(int)  # Class IDs
            
            # Create Detection objects
            for box, conf, cls_id in zip(boxes, confidences, class_ids):
                # Get class name
                label = self.class_names.get(cls_id, f'class_{cls_id}')
                
                # Create detection object
                detection = Detection(
                    label=label,
                    confidence=float(conf),
                    bbox=box.tolist(),
                    class_id=int(cls_id)
                )
                detections.append(detection)
        
        return detections
    
    def update_threshold(self, confidence: float, iou: Optional[float] = None):
        """
        Update detection thresholds.
        
        Args:
            confidence: New confidence threshold
            iou: New IoU threshold (optional)
        """
        if not 0 <= confidence <= 1:
            raise ValueError("Confidence must be between 0 and 1")
        
        self.confidence_threshold = confidence
        
        if iou is not None:
            if not 0 <= iou <= 1:
                raise ValueError("IoU must be between 0 and 1")
            self.iou_threshold = iou
        
        logger.info(f"Thresholds updated: conf={confidence}, iou={self.iou_threshold}")
    
    def get_model_info(self) -> Dict:
        """
        Get information about the loaded model.
        
        Returns:
            Dictionary with model information
        """
        return {
            "model_path": self.model_path,
            "device": self.device,
            "confidence_threshold": self.confidence_threshold,
            "iou_threshold": self.iou_threshold,
            "class_names": self.class_names,
            "num_classes": len(self.class_names)
        }


# Example usage and testing
if __name__ == "__main__":
    """
    This section demonstrates how to use the GloveDetector class.
    Run this file directly to test the detector.
    """
    
    print("=" * 60)
    print("GloveDetector - Example Usage")
    print("=" * 60)
    
    # Initialize detector
    print("\n1. Initializing detector...")
    detector = GloveDetector(
        model_path='yolov8n.pt',  # Using pretrained YOLOv8 nano model
        confidence_threshold=0.5,
        device='cpu'
    )
    
    # Print model info
    print("\n2. Model Information:")
    info = detector.get_model_info()
    for key, value in info.items():
        print(f"   {key}: {value}")
    
    print("\n" + "=" * 60)
    print("Detector ready! Use detect_image() to process images.")
    print("=" * 60)
