#!/bin/bash

# Deployment script for Raspberry Pi 4 Model B
# This script copies project files to Raspberry Pi via USB/SSH

echo "======================================================"
echo "YOLO Project Deployment to Raspberry Pi 4"
echo "======================================================"

# Configuration - EDIT THESE VALUES
PI_USER="mudassar"              # Pi username
PI_HOST="192.168.100.137"       # Pi IP address
PI_DEST="~/yolo_project"        # Destination directory on Pi

# Files to transfer
FILES_TO_COPY=(
    "yolo_pi_deploy.py"
    "yolov8n.pt"
    "requirements_pi.txt"
    "bus.jpg"
)

echo ""
echo "Configuration:"
echo "  Pi User: $PI_USER"
echo "  Pi Host: $PI_HOST"
echo "  Destination: $PI_DEST"
echo ""

# Check if Pi is reachable
echo "Checking connection to Raspberry Pi..."
if ping -c 1 -W 2 "$PI_HOST" &> /dev/null; then
    echo "✓ Raspberry Pi is reachable"
else
    echo "✗ Cannot reach Raspberry Pi at $PI_HOST"
    echo ""
    echo "Troubleshooting:"
    echo "1. Make sure Pi is powered on and connected"
    echo "2. Enable SSH on Pi: sudo raspi-config -> Interface Options -> SSH"
    echo "3. Find Pi IP: hostname -I (on Pi)"
    echo "4. Update PI_HOST in this script with correct IP/hostname"
    echo ""
    echo "For USB connection (Ethernet gadget mode):"
    echo "  - Check if Pi appears as USB Ethernet device"
    echo "  - Try: ssh ${PI_USER}@raspberrypi.local"
    exit 1
fi

# Create destination directory on Pi
echo ""
echo "Creating destination directory on Pi..."
ssh "${PI_USER}@${PI_HOST}" "mkdir -p ${PI_DEST}"

if [ $? -ne 0 ]; then
    echo "✗ Failed to create directory on Pi"
    echo "Make sure SSH is enabled and you can connect to Pi"
    exit 1
fi

# Copy files
echo ""
echo "Copying files to Raspberry Pi..."
for file in "${FILES_TO_COPY[@]}"; do
    if [ -f "$file" ]; then
        echo "  Copying: $file"
        scp "$file" "${PI_USER}@${PI_HOST}:${PI_DEST}/"
        if [ $? -eq 0 ]; then
            echo "  ✓ Copied: $file"
        else
            echo "  ✗ Failed: $file"
        fi
    else
        echo "  ⚠ Not found: $file (skipping)"
    fi
done

# Setup instructions on Pi
echo ""
echo "======================================================"
echo "Files copied successfully!"
echo "======================================================"
echo ""
echo "Next steps - Run these commands ON THE RASPBERRY PI:"
echo ""
echo "1. SSH into your Pi:"
echo "   ssh ${PI_USER}@${PI_HOST}"
echo ""
echo "2. Navigate to project directory:"
echo "   cd ${PI_DEST}"
echo ""
echo "3. Install system dependencies:"
echo "   sudo apt-get update"
echo "   sudo apt-get install -y python3-opencv python3-pip"
echo "   sudo apt-get install -y libatlas-base-dev libopenblas-dev"
echo ""
echo "4. Install Python packages:"
echo "   pip3 install -r requirements_pi.txt"
echo ""
echo "5. Make script executable:"
echo "   chmod +x yolo_pi_deploy.py"
echo ""
echo "6. Test with image:"
echo "   python3 yolo_pi_deploy.py --source bus.jpg"
echo ""
echo "7. Run with camera (if connected):"
echo "   python3 yolo_pi_deploy.py --source 0"
echo ""
echo "8. For faster performance (320x240 resolution):"
echo "   python3 yolo_pi_deploy.py --source 0 --img-size 320,240"
echo ""
echo "======================================================"
