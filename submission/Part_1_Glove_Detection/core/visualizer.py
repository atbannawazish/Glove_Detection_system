"""
DetectionVisualizer - Image Annotation and Visualization
=========================================================

This module provides professional-quality visualization of detection results,
including bounding boxes, labels, and confidence scores.

Features:
- Customizable colors and styles
- High-quality annotations
- Support for various image formats
- Batch visualization
- Performance-optimized drawing

Author: Detection Pipeline Team
"""

import os
import logging
from typing import List, Tuple, Optional, Union
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .detector import Detection

# Configure logging
logger = logging.getLogger(__name__)


class DetectionVisualizer:
    """
    Professional visualizer for detection results.
    
    This class handles drawing bounding boxes, labels, and confidence scores
    on images with customizable colors and styles.
    
    Example:
        >>> visualizer = DetectionVisualizer()
        >>> annotated_img = visualizer.draw_detections(image, detections)
        >>> visualizer.save_image(annotated_img, 'output.jpg')
    """
    
    # Color scheme for different classes (BGR format for OpenCV)
    DEFAULT_COLORS = {
        'bare_hand': (0, 0, 255),      # Red for bare hands (safety alert!)
        'gloved_hand': (0, 255, 0),    # Green for gloved hands (safe)
        'default': (255, 255, 0)       # Yellow for unknown classes
    }
    
    def __init__(
        self,
        colors: Optional[dict] = None,
        thickness: int = 3,
        font_scale: float = 0.7,
        show_confidence: bool = True
    ):
        """
        Initialize the DetectionVisualizer.
        
        Args:
            colors: Custom color mapping {class_name: (B, G, R)} or None for defaults
            thickness: Line thickness for bounding boxes
            font_scale: Font size scale for labels
            show_confidence: Whether to display confidence scores
        """
        self.colors = colors if colors is not None else self.DEFAULT_COLORS
        self.thickness = thickness
        self.font_scale = font_scale
        self.show_confidence = show_confidence
        
        logger.info("DetectionVisualizer initialized")
    
    def draw_detections(
        self,
        image: Union[str, np.ndarray],
        detections: List[Detection],
        output_path: Optional[str] = None
    ) -> np.ndarray:
        """
        Draw all detections on an image.
        
        Args:
            image: Input image (file path or numpy array)
            detections: List of Detection objects to visualize
            output_path: Optional path to save the annotated image
        
        Returns:
            Annotated image as numpy array
            
        Raises:
            ValueError: If image cannot be loaded
        """
        # Load image if it's a path
        if isinstance(image, str):
            if not os.path.exists(image):
                raise ValueError(f"Image file not found: {image}")
            img = cv2.imread(image)
            if img is None:
                raise ValueError(f"Failed to load image: {image}")
        else:
            # Make a copy to avoid modifying the original
            img = image.copy()
        
        # Draw each detection
        for detection in detections:
            img = self._draw_single_detection(img, detection)
        
        # Save if output path is provided
        if output_path:
            self.save_image(img, output_path)
        
        logger.info(f"Drew {len(detections)} detection(s) on image")
        return img
    
    def _draw_single_detection(
        self,
        image: np.ndarray,
        detection: Detection
    ) -> np.ndarray:
        """
        Draw a single detection on the image.
        
        Args:
            image: Image array to draw on
            detection: Detection object to visualize
        
        Returns:
            Image with detection drawn
        """
        # Extract bounding box coordinates
        x1, y1, x2, y2 = map(int, detection.bbox)
        
        # Get color for this class
        color = self.colors.get(detection.label, self.colors['default'])
        
        # Draw bounding box
        cv2.rectangle(image, (x1, y1), (x2, y2), color, self.thickness)
        
        # Prepare label text
        if self.show_confidence:
            label_text = f"{detection.label}: {detection.confidence:.2f}"
        else:
            label_text = detection.label
        
        # Draw label background (for better readability)
        font = cv2.FONT_HERSHEY_SIMPLEX
        (text_width, text_height), baseline = cv2.getTextSize(
            label_text, font, self.font_scale, self.thickness - 1
        )
        
        # Position label above the box
        label_y = max(y1 - 10, text_height + 10)
        
        # Draw filled rectangle for label background
        cv2.rectangle(
            image,
            (x1, label_y - text_height - baseline - 5),
            (x1 + text_width + 5, label_y + baseline),
            color,
            -1  # Filled rectangle
        )
        
        # Draw label text in white
        cv2.putText(
            image,
            label_text,
            (x1 + 2, label_y - 5),
            font,
            self.font_scale,
            (255, 255, 255),  # White text
            self.thickness - 1,
            cv2.LINE_AA
        )
        
        return image
    
    def draw_detection_summary(
        self,
        image: Union[str, np.ndarray],
        detections: List[Detection]
    ) -> np.ndarray:
        """
        Draw detections with an additional summary panel.
        
        Args:
            image: Input image
            detections: List of detections
        
        Returns:
            Annotated image with summary panel
        """
        # First draw all detections
        img = self.draw_detections(image, detections)
        
        # Count detections by class
        class_counts = {}
        for det in detections:
            class_counts[det.label] = class_counts.get(det.label, 0) + 1
        
        # Draw summary panel at the top
        panel_height = 80
        panel = np.zeros((panel_height, img.shape[1], 3), dtype=np.uint8)
        panel[:] = (50, 50, 50)  # Dark gray background
        
        # Add summary text
        y_offset = 25
        font = cv2.FONT_HERSHEY_SIMPLEX
        
        # Total detections
        total_text = f"Total Detections: {len(detections)}"
        cv2.putText(panel, total_text, (10, y_offset), font, 0.7, (255, 255, 255), 2)
        
        # Class breakdown
        y_offset += 30
        for label, count in class_counts.items():
            color = self.colors.get(label, self.colors['default'])
            text = f"{label}: {count}"
            cv2.putText(panel, text, (10, y_offset), font, 0.6, color, 2)
            y_offset += 25
        
        # Combine panel with image
        result = np.vstack([panel, img])
        
        return result
    
    def create_comparison_view(
        self,
        original_image: Union[str, np.ndarray],
        detections: List[Detection]
    ) -> np.ndarray:
        """
        Create side-by-side comparison of original and annotated images.
        
        Args:
            original_image: Original input image
            detections: List of detections
        
        Returns:
            Combined image showing original and annotated versions
        """
        # Load original
        if isinstance(original_image, str):
            original = cv2.imread(original_image)
        else:
            original = original_image.copy()
        
        # Create annotated version
        annotated = self.draw_detections(original, detections)
        
        # Add labels
        label_height = 40
        original_label = self._create_label_bar(original.shape[1], label_height, "Original")
        annotated_label = self._create_label_bar(annotated.shape[1], label_height, "Detected")
        
        # Stack labels with images
        original_with_label = np.vstack([original_label, original])
        annotated_with_label = np.vstack([annotated_label, annotated])
        
        # Combine side by side
        comparison = np.hstack([original_with_label, annotated_with_label])
        
        return comparison
    
    def _create_label_bar(
        self,
        width: int,
        height: int,
        text: str
    ) -> np.ndarray:
        """
        Create a label bar for comparison views.
        
        Args:
            width: Width of the bar
            height: Height of the bar
            text: Text to display
        
        Returns:
            Label bar as numpy array
        """
        bar = np.zeros((height, width, 3), dtype=np.uint8)
        bar[:] = (70, 70, 70)  # Gray background
        
        # Add centered text
        font = cv2.FONT_HERSHEY_SIMPLEX
        (text_width, text_height), _ = cv2.getTextSize(text, font, 1.0, 2)
        x = (width - text_width) // 2
        y = (height + text_height) // 2
        
        cv2.putText(bar, text, (x, y), font, 1.0, (255, 255, 255), 2, cv2.LINE_AA)
        
        return bar
    
    @staticmethod
    def save_image(image: np.ndarray, output_path: str) -> bool:
        """
        Save an image to disk.
        
        Args:
            image: Image array to save
            output_path: Destination file path
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create output directory if it doesn't exist
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Save image
            success = cv2.imwrite(output_path, image)
            
            if success:
                logger.info(f"Image saved to: {output_path}")
            else:
                logger.error(f"Failed to save image to: {output_path}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error saving image: {e}")
            return False
    
    @staticmethod
    def load_image(image_path: str) -> Optional[np.ndarray]:
        """
        Load an image from disk.
        
        Args:
            image_path: Path to image file
        
        Returns:
            Image as numpy array or None if loading fails
        """
        try:
            if not os.path.exists(image_path):
                logger.error(f"Image file not found: {image_path}")
                return None
            
            image = cv2.imread(image_path)
            
            if image is None:
                logger.error(f"Failed to load image: {image_path}")
                return None
            
            logger.info(f"Loaded image: {image_path}")
            return image
            
        except Exception as e:
            logger.error(f"Error loading image: {e}")
            return None
    
    def update_style(
        self,
        thickness: Optional[int] = None,
        font_scale: Optional[float] = None,
        show_confidence: Optional[bool] = None
    ):
        """
        Update visualization style parameters.
        
        Args:
            thickness: New line thickness
            font_scale: New font scale
            show_confidence: Whether to show confidence scores
        """
        if thickness is not None:
            self.thickness = thickness
        if font_scale is not None:
            self.font_scale = font_scale
        if show_confidence is not None:
            self.show_confidence = show_confidence
        
        logger.info("Visualization style updated")


# Example usage and testing
if __name__ == "__main__":
    """
    Demonstration of the DetectionVisualizer class.
    """
    
    print("=" * 60)
    print("DetectionVisualizer - Example Usage")
    print("=" * 60)
    
    # Initialize visualizer
    print("\n1. Initializing visualizer...")
    visualizer = DetectionVisualizer(
        thickness=3,
        font_scale=0.7,
        show_confidence=True
    )
    
    print("\n2. Visualizer ready!")
    print(f"   - Thickness: {visualizer.thickness}")
    print(f"   - Font Scale: {visualizer.font_scale}")
    print(f"   - Show Confidence: {visualizer.show_confidence}")
    
    # Create a sample detection for demonstration
    print("\n3. Creating sample detection...")
    from .detector import Detection
    
    sample_detection = Detection(
        label="gloved_hand",
        confidence=0.92,
        bbox=[100, 100, 300, 400],
        class_id=1
    )
    
    print(f"   {sample_detection}")
    
    print("\n" + "=" * 60)
    print("Visualizer ready! Use draw_detections() to annotate images.")
    print("=" * 60)
