/**
 * Glove Detection System - Frontend JavaScript
 * ==============================================
 * 
 * Handles all client-side interactions for the detection system.
 * 
 * Features:
 * - Drag-and-drop file upload
 * - Real-time AJAX communication with backend
 * - Dynamic UI updates
 * - Toast notifications
 * - Image preview and comparison
 * 
 * Author: Detection Pipeline Team
 */

// Global variables
let selectedFile = null;
let currentResults = null;

// DOM Elements
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const detectButton = document.getElementById('detectButton');
const confidenceSlider = document.getElementById('confidenceSlider');
const confidenceValue = document.getElementById('confidenceValue');
const resultsSection = document.getElementById('resultsSection');

// ============================================
// Initialization
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    checkServerHealth();
});

function initializeEventListeners() {
    // Upload area click
    uploadArea.addEventListener('click', () => fileInput.click());
    
    // File input change
    fileInput.addEventListener('change', handleFileSelect);
    
    // Drag and drop
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // Confidence slider
    confidenceSlider.addEventListener('input', updateConfidenceValue);
    
    // Detect button
    detectButton.addEventListener('click', performDetection);
}

// ============================================
// Server Health Check
// ============================================

async function checkServerHealth() {
    try {
        const response = await fetch('/api/health');
        const data = await response.json();
        
        if (data.status === 'healthy') {
            console.log('✓ Server is healthy');
        }
    } catch (error) {
        showToast('Warning: Could not connect to server', 'error');
        console.error('Health check failed:', error);
    }
}

// ============================================
// File Upload Handling
// ============================================

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) {
        validateAndSetFile(file);
    }
}

function handleDragOver(event) {
    event.preventDefault();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(event) {
    event.preventDefault();
    uploadArea.classList.remove('dragover');
}

function handleDrop(event) {
    event.preventDefault();
    uploadArea.classList.remove('dragover');
    
    const file = event.dataTransfer.files[0];
    if (file) {
        validateAndSetFile(file);
    }
}

function validateAndSetFile(file) {
    // Validate file type
    const validTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/bmp', 'image/webp'];
    if (!validTypes.includes(file.type)) {
        showToast('Invalid file type. Please upload an image.', 'error');
        return;
    }
    
    // Validate file size (16MB limit)
    const maxSize = 16 * 1024 * 1024; // 16MB
    if (file.size > maxSize) {
        showToast('File too large. Maximum size is 16MB.', 'error');
        return;
    }
    
    // Set file and update UI
    selectedFile = file;
    updateUploadUI(file);
    detectButton.disabled = false;
    
    showToast(`Selected: ${file.name}`, 'success');
}

function updateUploadUI(file) {
    const icon = uploadArea.querySelector('.upload-icon');
    const h3 = uploadArea.querySelector('h3');
    const p = uploadArea.querySelector('p');
    
    // Update text
    h3.textContent = file.name;
    p.textContent = `${(file.size / 1024 / 1024).toFixed(2)} MB`;
    
    // Change icon to checkmark
    icon.innerHTML = `
        <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
            <circle cx="32" cy="32" r="30" stroke="currentColor" stroke-width="2" fill="rgba(16, 185, 129, 0.1)"/>
            <path d="M20 32L28 40L44 24" stroke="#10b981" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
    `;
    
    uploadArea.style.borderColor = '#10b981';
}

// ============================================
// Confidence Slider
// ============================================

function updateConfidenceValue(event) {
    const value = (event.target.value / 100).toFixed(2);
    confidenceValue.textContent = value;
}

// ============================================
// Detection Processing
// ============================================

async function performDetection() {
    if (!selectedFile) {
        showToast('Please select an image first', 'error');
        return;
    }
    
    // Prepare form data
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('confidence', confidenceSlider.value / 100);
    
    // Update button state
    setDetectButtonLoading(true);
    
    try {
        // Send request
        const response = await fetch('/api/detect', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Detection failed');
        }
        
        // Parse results
        const results = await response.json();
        currentResults = results;
        
        // Display results
        displayResults(results);
        
        showToast('Detection complete!', 'success');
        
    } catch (error) {
        console.error('Detection error:', error);
        showToast(`Error: ${error.message}`, 'error');
    } finally {
        setDetectButtonLoading(false);
    }
}

function setDetectButtonLoading(loading) {
    const btnText = detectButton.querySelector('.btn-text');
    const btnLoader = detectButton.querySelector('.btn-loader');
    
    if (loading) {
        btnText.hidden = true;
        btnLoader.hidden = false;
        detectButton.disabled = true;
    } else {
        btnText.hidden = false;
        btnLoader.hidden = true;
        detectButton.disabled = false;
    }
}

// ============================================
// Results Display
// ============================================

function displayResults(results) {
    // Show results section
    resultsSection.hidden = false;
    
    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
    
    // Update summary cards
    updateSummaryCards(results);
    
    // Update images
    updateImages(results);
    
    // Update detection details
    updateDetectionDetails(results);
}

function updateSummaryCards(results) {
    const summary = results.summary;
    
    // Count by class
    const glovedCount = summary.by_class['gloved_hand'] || 0;
    const bareCount = summary.by_class['bare_hand'] || 0;
    const totalCount = summary.total_count;
    
    // Update cards
    document.getElementById('glovedCount').textContent = glovedCount;
    document.getElementById('bareCount').textContent = bareCount;
    document.getElementById('totalCount').textContent = totalCount;
}

function updateImages(results) {
    const originalImage = document.getElementById('originalImage');
    const annotatedImage = document.getElementById('annotatedImage');
    
    // Set image sources
    originalImage.src = results.images.original;
    annotatedImage.src = results.images.annotated;
}

function updateDetectionDetails(results) {
    const detectionList = document.getElementById('detectionList');
    detectionList.innerHTML = '';
    
    if (results.detections.length === 0) {
        detectionList.innerHTML = '<p style="color: var(--text-secondary); text-align: center;">No detections found. Try lowering the confidence threshold.</p>';
        return;
    }
    
    // Create detection items
    results.detections.forEach((detection, index) => {
        const item = createDetectionItem(detection, index + 1);
        detectionList.appendChild(item);
    });
}

function createDetectionItem(detection, index) {
    const item = document.createElement('div');
    item.className = `detection-item ${detection.label.replace('_', '-')}`;
    
    const labelClass = detection.label === 'gloved_hand' ? 'gloved' : 'bare';
    const labelText = detection.label.replace('_', ' ').toUpperCase();
    
    item.innerHTML = `
        <div class="detection-info">
            <strong>#${index}</strong>
            <span class="detection-badge ${labelClass}">${labelText}</span>
            <span>Confidence: ${(detection.confidence * 100).toFixed(1)}%</span>
        </div>
        <div style="color: var(--text-muted); font-size: 0.875rem;">
            Bbox: [${detection.bbox.map(v => v.toFixed(0)).join(', ')}]
        </div>
    `;
    
    return item;
}

// ============================================
// Download Functions
// ============================================

function downloadImage() {
    if (!currentResults) return;
    
    const link = document.createElement('a');
    link.href = currentResults.download_links.image;
    link.download = `annotated_${currentResults.filename}`;
    link.click();
    
    showToast('Downloading annotated image...', 'success');
}

function downloadJSON() {
    if (!currentResults) return;
    
    const link = document.createElement('a');
    link.href = currentResults.download_links.json;
    link.download = `${currentResults.filename}_detections.json`;
    link.click();
    
    showToast('Downloading JSON log...', 'success');
}

function resetUpload() {
    // Reset file selection
    selectedFile = null;
    fileInput.value = '';
    
    // Reset upload area
    const icon = uploadArea.querySelector('.upload-icon');
    const h3 = uploadArea.querySelector('h3');
    const p = uploadArea.querySelectorAll('p');
    
    icon.innerHTML = `
        <svg width="64" height="64" viewBox="0 0 64 64" fill="none">
            <circle cx="32" cy="32" r="30" stroke="currentColor" stroke-width="2" stroke-dasharray="4 4" opacity="0.3"/>
            <path d="M32 20V44M20 32H44" stroke="currentColor" stroke-width="3" stroke-linecap="round"/>
        </svg>
    `;
    
    h3.textContent = 'Drop your image here';
    p[0].textContent = 'or click to browse';
    uploadArea.style.borderColor = '';
    
    // Disable detect button
    detectButton.disabled = true;
    
    // Hide results
    resultsSection.hidden = true;
    
    // Scroll to top
    window.scrollTo({ top: 0, behavior: 'smooth' });
}

// ============================================
// Statistics and Info Modals
// ============================================

async function showStatistics() {
    try {
        const response = await fetch('/api/statistics');
        const stats = await response.json();
        
        const message = `
            <strong>Processing Statistics:</strong><br>
            Images Processed: ${stats.images_processed}<br>
            Total Detections: ${stats.total_detections}<br>
            Average per Image: ${stats.average_detections_per_image || 0}
        `;
        
        showToast(message, 'info');
    } catch (error) {
        showToast('Failed to load statistics', 'error');
    }
}

async function showInfo() {
    try {
        const response = await fetch('/api/config');
        const config = await response.json();
        
        const message = `
            <strong>System Information:</strong><br>
            Model: ${config.model_info.model_path}<br>
            Device: ${config.model_info.device}<br>
            Classes: ${Object.values(config.model_info.class_names).join(', ')}
        `;
        
        showToast(message, 'info');
    } catch (error) {
        showToast('Failed to load information', 'error');
    }
}

// ============================================
// Toast Notifications
// ============================================

function showToast(message, type = 'info') {
    const toast = document.getElementById('toast');
    
    toast.innerHTML = message;
    toast.className = `toast ${type}`;
    toast.hidden = false;
    
    // Auto-hide after 4 seconds
    setTimeout(() => {
        toast.hidden = true;
    }, 4000);
}

// ============================================
// Utility Functions
// ============================================

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// ============================================
// Export functions for use in HTML
// ============================================

// Make functions available globally for onclick handlers
window.downloadImage = downloadImage;
window.downloadJSON = downloadJSON;
window.resetUpload = resetUpload;
window.showStatistics = showStatistics;
window.showInfo = showInfo;
