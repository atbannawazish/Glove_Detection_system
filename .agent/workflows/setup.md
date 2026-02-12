---
description: Complete setup and running workflow for the Glove Detection System
---

# Setup and Run Workflow

This workflow guides you through setting up and running the Glove Detection System from scratch.

---

## Prerequisites Check

Before starting, ensure you have:

- ✅ Python 3.8 or higher installed
- ✅ pip package manager
- ✅ Internet connection (for downloading dependencies and models)
- ✅ At least 2GB free disk space

**Check Python version:**
```powershell
python --version
```

If not installed, download from: https://www.python.org/downloads/

---

## Step 1: Navigate to Project Directory

```powershell
# Navigate to the assignment folder
cd C:\Users\atban\OneDrive\Desktop\assignment
```

---

## Step 2: Install Dependencies

**Install all required Python packages:**

// turbo
```powershell
pip install -r requirements.txt
```

This will install:
- ultralytics (YOLOv8)
- opencv-python (image processing)
- flask (web framework)
- torch (deep learning)
- pillow, numpy, tqdm, and other utilities

**Note:** Installation may take 5-10 minutes depending on your internet speed.

---

## Step 3: Verify Installation

**Check if key packages are installed:**

// turbo
```powershell
python -c "import ultralytics; import cv2; import flask; print('✓ All packages installed successfully!')"
```

If you see the success message, proceed to the next step.

---

## Step 4: Download YOLOv8 Model (First Time Only)

The YOLOv8 model will automatically download on first use, but you can download it manually:

```powershell
python -c "from ultralytics import YOLO; model = YOLO('yolov8n.pt'); print('✓ Model downloaded successfully!')"
```

---

## Step 5: Running the System

You have two options: **CLI (Command-Line)** or **Web UI** (Recommended for beginners)

### Option A: Command-Line Interface (CLI)

**Navigate to the detection directory:**

```powershell
cd submission\Part_1_Glove_Detection
```

**Run detection on a single image:**

```powershell
python detection_script.py --input path\to\your\image.jpg --output results\
```

**Run detection on a folder of images:**

```powershell
python detection_script.py --input path\to\images\folder --output results\ --confidence 0.5
```

**Run with comparison images (side-by-side views):**

```powershell
python detection_script.py --input path\to\images --output results\ --comparison
```

**View all CLI options:**

```powershell
python detection_script.py --help
```

---

### Option B: Web Interface (Recommended)

**Navigate to the web UI directory:**

```powershell
cd submission\Part_1_Glove_Detection\web_ui
```

**Start the Flask web server:**

```powershell
python app.py
```

**You should see:**
```
======================================================================
GLOVE DETECTION WEB APPLICATION
======================================================================
Starting server...
Access the application at: http://localhost:5000
======================================================================

 * Running on http://0.0.0.0:5000
```

**Open your browser and go to:**
```
http://localhost:5000
```

**Using the Web UI:**
1. Drag and drop an image or click to browse
2. Adjust the confidence threshold using the slider
3. Click "Analyze Image"
4. View results with side-by-side comparison
5. Download annotated images or JSON logs

**To stop the server:**
Press `Ctrl+C` in the terminal

---

## Step 6: Understanding the Output

### CLI Output Structure

After running the CLI, you'll find:

```
results/
├── output/              # Annotated images with bounding boxes
│   ├── image1.jpg
│   ├── image2.jpg
│   └── ...
├── logs/                # JSON detection logs
│   ├── image1_detections.json
│   ├── image2_detections.json
│   └── detection_summary.json
└── comparisons/         # Side-by-side comparisons (if --comparison used)
    ├── comparison_image1.jpg
    └── ...
```

### JSON Log Format

Each detection log contains:
- Filename
- Timestamp
- List of detections with:
  - Label (gloved_hand or bare_hand)
  - Confidence score (0-1)
  - Bounding box coordinates [x1, y1, x2, y2]
- Summary statistics

**Example:**
```json
{
  "filename": "worker.jpg",
  "detections": [
    {
      "label": "gloved_hand",
      "confidence": 0.92,
      "bbox": [150.5, 200.3, 350.8, 450.6]
    }
  ],
  "summary": {
    "total_count": 1,
    "by_class": {"gloved_hand": 1},
    "average_confidence": 0.92
  }
}
```

---

## Step 7: Testing with Sample Images

### Get Sample Images

You can:
1. **Download from the web:** Search for "worker with gloves" images
2. **Use Roboflow:** https://universe.roboflow.com/ (search "glove detection")
3. **Take your own photos:** Test with your own hands wearing gloves

### Create Test Directory

```powershell
# From the assignment directory
mkdir submission\Part_1_Glove_Detection\dataset\test_images
```

**Copy your test images to this folder, then run:**

```powershell
cd submission\Part_1_Glove_Detection
python detection_script.py --input dataset\test_images --output results\ --confidence 0.5
```

---

## Step 8: Adjusting Performance

### Confidence Threshold

- **Lower (0.3-0.4):** More detections, may include false positives
- **Medium (0.5-0.6):** Balanced (recommended)
- **Higher (0.7-0.9):** Fewer detections, higher precision

**Example:**
```powershell
python detection_script.py --input images\ --output results\ --confidence 0.4
```

### Using GPU (If Available)

If you have an NVIDIA GPU with CUDA:

```powershell
python detection_script.py --input images\ --output results\ --device cuda
```

This is 10-20x faster than CPU!

---

## Troubleshooting

### Issue: "No module named 'ultralytics'"

**Solution:**
```powershell
pip install ultralytics
```

### Issue: "CUDA out of memory"

**Solution:**
```powershell
# Force CPU usage
python detection_script.py --input images\ --output results\ --device cpu
```

### Issue: "No detections found"

**Solutions:**
1. Lower confidence threshold: `--confidence 0.3`
2. Check if image contains visible hands
3. Ensure image quality is good (not too blurry)

### Issue: "Port 5000 already in use" (Web UI)

**Solution:**
```powershell
# Use a different port
cd submission\Part_1_Glove_Detection\web_ui
# Edit app.py, change: app.run(port=5001)
python app.py
# Access at http://localhost:5001
```

### Issue: "ImportError: DLL load failed"

**Solution (Windows):**
```powershell
pip install --upgrade --force-reinstall opencv-python
```

---

## Next Steps

### Beginner Path
1. ✅ Run CLI on a few test images
2. ✅ Try the web interface
3. ✅ Experiment with different confidence thresholds
4. ✅ Review the generated JSON logs
5. ✅ Read the [Part 1 README](../../submission/Part_1_Glove_Detection/README.md)

### Advanced Path
1. 📊 Fine-tune the model on custom data
2. 📹 Process video files frame-by-frame
3. 🐳 Deploy with Docker
4. 🔄 Implement real-time webcam detection
5. 📈 Add analytics dashboard

---

## Quick Reference Commands

**Install dependencies:**
```powershell
pip install -r requirements.txt
```

**CLI - Single image:**
```powershell
python detection_script.py --input image.jpg --output results\
```

**CLI - Batch processing:**
```powershell
python detection_script.py --input images\ --output results\ --confidence 0.5
```

**Web UI:**
```powershell
cd submission\Part_1_Glove_Detection\web_ui
python app.py
# Open: http://localhost:5000
```

**Get help:**
```powershell
python detection_script.py --help
```

---

## Additional Resources

- **YOLOv8 Documentation:** https://docs.ultralytics.com
- **Flask Documentation:** https://flask.palletsprojects.com
- **OpenCV Tutorials:** https://docs.opencv.org/4.x/d6/d00/tutorial_py_root.html
- **Part 1 README:** Full technical documentation
- **Part 2 Answers:** Computer vision reasoning questions

---

**Last Updated:** February 2024  
**Workflow Version:** 1.0
