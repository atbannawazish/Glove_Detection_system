"""
Core Detection Module
=====================
This package contains the core components for glove detection:
- detector.py: Main detection engine using YOLOv8
- visualizer.py: Image annotation and visualization utilities
- logger.py: JSON logging for detection results

Author: Detection Pipeline Team
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Detection Pipeline Team"

# Import main classes for easy access
from .detector import GloveDetector
from .visualizer import DetectionVisualizer
from .logger import DetectionLogger

__all__ = ['GloveDetector', 'DetectionVisualizer', 'DetectionLogger']
