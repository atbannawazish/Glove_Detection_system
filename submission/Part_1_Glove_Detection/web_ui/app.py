"""
Flask Web Application for Glove Detection
==========================================

Professional web interface for the glove detection system.

Features:
- Drag-and-drop file upload
- Real-time detection processing
- Visual results display
- Download annotated images and JSON logs
- RESTful API architecture

Author: Detection Pipeline Team
"""

import os
import sys
import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List
import base64
from io import BytesIO

from flask import Flask, render_template, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
import cv2
import numpy as np
from PIL import Image

# Add core module to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.detector import GloveDetector, Detection
from core.visualizer import DetectionVisualizer
from core.logger import DetectionLogger

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'glove-detection-secret-key-change-in-production'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = Path('uploads')
app.config['OUTPUT_FOLDER'] = Path('output')
app.config['LOGS_FOLDER'] = Path('logs')

# Enable CORS for development
CORS(app)

# Create necessary directories
for folder in [app.config['UPLOAD_FOLDER'], 
               app.config['OUTPUT_FOLDER'], 
               app.config['LOGS_FOLDER']]:
    folder.mkdir(parents=True, exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'webp'}

# Initialize detection components (lazy loading)
detector = None
visualizer = None
detection_logger = None


def init_components(model_path='yolov8n.pt'):
    """
    Initialize detection components (lazy loading).
    
    Args:
        model_path: Path to YOLOv8 model
    """
    global detector, visualizer, detection_logger
    
    if detector is None:
        logger.info("Initializing detection components...")
        
        detector = GloveDetector(
            model_path=model_path,
            confidence_threshold=0.5,
            device='cpu'
        )
        
        visualizer = DetectionVisualizer(
            thickness=3,
            font_scale=0.7,
            show_confidence=True
        )
        
        detection_logger = DetectionLogger(
            output_dir=str(app.config['LOGS_FOLDER']),
            pretty_print=True,
            add_timestamp=True
        )
        
        logger.info("Components initialized successfully")


def allowed_file(filename: str) -> bool:
    """
    Check if file extension is allowed.
    
    Args:
        filename: Name of the file
    
    Returns:
        True if extension is allowed
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def image_to_base64(image: np.ndarray) -> str:
    """
    Convert OpenCV image to base64 string.
    
    Args:
        image: Image as numpy array
    
    Returns:
        Base64-encoded string
    """
    # Convert BGR to RGB
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    
    # Convert to PIL Image
    pil_img = Image.fromarray(image_rgb)
    
    # Save to BytesIO
    buffered = BytesIO()
    pil_img.save(buffered, format="JPEG", quality=95)
    
    # Encode to base64
    img_str = base64.b64encode(buffered.getvalue()).decode()
    
    return f"data:image/jpeg;base64,{img_str}"


@app.route('/')
def index():
    """Render main page."""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint.
    
    Returns:
        JSON response with system status
    """
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'model_loaded': detector is not None
    })


@app.route('/api/detect', methods=['POST'])
def detect():
    """
    Main detection endpoint.
    
    Expects:
        - file: Image file
        - confidence: Optional confidence threshold (0-1)
    
    Returns:
        JSON response with detection results and annotated image
    """
    try:
        # Initialize components if needed
        init_components()
        
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        # Check if file is valid
        if file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'Invalid file type. Allowed: {ALLOWED_EXTENSIONS}'}), 400
        
        # Get confidence threshold from request
        confidence = request.form.get('confidence', 0.5, type=float)
        
        if not 0 <= confidence <= 1:
            return jsonify({'error': 'Confidence must be between 0 and 1'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = app.config['UPLOAD_FOLDER'] / unique_filename
        
        file.save(str(filepath))
        logger.info(f"File saved: {filepath}")
        
        # Read image
        image = cv2.imread(str(filepath))
        
        if image is None:
            return jsonify({'error': 'Failed to read image'}), 500
        
        # Perform detection
        logger.info(f"Running detection on {filename}...")
        detections = detector.detect_image(str(filepath), conf_threshold=confidence)
        
        # Create annotated image
        annotated_image = visualizer.draw_detections(image, detections)
        
        # Save annotated image
        output_filename = f"annotated_{unique_filename}"
        output_path = app.config['OUTPUT_FOLDER'] / output_filename
        cv2.imwrite(str(output_path), annotated_image)
        
        # Log detections
        log_entry = detection_logger.log_detections(
            filename=filename,
            detections=detections,
            save_individual=True,
            image_metadata={
                'upload_time': timestamp,
                'confidence_threshold': confidence,
                'image_size': image.shape[:2][::-1]  # (width, height)
            }
        )
        
        # Convert images to base64 for web display
        original_base64 = image_to_base64(image)
        annotated_base64 = image_to_base64(annotated_image)
        
        # Prepare response
        response = {
            'success': True,
            'filename': filename,
            'timestamp': timestamp,
            'detections': [det.to_dict() for det in detections],
            'summary': log_entry['summary'],
            'images': {
                'original': original_base64,
                'annotated': annotated_base64
            },
            'download_links': {
                'image': f'/api/download/image/{output_filename}',
                'json': f'/api/download/json/{filename}'
            }
        }
        
        logger.info(f"Detection complete: {len(detections)} object(s) found")
        
        return jsonify(response)
    
    except Exception as e:
        logger.error(f"Detection failed: {e}", exc_info=True)
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/image/<filename>', methods=['GET'])
def download_image(filename):
    """
    Download annotated image.
    
    Args:
        filename: Name of the file to download
    
    Returns:
        Image file
    """
    try:
        filepath = app.config['OUTPUT_FOLDER'] / secure_filename(filename)
        
        if not filepath.exists():
            return jsonify({'error': 'File not found'}), 404
        
        return send_file(
            str(filepath),
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        logger.error(f"Download failed: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/download/json/<original_filename>', methods=['GET'])
def download_json(original_filename):
    """
    Download detection JSON log.
    
    Args:
        original_filename: Original image filename
    
    Returns:
        JSON file
    """
    try:
        # Find corresponding JSON file
        json_filename = Path(original_filename).stem + '_detections.json'
        json_path = app.config['LOGS_FOLDER'] / json_filename
        
        if not json_path.exists():
            return jsonify({'error': 'Log file not found'}), 404
        
        return send_file(
            str(json_path),
            as_attachment=True,
            download_name=json_filename
        )
    
    except Exception as e:
        logger.error(f"Download failed: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """
    Get current configuration.
    
    Returns:
        JSON with configuration details
    """
    init_components()
    
    config = {
        'model_info': detector.get_model_info(),
        'allowed_extensions': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': app.config['MAX_CONTENT_LENGTH'] / (1024 * 1024)
    }
    
    return jsonify(config)


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """
    Get processing statistics.
    
    Returns:
        JSON with statistics
    """
    init_components()
    
    stats = detection_logger.get_statistics()
    
    return jsonify(stats)


@app.errorhandler(413)
def file_too_large(e):
    """Handle file too large error."""
    return jsonify({
        'error': 'File too large',
        'max_size_mb': app.config['MAX_CONTENT_LENGTH'] / (1024 * 1024)
    }), 413


@app.errorhandler(500)
def internal_error(e):
    """Handle internal server error."""
    logger.error(f"Internal server error: {e}")
    return jsonify({'error': 'Internal server error'}), 500


# Development server entry point
if __name__ == '__main__':
    print("\n" + "=" * 70)
    print("GLOVE DETECTION WEB APPLICATION")
    print("=" * 70)
    print("Starting server...")
    print("Access the application at: http://localhost:5000")
    print("=" * 70 + "\n")
    
    # Run development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True  # Set to False in production
    )
