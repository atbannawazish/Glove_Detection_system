# Deployment Guide - Glove Detection System

This guide provides instructions for deploying the Glove Detection System to various platforms.

---

## 📋 Pre-Deployment Checklist

Before deploying, ensure:
- ✅ All dependencies in `requirements.txt` are installed
- ✅ Code runs successfully locally
- ✅ Model file (`yolov8n.pt`) is available or will download on first run
- ✅ All tests pass (if implemented)
- ✅ Environment variables are configured (if needed)

---

## 🌐 Deployment Options

### Option 1: Local Deployment (Development)

**Already working!** You're running it now:

```powershell
cd submission\Part_1_Glove_Detection\web_ui
python app.py
```

Access at: `http://localhost:5000`

---

### Option 2: GitHub Pages (Documentation Only)

GitHub Pages can host the documentation (README files), but not the Python backend.

**Steps:**
1. Push code to GitHub (see below)
2. Go to repository Settings → Pages
3. Select branch `main` and folder `/docs` or root
4. Your documentation will be live at: `https://yourusername.github.io/repository-name`

---

### Option 3: Heroku Deployment

Heroku can host the full Flask application.

**Requirements:**
1. Create `Procfile`:
```
web: gunicorn --chdir submission/Part_1_Glove_Detection/web_ui app:app
```

2. Add to `requirements.txt`:
```
gunicorn
```

3. Deploy:
```bash
heroku create your-app-name
git push heroku main
heroku open
```

**Note**: Free tier may be slow for YOLOv8 inference. Consider upgraded plans.

---

### Option 4: Docker Deployment

Create a Docker container for easy deployment anywhere.

**Create `Dockerfile`:**
```dockerfile
FROM python:3.9-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

# Expose port
EXPOSE 5000

# Run app
CMD ["python", "submission/Part_1_Glove_Detection/web_ui/app.py"]
```

**Build and run:**
```bash
docker build -t glove-detection .
docker run -p 5000:5000 glove-detection
```

---

### Option 5: AWS EC2 Deployment

Deploy on Amazon EC2 for production use.

**Steps:**
1. Launch an EC2 instance (Ubuntu 22.04, t2.medium or larger)
2. SSH into instance
3. Install dependencies:
```bash
sudo apt update
sudo apt install python3-pip python3-dev nginx -y
```

4. Clone your repository:
```bash
git clone https://github.com/yourusername/glove-detection.git
cd glove-detection
```

5. Install Python dependencies:
```bash
pip3 install -r requirements.txt
```

6. Configure Nginx as reverse proxy (optional)
7. Use systemd to run as service

---

### Option 6: Google Cloud Platform (Cloud Run)

Serverless deployment using Docker.

**Steps:**
1. Install Google Cloud SDK
2. Build container:
```bash
gcloud builds submit --tag gcr.io/PROJECT-ID/glove-detection
```

3. Deploy:
```bash
gcloud run deploy --image gcr.io/PROJECT-ID/glove-detection --platform managed
```

---

### Option 7: Railway / Render (Recommended for Beginners)

Easy deployment with free tier.

**Railway.app:**
1. Connect GitHub repository
2. Railway auto-detects Python
3. Add start command: `python submission/Part_1_Glove_Detection/web_ui/app.py`
4. Deploy automatically!

**Render.com:**
1. Create new Web Service
2. Connect GitHub repo
3. Build command: `pip install -r requirements.txt`
4. Start command: `python submission/Part_1_Glove_Detection/web_ui/app.py`
5. Deploy!

---

## 🔒 Production Configuration

### Environment Variables

Create `.env` file (don't commit to Git):
```env
FLASK_ENV=production
SECRET_KEY=your-secret-key-here
MAX_FILE_SIZE=16777216
MODEL_PATH=models/yolov8n.pt
```

### Security Improvements

1. **Disable Debug Mode:**
```python
app.run(debug=False)
```

2. **Add Authentication:**
```python
from flask_httpauth import HTTPBasicAuth
auth = HTTPBasicAuth()
```

3. **Use HTTPS:**
- Get SSL certificate (Let's Encrypt)
- Configure reverse proxy (Nginx)

4. **Rate Limiting:**
```python
from flask_limiter import Limiter
limiter = Limiter(app)
```

---

## 📊 Performance Optimization

### For Production:

1. **Use Gunicorn** (production WSGI server):
```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

2. **Enable Caching:**
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'simple'})
```

3. **GPU Support:**
- Ensure CUDA-compatible GPU available
- Install `torch` with CUDA support
- Set device to `cuda` in detector

4. **Queue System for Heavy Processing:**
- Use Celery + Redis for async tasks
- Process detections in background

---

## 🚀 Quick Deploy Commands

### Push to GitHub:
```bash
git init
git add .
git commit -m "Initial commit - Glove Detection System"
git branch -M main
git remote add origin https://github.com/yourusername/glove-detection.git
git push -u origin main
```

### Deploy to Render (Free):
1. Push to GitHub (above)
2. Go to https://render.com
3. New → Web Service
4. Connect GitHub repo
5. Configure:
   - Build: `pip install -r requirements.txt`
   - Start: `python submission/Part_1_Glove_Detection/web_ui/app.py`
6. Create Web Service

**Your app will be live at:** `https://your-app.onrender.com`

---

## 🔍 Monitoring

### Basic Monitoring:

1. **Logging:**
```python
import logging
logging.basicConfig(filename='app.log', level=logging.INFO)
```

2. **Health Check Endpoint:**
Already implemented at `/api/health`

3. **Uptime Monitoring:**
- Use UptimeRobot (free)
- Ping `/api/health` every 5 minutes

---

## 💡 Recommendations

**For Learning/Demo:**
- ✅ Local deployment (what you're doing now)
- ✅ GitHub for code hosting
- ✅ Render or Railway for live demo (free tier)

**For Small Projects:**
- ✅ Railway / Render
- ✅ Docker on small VPS

**For Production:**
- ✅ AWS EC2 with load balancer
- ✅ Google Cloud Run
- ✅ Azure App Service

---

## 📝 Post-Deployment

After deploying:
1. ✅ Test all API endpoints
2. ✅ Upload sample images
3. ✅ Verify JSON logs are created
4. ✅ Check performance (response time)
5. ✅ Monitor error logs
6. ✅ Set up backups (if storing data)

---

## 🆘 Troubleshooting

**Issue: Model file too large for Git**
- Use Git LFS: `git lfs track "*.pt"`
- Or download on server: Model auto-downloads on first run

**Issue: Out of memory**
- Use smaller batch sizes
- Use `yolov8n` (nano) instead of larger models
- Increase server RAM

**Issue: Slow inference**
- Enable GPU support
- Use model quantization
- Implement request queuing

---

**Need help?** Check the main README or open an issue on GitHub!
