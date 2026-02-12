#!/usr/bin/env python3
"""
Glove Detection Command-Line Interface
=======================================

Production-ready CLI script for detecting gloved vs ungloved hands in images.

This script provides a complete command-line interface for:
- Single image detection
- Batch processing of image folders
- Customizable confidence thresholds
- Output management (annotated images + JSON logs)

Usage Examples:
    # Process a single image
    python detection_script.py --input test.jpg --output results/

    # Process a folder of images
    python detection_script.py --input images/ --output results/ --confidence 0.6

    # Use custom model
    python detection_script.py --input images/ --model models/glove_detector.pt

Author: Detection Pipeline Team
"""

import os
import sys
import argparse
import logging
from pathlib import Path
from typing import List, Tuple
import time

# Add core module to path
sys.path.insert(0, str(Path(__file__).parent))

from core.detector import GloveDetector
from core.visualizer import DetectionVisualizer
from core.logger import DetectionLogger

# Try to import tqdm for progress bars
try:
    from tqdm import tqdm
    HAS_TQDM = True
except ImportError:
    HAS_TQDM = False
    print("Note: Install 'tqdm' for progress bars: pip install tqdm")

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('detection.log')
    ]
)
logger = logging.getLogger(__name__)


def setup_argparse() -> argparse.ArgumentParser:
    """
    Set up command-line argument parser.
    
    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description="Glove Detection System - Detect gloved vs ungloved hands in images",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --input image.jpg --output results/
  %(prog)s --input images/ --output results/ --confidence 0.7
  %(prog)s --input images/ -o results/ -c 0.5 -m models/custom.pt
        """
    )
    
    # Required arguments
    parser.add_argument(
        '--input', '-i',
        type=str,
        required=True,
        help='Input image file or directory containing images'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        required=True,
        help='Output directory for annotated images and logs'
    )
    
    # Optional arguments
    parser.add_argument(
        '--confidence', '-c',
        type=float,
        default=0.5,
        help='Confidence threshold for detections (0-1). Default: 0.5'
    )
    
    parser.add_argument(
        '--iou',
        type=float,
        default=0.45,
        help='IoU threshold for Non-Maximum Suppression. Default: 0.45'
    )
    
    parser.add_argument(
        '--model', '-m',
        type=str,
        default='yolov8n.pt',
        help='Path to YOLOv8 model weights. Default: yolov8n.pt'
    )
    
    parser.add_argument(
        '--device',
        type=str,
        default='cpu',
        choices=['cpu', 'cuda'],
        help='Device to run inference on. Default: cpu'
    )
    
    parser.add_argument(
        '--no-save-images',
        action='store_true',
        help='Skip saving annotated images (only create JSON logs)'
    )
    
    parser.add_argument(
        '--no-save-logs',
        action='store_true',
        help='Skip saving JSON logs (only create annotated images)'
    )
    
    parser.add_argument(
        '--comparison',
        action='store_true',
        help='Create side-by-side comparison images (original vs annotated)'
    )
    
    parser.add_argument(
        '--extensions',
        nargs='+',
        default=['.jpg', '.jpeg', '.png', '.bmp'],
        help='Image file extensions to process. Default: .jpg .jpeg .png .bmp'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    return parser


def find_images(input_path: str, extensions: List[str]) -> List[str]:
    """
    Find all image files in the input path.
    
    Args:
        input_path: File or directory path
        extensions: List of valid extensions
    
    Returns:
        List of image file paths
    """
    images = []
    
    # Normalize extensions to lowercase
    extensions = [ext.lower() if ext.startswith('.') else f'.{ext.lower()}' 
                  for ext in extensions]
    
    path = Path(input_path)
    
    if path.is_file():
        # Single file
        if path.suffix.lower() in extensions:
            images.append(str(path))
        else:
            logger.warning(f"File {input_path} has unsupported extension")
    
    elif path.is_dir():
        # Directory - find all images
        for ext in extensions:
            images.extend([str(f) for f in path.glob(f'*{ext}')])
            images.extend([str(f) for f in path.glob(f'*{ext.upper()}')])
    
    else:
        raise ValueError(f"Input path does not exist: {input_path}")
    
    # Remove duplicates and sort
    images = sorted(list(set(images)))
    
    return images


def process_images(
    images: List[str],
    detector: GloveDetector,
    visualizer: DetectionVisualizer,
    logger_obj: DetectionLogger,
    output_dir: Path,
    save_images: bool = True,
    save_logs: bool = True,
    create_comparison: bool = False
) -> Tuple[int, int]:
    """
    Process a batch of images.
    
    Args:
        images: List of image paths
        detector: GloveDetector instance
        visualizer: DetectionVisualizer instance
        logger_obj: DetectionLogger instance
        output_dir: Output directory
        save_images: Whether to save annotated images
        save_logs: Whether to save JSON logs
        create_comparison: Whether to create comparison images
    
    Returns:
        Tuple of (images_processed, total_detections)
    """
    images_processed = 0
    total_detections = 0
    
    # Create output directories
    if save_images:
        images_output_dir = output_dir / 'output'
        images_output_dir.mkdir(parents=True, exist_ok=True)
    
    if create_comparison:
        comparison_output_dir = output_dir / 'comparisons'
        comparison_output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create progress bar if available
    iterator = tqdm(images, desc="Processing images") if HAS_TQDM else images
    
    start_time = time.time()
    
    for img_path in iterator:
        try:
            # Get filename
            filename = Path(img_path).name
            
            # Detect
            detections = detector.detect_image(img_path)
            total_detections += len(detections)
            
            # Save annotated image
            if save_images:
                annotated_img = visualizer.draw_detections(img_path, detections)
                output_path = images_output_dir / filename
                visualizer.save_image(annotated_img, str(output_path))
            
            # Save comparison image
            if create_comparison:
                comparison_img = visualizer.create_comparison_view(img_path, detections)
                comparison_path = comparison_output_dir / f"comparison_{filename}"
                visualizer.save_image(comparison_img, str(comparison_path))
            
            # Log detections
            if save_logs:
                logger_obj.log_detections(filename, detections)
            
            images_processed += 1
            
            # Update progress bar description
            if HAS_TQDM:
                iterator.set_postfix({
                    'detections': len(detections),
                    'total': total_detections
                })
        
        except Exception as e:
            logger.error(f"Failed to process {img_path}: {e}")
            continue
    
    elapsed_time = time.time() - start_time
    
    # Print summary
    print("\n" + "=" * 70)
    print("PROCESSING COMPLETE")
    print("=" * 70)
    print(f"Images processed:     {images_processed}/{len(images)}")
    print(f"Total detections:     {total_detections}")
    print(f"Average per image:    {total_detections/max(images_processed, 1):.2f}")
    print(f"Processing time:      {elapsed_time:.2f}s")
    print(f"Average time/image:   {elapsed_time/max(images_processed, 1):.2f}s")
    print("=" * 70)
    
    return images_processed, total_detections


def main():
    """Main execution function."""
    
    # Parse arguments
    parser = setup_argparse()
    args = parser.parse_args()
    
    # Set logging level
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Print header
    print("\n" + "=" * 70)
    print("GLOVE DETECTION SYSTEM")
    print("=" * 70)
    print(f"Input:       {args.input}")
    print(f"Output:      {args.output}")
    print(f"Model:       {args.model}")
    print(f"Confidence:  {args.confidence}")
    print(f"Device:      {args.device}")
    print("=" * 70 + "\n")
    
    # Validate arguments
    if not 0 <= args.confidence <= 1:
        parser.error("Confidence must be between 0 and 1")
    
    if not 0 <= args.iou <= 1:
        parser.error("IoU threshold must be between 0 and 1")
    
    # Create output directory
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find images
    logger.info("Searching for images...")
    try:
        images = find_images(args.input, args.extensions)
    except Exception as e:
        logger.error(f"Failed to find images: {e}")
        sys.exit(1)
    
    if not images:
        logger.error("No images found!")
        sys.exit(1)
    
    print(f"Found {len(images)} image(s)\n")
    
    # Initialize components
    logger.info("Initializing detector...")
    try:
        detector = GloveDetector(
            model_path=args.model,
            confidence_threshold=args.confidence,
            iou_threshold=args.iou,
            device=args.device
        )
    except Exception as e:
        logger.error(f"Failed to initialize detector: {e}")
        sys.exit(1)
    
    logger.info("Initializing visualizer...")
    visualizer = DetectionVisualizer(
        thickness=3,
        font_scale=0.7,
        show_confidence=True
    )
    
    logger.info("Initializing logger...")
    logs_dir = output_dir / 'logs'
    detection_logger = DetectionLogger(
        output_dir=str(logs_dir),
        pretty_print=True,
        add_timestamp=True
    )
    
    # Process images
    logger.info("Starting detection...\n")
    
    try:
        images_processed, total_detections = process_images(
            images=images,
            detector=detector,
            visualizer=visualizer,
            logger_obj=detection_logger,
            output_dir=output_dir,
            save_images=not args.no_save_images,
            save_logs=not args.no_save_logs,
            create_comparison=args.comparison
        )
    except KeyboardInterrupt:
        logger.warning("\nProcessing interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Processing failed: {e}")
        sys.exit(1)
    
    # Save summary
    if not args.no_save_logs:
        logger.info("Saving detection summary...")
        summary_path = detection_logger.save_summary()
        print(f"\nDetection summary saved to: {summary_path}")
    
    # Print output locations
    print("\nOutput files:")
    if not args.no_save_images:
        print(f"  - Annotated images: {output_dir / 'output'}")
    if args.comparison:
        print(f"  - Comparison images: {output_dir / 'comparisons'}")
    if not args.no_save_logs:
        print(f"  - JSON logs: {logs_dir}")
    
    print("\n✓ Detection complete!\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
