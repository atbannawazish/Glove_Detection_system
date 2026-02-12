"""
DetectionLogger - JSON Logging for Detection Results
====================================================

This module handles logging of detection results to JSON files
with a clean, standardized format.

Features:
- Structured JSON output
- Per-image and batch logging
- Timestamp support
- Error handling
- Pretty printing for readability

Author: Detection Pipeline Team
"""

import os
import json
import logging
from typing import List, Dict, Optional
from pathlib import Path
from datetime import datetime

from .detector import Detection

# Configure logging
logger = logging.getLogger(__name__)


class DetectionLogger:
    """
    Logger for saving detection results to JSON files.
    
    This class handles the creation of structured JSON logs for detection results,
    following the required format specification.
    
    Example:
        >>> logger = DetectionLogger(output_dir='logs/')
        >>> logger.log_detections('image1.jpg', detections)
        >>> logger.save_summary()
    """
    
    def __init__(
        self,
        output_dir: str = 'logs',
        pretty_print: bool = True,
        add_timestamp: bool = True
    ):
        """
        Initialize the DetectionLogger.
        
        Args:
            output_dir: Directory to save log files
            pretty_print: Whether to format JSON with indentation
            add_timestamp: Whether to add timestamp to logs
        """
        self.output_dir = Path(output_dir)
        self.pretty_print = pretty_print
        self.add_timestamp = add_timestamp
        
        # Create output directory if it doesn't exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize summary data
        self.summary_data = {
            "total_images_processed": 0,
            "total_detections": 0,
            "images": []
        }
        
        logger.info(f"DetectionLogger initialized with output dir: {output_dir}")
    
    def log_detections(
        self,
        filename: str,
        detections: List[Detection],
        save_individual: bool = True,
        image_metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Log detection results for a single image.
        
        Args:
            filename: Name of the image file
            detections: List of Detection objects
            save_individual: Whether to save individual JSON file per image
            image_metadata: Optional metadata about the image
        
        Returns:
            Dictionary with logged data
        """
        # Create log entry following the required format
        log_entry = {
            "filename": filename,
            "detections": [det.to_dict() for det in detections]
        }
        
        # Add optional fields
        if self.add_timestamp:
            log_entry["timestamp"] = datetime.now().isoformat()
        
        if image_metadata:
            log_entry["metadata"] = image_metadata
        
        # Add detection summary
        log_entry["summary"] = self._create_summary(detections)
        
        # Save individual JSON file if requested
        if save_individual:
            output_filename = self._get_log_filename(filename)
            self._save_json(log_entry, output_filename)
        
        # Update summary data
        self._update_summary(filename, detections)
        
        logger.info(f"Logged {len(detections)} detection(s) for {filename}")
        
        return log_entry
    
    def _create_summary(self, detections: List[Detection]) -> Dict:
        """
        Create a summary of detections.
        
        Args:
            detections: List of Detection objects
        
        Returns:
            Dictionary with summary statistics
        """
        summary = {
            "total_count": len(detections),
            "by_class": {}
        }
        
        # Count by class
        for det in detections:
            if det.label in summary["by_class"]:
                summary["by_class"][det.label] += 1
            else:
                summary["by_class"][det.label] = 1
        
        # Calculate average confidence
        if detections:
            avg_confidence = sum(det.confidence for det in detections) / len(detections)
            summary["average_confidence"] = round(avg_confidence, 4)
        else:
            summary["average_confidence"] = 0.0
        
        return summary
    
    def _update_summary(self, filename: str, detections: List[Detection]):
        """
        Update the overall summary with new detection data.
        
        Args:
            filename: Image filename
            detections: List of detections for this image
        """
        self.summary_data["total_images_processed"] += 1
        self.summary_data["total_detections"] += len(detections)
        
        self.summary_data["images"].append({
            "filename": filename,
            "detection_count": len(detections)
        })
    
    def save_summary(self, filename: str = "detection_summary.json") -> str:
        """
        Save overall summary of all processed images.
        
        Args:
            filename: Name of the summary file
        
        Returns:
            Path to saved summary file
        """
        summary_path = self.output_dir / filename
        
        # Add timestamp to summary
        if self.add_timestamp:
            self.summary_data["generated_at"] = datetime.now().isoformat()
        
        # Calculate statistics
        if self.summary_data["total_images_processed"] > 0:
            avg_detections = (
                self.summary_data["total_detections"] / 
                self.summary_data["total_images_processed"]
            )
            self.summary_data["average_detections_per_image"] = round(avg_detections, 2)
        
        # Save summary
        self._save_json(self.summary_data, summary_path)
        
        logger.info(f"Summary saved to: {summary_path}")
        return str(summary_path)
    
    def _get_log_filename(self, image_filename: str) -> Path:
        """
        Generate log filename based on image filename.
        
        Args:
            image_filename: Original image filename
        
        Returns:
            Path object for log file
        """
        # Extract base name without extension
        base_name = Path(image_filename).stem
        
        # Create JSON filename
        json_filename = f"{base_name}_detections.json"
        
        return self.output_dir / json_filename
    
    def _save_json(self, data: Dict, filepath: Path) -> bool:
        """
        Save data to JSON file.
        
        Args:
            data: Dictionary to save
            filepath: Path to save to
        
        Returns:
            True if successful, False otherwise
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                if self.pretty_print:
                    json.dump(data, f, indent=2, ensure_ascii=False)
                else:
                    json.dump(data, f, ensure_ascii=False)
            
            logger.debug(f"JSON saved to: {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to save JSON: {e}")
            return False
    
    def log_batch(
        self,
        batch_results: Dict[str, List[Detection]],
        batch_name: str = "batch"
    ) -> str:
        """
        Log results for a batch of images.
        
        Args:
            batch_results: Dictionary mapping filenames to detection lists
            batch_name: Name for the batch log file
        
        Returns:
            Path to saved batch log file
        """
        batch_data = {
            "batch_name": batch_name,
            "timestamp": datetime.now().isoformat() if self.add_timestamp else None,
            "total_images": len(batch_results),
            "results": []
        }
        
        total_detections = 0
        
        # Process each image
        for filename, detections in batch_results.items():
            # Log individual image
            result_entry = self.log_detections(
                filename, 
                detections, 
                save_individual=True
            )
            
            batch_data["results"].append(result_entry)
            total_detections += len(detections)
        
        batch_data["total_detections"] = total_detections
        
        # Save batch summary
        batch_filename = f"{batch_name}_summary.json"
        batch_path = self.output_dir / batch_filename
        self._save_json(batch_data, batch_path)
        
        logger.info(f"Batch log saved to: {batch_path}")
        return str(batch_path)
    
    @staticmethod
    def load_log(log_path: str) -> Optional[Dict]:
        """
        Load a detection log from file.
        
        Args:
            log_path: Path to JSON log file
        
        Returns:
            Dictionary with log data or None if loading fails
        """
        try:
            with open(log_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"Loaded log from: {log_path}")
            return data
            
        except Exception as e:
            logger.error(f"Failed to load log: {e}")
            return None
    
    def reset_summary(self):
        """Reset the summary data."""
        self.summary_data = {
            "total_images_processed": 0,
            "total_detections": 0,
            "images": []
        }
        logger.info("Summary data reset")
    
    def get_statistics(self) -> Dict:
        """
        Get current statistics.
        
        Returns:
            Dictionary with current statistics
        """
        stats = {
            "images_processed": self.summary_data["total_images_processed"],
            "total_detections": self.summary_data["total_detections"],
            "output_directory": str(self.output_dir)
        }
        
        if self.summary_data["total_images_processed"] > 0:
            avg = (
                self.summary_data["total_detections"] / 
                self.summary_data["total_images_processed"]
            )
            stats["average_detections_per_image"] = round(avg, 2)
        
        return stats


# Example usage and testing
if __name__ == "__main__":
    """
    Demonstration of the DetectionLogger class.
    """
    
    print("=" * 60)
    print("DetectionLogger - Example Usage")
    print("=" * 60)
    
    # Initialize logger
    print("\n1. Initializing logger...")
    log_manager = DetectionLogger(
        output_dir='logs',
        pretty_print=True,
        add_timestamp=True
    )
    
    print(f"   Output directory: {log_manager.output_dir}")
    print(f"   Pretty print: {log_manager.pretty_print}")
    
    # Create sample detections
    print("\n2. Creating sample detections...")
    from .detector import Detection
    
    sample_detections = [
        Detection("gloved_hand", 0.92, [100, 100, 300, 400], 1),
        Detection("bare_hand", 0.85, [350, 150, 550, 450], 0)
    ]
    
    # Log detections
    print("\n3. Logging detections for 'sample_image.jpg'...")
    log_entry = log_manager.log_detections(
        filename="sample_image.jpg",
        detections=sample_detections,
        save_individual=True
    )
    
    print(f"   Logged {len(sample_detections)} detections")
    
    # Show statistics
    print("\n4. Current Statistics:")
    stats = log_manager.get_statistics()
    for key, value in stats.items():
        print(f"   {key}: {value}")
    
    print("\n" + "=" * 60)
    print("Logger ready! Check the 'logs/' directory for JSON files.")
    print("=" * 60)
