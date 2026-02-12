"""
Lightweight Demo Server - For Testing Without Full Dependencies
===============================================================

This is a simplified version of the web app that runs WITHOUT needing
YOLOv8, PyTorch, or OpenCV. It demonstrates the UI and shows how the
system works with mock detections.

Use this while the full dependencies are installing!

Author: Detection Pipeline Team
"""

import os
import json
from datetime import datetime
from pathlib import Path

try:
    from flask import Flask, render_template, request, jsonify
    from flask_cors import CORS
    from werkzeug.utils import secure_filename
    FLASK_AVAILABLE = True
except ImportError:
    print("❌ Flask not yet installed. Please wait for pip install to complete.")
    print("   You can check progress in your terminal.")
    FLASK_AVAILABLE = False
    exit(1)

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'demo-secret-key'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['UPLOAD_FOLDER'] = Path('uploads')
app.config['OUTPUT_FOLDER'] = Path('output')
app.config['LOGS_FOLDER'] = Path('logs')

CORS(app)

# Create directories
for folder in [app.config['UPLOAD_FOLDER'], 
               app.config['OUTPUT_FOLDER'], 
               app.config['LOGS_FOLDER']]:
    folder.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'webp'}

def allowed_file(filename: str) -> bool:
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/')
def index():
    """Render main page."""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'mode': 'demo',
        'message': 'Running in demo mode - full detection requires dependencies to complete installing'
    })


@app.route('/api/detect', methods=['POST'])
def detect():
    """
    Demo detection endpoint.
    Returns mock detection results until full system is installed.
    """
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'Empty filename'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'Invalid file type. Allowed: {ALLOWED_EXTENSIONS}'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        filepath = app.config['UPLOAD_FOLDER'] / unique_filename
        file.save(str(filepath))
        
        # Get confidence from request
        confidence = request.form.get('confidence', 0.5, type=float)
        
        # MOCK DETECTION RESULTS (for demo purposes)
        mock_detections = [
            {
                "label": "gloved_hand",
                "confidence": 0.92,
                "bbox": [150.5, 200.3, 350.8, 450.6]
            },
            {
                "label": "bare_hand",
                "confidence": 0.85,
                "bbox": [500.2, 180.7, 680.4, 420.9]
            }
        ]
        
        # Create mock response
        response = {
            'success': True,
            'filename': filename,
            'timestamp': timestamp,
            'detections': mock_detections,
            'summary': {
                'total_count': 2,
                'by_class': {
                    'gloved_hand': 1,
                    'bare_hand': 1
                },
                'average_confidence': 0.885
            },
            'images': {
                'original': '/static/placeholder.jpg',  # Would be base64 in full version
                'annotated': '/static/placeholder.jpg'
            },
            'mode': 'demo',
            'note': 'This is demo data. Install full dependencies for real detection.'
        }
        
        # Save mock log
        log_entry = {
            'filename': filename,
            'timestamp': timestamp,
            'detections': mock_detections,
            'summary': response['summary'],
            'mode': 'demo'
        }
        
        log_path = app.config['LOGS_FOLDER'] / f"{Path(filename).stem}_detections.json"
        with open(log_path, 'w') as f:
            json.dump(log_entry, f, indent=2)
        
        return jsonify(response)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get configuration."""
    return jsonify({
        'mode': 'demo',
        'model_info': {
            'model_path': 'yolov8n.pt (not loaded - demo mode)',
            'device': 'cpu',
            'class_names': {0: 'bare_hand', 1: 'gloved_hand'}
        },
        'allowed_extensions': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': 16,
        'note': 'Running in demo mode until dependencies finish installing'
    })


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get statistics."""
    # Count JSON files in logs
    log_files = list(app.config['LOGS_FOLDER'].glob('*.json'))
    
    return jsonify({
        'images_processed': len(log_files),
        'mode': 'demo',
        'output_directory': str(app.config['LOGS_FOLDER'])
    })


if __name__ == '__main__':
    print("\n" + "=" * 70)
    print("GLOVE DETECTION WEB APPLICATION - DEMO MODE")
    print("=" * 70)
    print()
    print("⚠️  Running in DEMO mode (showing mock detections)")
    print("   Full detection will work once dependencies finish installing")
    print()
    print("Starting server...")
    print("Access the application at: http://localhost:5000")
    print()
    print("=" * 70)
    print()
    
    # Run development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
