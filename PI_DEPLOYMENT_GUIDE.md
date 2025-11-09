# Raspberry Pi 4 Deployment Guide

## Project Backup Created
Your original project has been backed up to a timestamped folder.

## New Files for Pi Deployment

1. **yolo_pi_deploy.py** - Optimized YOLO detection for Pi
2. **requirements_pi.txt** - Python dependencies for Pi
3. **deploy_to_pi.sh** - Automated deployment script
4. **PI_DEPLOYMENT_GUIDE.md** - This guide

## Quick Start

### Step 1: Connect Raspberry Pi
Connect your Pi 4 Model B to your laptop via USB-C cable.

### Step 2: Enable SSH on Pi (First Time Only)
```bash
# On Pi terminal or via keyboard/monitor
sudo raspi-config
# Navigate to: Interface Options -> SSH -> Enable
```

### Step 3: Find Pi's Address
```bash
# From your laptop, try:
ping raspberrypi.local

# Or find IP:
ssh pi@raspberrypi.local
hostname -I  # Run this on Pi
```

### Step 4: Deploy Files
```bash
cd /home/shehriyar-ali-rustam/AI
./deploy_to_pi.sh
```

### Step 5: Setup on Pi
SSH into your Pi and run:
```bash
ssh pi@raspberrypi.local
cd ~/yolo_project

# Install system dependencies
sudo apt-get update
sudo apt-get install -y python3-opencv python3-pip libatlas-base-dev libopenblas-dev

# Install Python packages
pip3 install -r requirements_pi.txt
```

### Step 6: Test Detection
```bash
# Test with image
python3 yolo_pi_deploy.py --source bus.jpg

# Test with camera (USB camera)
python3 yolo_pi_deploy.py --source 0

# Fastest mode (320x240)
python3 yolo_pi_deploy.py --source 0 --img-size 320,240 --conf 0.5
```

## Performance Optimizations for Pi

### Resolution Options (Speed vs Quality)
- **320x240** - Fastest, good for real-time obstacle detection (~8-12 FPS on Pi 4)
- **416x320** - Balanced, better detection (~5-8 FPS)
- **640x480** - Best quality, slower (~3-5 FPS)

### Command Line Options
```bash
# Ultra-fast mode
python3 yolo_pi_deploy.py --source 0 --img-size 320,240 --conf 0.5

# Balanced mode
python3 yolo_pi_deploy.py --source 0 --img-size 416,320 --conf 0.4

# Headless mode (no display, for SSH)
python3 yolo_pi_deploy.py --source 0 --no-display

# Custom confidence threshold
python3 yolo_pi_deploy.py --source 0 --conf 0.6
```

## Key Changes from Original Code

### 1. Lower Input Resolution
- Original: Uses full image resolution
- Pi Version: Default 320x240 for faster processing

### 2. Reduced Maximum Detections
- Original: 50 objects
- Pi Version: 20 objects (faster NMS)

### 3. Higher Confidence Threshold
- Original: 0.3-0.4
- Pi Version: 0.4-0.5 (fewer false positives)

### 4. Command Line Interface
- Easy to test different settings
- Headless mode for SSH operation
- Support for camera and video files

### 5. Real-time FPS Display
- Shows current FPS on screen
- Performance statistics after session

## Troubleshooting

### Cannot connect to Pi
```bash
# Check if SSH is enabled
ssh pi@raspberrypi.local

# If using USB, enable USB gadget mode:
# Add to /boot/config.txt on Pi:
dtoverlay=dwc2
```

### Camera not working
```bash
# Enable camera
sudo raspi-config
# Interface Options -> Legacy Camera -> Enable

# Check camera
vcgencmd get_camera

# Try different camera indices
python3 yolo_pi_deploy.py --source 0  # Try 0, 1, 2
```

### Low FPS
```bash
# Use lowest resolution
python3 yolo_pi_deploy.py --source 0 --img-size 320,240

# Increase confidence threshold
python3 yolo_pi_deploy.py --source 0 --conf 0.6

# Disable display (if using SSH)
python3 yolo_pi_deploy.py --source 0 --no-display
```

### Out of memory
```bash
# Increase swap space on Pi
sudo dphys-swapfile swapoff
sudo nano /etc/dphys-swapfile
# Change: CONF_SWAPSIZE=2048
sudo dphys-swapfile setup
sudo dphys-swapfile swapon
```

## USB Connection Setup

If connecting Pi via USB-C cable for Ethernet:

1. Edit `/boot/config.txt` on Pi SD card:
```
dtoverlay=dwc2
```

2. Edit `/boot/cmdline.txt`, add after `rootwait`:
```
modules-load=dwc2,g_ether
```

3. Connect and find IP:
```bash
ssh pi@raspberrypi.local
```

## Performance Expectations

On Raspberry Pi 4 Model B (4GB RAM):
- **320x240**: 8-12 FPS
- **416x320**: 5-8 FPS
- **640x480**: 3-5 FPS

Tips for better performance:
- Use YOLOv8n (nano) model
- Lower resolution
- Higher confidence threshold
- Disable display when running headless
- Overclock Pi (at your own risk)

## Auto-start on Boot (Optional)

Create systemd service:
```bash
sudo nano /etc/systemd/system/yolo-detection.service
```

Add:
```
[Unit]
Description=YOLO Detection Service
After=network.target

[Service]
ExecStart=/usr/bin/python3 /home/pi/yolo_project/yolo_pi_deploy.py --source 0 --no-display
WorkingDirectory=/home/pi/yolo_project
StandardOutput=inherit
StandardError=inherit
Restart=always
User=pi

[Install]
WantedBy=multi-user.target
```

Enable:
```bash
sudo systemctl enable yolo-detection.service
sudo systemctl start yolo-detection.service
```

## Manual File Transfer (Alternative)

If deployment script doesn't work:
```bash
# Copy files manually
scp yolo_pi_deploy.py pi@raspberrypi.local:~/yolo_project/
scp yolov8n.pt pi@raspberrypi.local:~/yolo_project/
scp requirements_pi.txt pi@raspberrypi.local:~/yolo_project/
scp bus.jpg pi@raspberrypi.local:~/yolo_project/
```
