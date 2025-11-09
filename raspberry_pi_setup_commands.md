# Raspberry Pi 4 Setup Commands - Complete Guide

This document contains all commands used during the Raspberry Pi 4 setup process, organized by task.

## Table of Contents
1. [Initial System Setup](#initial-system-setup)
2. [Network Configuration](#network-configuration)
3. [Storage and Partition Management](#storage-and-partition-management)
4. [File System Operations](#file-system-operations)
5. [SSH Configuration](#ssh-configuration)
6. [System Information and Diagnostics](#system-information-and-diagnostics)
7. [WiFi Configuration](#wifi-configuration)
8. [Camera Testing and Configuration](#camera-testing-and-configuration)

---

## Initial System Setup

### Check System Information
```bash
# Display kernel and system information
uname -a

# Check OS version
cat /etc/os-release

# Display current date and time
date
```

### Check Connected Devices
```bash
# List USB devices
lsusb

# List block devices (storage devices)
lsblk

# Display detailed block device information
lsblk -f
```

---

## Network Configuration

### Check Network Interfaces
```bash
# List all network interfaces
ip addr

# Show network interface details
ip link show

# Check specific interface status
ip addr show eth0
ip addr show wlan0
```

### Check Network Neighbors (ARP table)
```bash
# Display neighbor cache
ip neigh

# Show ARP entries
ip neigh show
```

### Network Diagnostics
```bash
# Ping test (basic connectivity)
ping -c 4 8.8.8.8
ping -c 4 google.com

# Test DNS resolution
dig google.com
dig raspberrypi.local

# Check DNS configuration
cat /etc/resolv.conf
```

### NetworkManager Commands
```bash
# List available WiFi networks
nmcli device wifi list

# Show device status
nmcli device status

# Connect to WiFi
nmcli device wifi connect "SSID_NAME" password "YOUR_PASSWORD"

# Show connection details
nmcli connection show

# Check NetworkManager service status
systemctl status NetworkManager
```

### DHCP Lease Information
```bash
# Check DHCP leases
cat /var/lib/misc/dnsmasq.leases

# View dhcpcd configuration
cat /etc/dhcpcd.conf
```

---

## Storage and Partition Management

### View Block Devices and Partitions
```bash
# List all block devices
lsblk

# Show block devices with filesystem info
lsblk -f

# Display partition details
sudo fdisk -l

# Check specific device
sudo fdisk -l /dev/sda
```

### Mount Operations
```bash
# Create mount points
sudo mkdir -p /media/shehriyar-ali-rustam/bootfs
sudo mkdir -p /media/shehriyar-ali-rustam/rootfs

# Mount partitions
sudo mount /dev/sda1 /media/shehriyar-ali-rustam/bootfs
sudo mount /dev/sda2 /media/shehriyar-ali-rustam/rootfs

# Check mounted filesystems
mount | grep sda
df -h

# Unmount partitions
sudo umount /media/shehriyar-ali-rustam/bootfs
sudo umount /media/shehriyar-ali-rustam/rootfs

# Sync filesystem buffers
sync
```

---

## File System Operations

### Navigate and Explore Files
```bash
# List files in boot partition
ls -la /media/shehriyar-ali-rustam/bootfs/

# List files in root partition
ls -la /media/shehriyar-ali-rustam/rootfs/

# View specific directories
ls -la /media/shehriyar-ali-rustam/rootfs/etc/
ls -la /media/shehriyar-ali-rustam/rootfs/usr/lib/

# Check network configuration files
cat /media/shehriyar-ali-rustam/rootfs/etc/network/interfaces
cat /media/shehriyar-ali-rustam/rootfs/etc/dhcpcd.conf
```

### Read Configuration Files
```bash
# View wpa_supplicant configuration
cat /media/shehriyar-ali-rustam/rootfs/etc/wpa_supplicant/wpa_supplicant.conf

# View hostname
cat /media/shehriyar-ali-rustam/rootfs/etc/hostname

# View hosts file
cat /media/shehriyar-ali-rustam/rootfs/etc/hosts
```

### Create and Edit Files
```bash
# Create wpa_supplicant.conf in boot partition
sudo tee /media/shehriyar-ali-rustam/bootfs/wpa_supplicant.conf

# Edit files using nano
sudo nano /media/shehriyar-ali-rustam/bootfs/wpa_supplicant.conf
```

---

## SSH Configuration

### Enable SSH
```bash
# Create empty ssh file in boot partition to enable SSH
sudo touch /media/shehriyar-ali-rustam/bootfs/ssh

# Verify ssh file exists
ls -la /media/shehriyar-ali-rustam/bootfs/ssh
```

### Connect via SSH
```bash
# Basic SSH connection (default password: raspberry)
ssh pi@raspberrypi.local

# SSH with specific IP address
ssh pi@192.168.1.100

# SSH connection attempts with retry logic
for i in {1..5}; do
  echo "Attempt $i:"
  ssh -o ConnectTimeout=10 pi@raspberrypi.local && break
  sleep 5
done
```

### Check SSH Service Status
```bash
# Check if SSH service is running
systemctl status ssh
systemctl status sshd
```

---

## System Information and Diagnostics

### Kernel and System Messages
```bash
# View kernel ring buffer
dmesg

# View recent kernel messages
dmesg | tail -50

# Search for specific hardware
dmesg | grep -i usb
dmesg | grep -i network
```

### Check Running Services
```bash
# Check dhcpcd service
systemctl status dhcpcd

# Check NetworkManager service
systemctl status NetworkManager

# List all running services
systemctl list-units --type=service --state=running
```

### Network Interface Testing
```bash
# Loop through network interfaces to check connectivity
for i in eth0 wlan0; do
  echo "Check $i:"
  ip addr show $i
done
```

---

## WiFi Configuration

### Method 1: Using NetworkManager (nmcli)
```bash
# List available WiFi networks
nmcli device wifi list

# Connect to WiFi network
nmcli device wifi connect "SSID_NAME" password "YOUR_PASSWORD"

# Check WiFi status
nmcli device status

# Show WiFi connection details
nmcli connection show
```

### Method 2: Using wpa_supplicant.conf
```bash
# Edit wpa_supplicant configuration
sudo nano /etc/wpa_supplicant/wpa_supplicant.conf

# Restart networking service
sudo systemctl restart dhcpcd
sudo systemctl restart networking
```

### Method 3: Pre-configure WiFi (Before First Boot)

Create file: `/media/shehriyar-ali-rustam/bootfs/wpa_supplicant.conf`

```bash
country=US
ctrl_interface=DIR=/var/run/wpa_supplicant GROUP=netdev
update_config=1

network={
    ssid="Your_WiFi_SSID"
    psk="Your_WiFi_Password"
    key_mgmt=WPA-PSK
}
```

### Create wpa_supplicant.conf via command line
```bash
sudo tee /media/shehriyar-ali-rustam/bootfs/wpa_supplicant.conf << 'EOF'
country=US
ctrl_interface=DIR=/var/run/wpa_supplicant GROUP=netdev
update_config=1

network={
    ssid="Your_WiFi_SSID"
    psk="Your_WiFi_Password"
    key_mgmt=WPA-PSK
}
EOF
```

---

## Camera Testing and Configuration

### Step 1: Enable Camera Interface

#### Using raspi-config (Recommended)
```bash
# Open Raspberry Pi configuration tool
sudo raspi-config

# Navigate to: Interface Options > Camera > Enable
# Select "Yes" to enable the camera
# Reboot when prompted
```

#### Using Command Line
```bash
# Enable camera using raspi-config non-interactively
sudo raspi-config nonint do_camera 0

# Reboot to apply changes
sudo reboot
```

#### Manual Configuration (editing config.txt)
```bash
# Edit boot configuration file
sudo nano /boot/config.txt

# Add or ensure these lines are present:
# start_x=1
# gpu_mem=128

# Save and reboot
sudo reboot
```

### Step 2: Check Camera Detection

#### Detect Camera Hardware
```bash
# Check if camera is detected (for legacy camera stack)
vcgencmd get_camera

# Expected output: supported=1 detected=1

# List video devices
ls -l /dev/video*

# Check camera device details
v4l2-ctl --list-devices

# View camera information
v4l2-ctl --all
```

#### Check Camera Module in Boot Configuration
```bash
# View boot configuration
cat /boot/config.txt | grep camera

# Check if camera is enabled
cat /boot/config.txt | grep start_x
```

### Step 3: Install Camera Software

#### Install libcamera (Modern - Recommended for Bullseye and later)
```bash
# Update package list
sudo apt update

# Install libcamera tools
sudo apt install -y libcamera-apps

# Verify installation
libcamera-hello --version
```

#### Install Legacy Camera Tools (Older Raspberry Pi OS)
```bash
# Install raspistill and raspivid (legacy tools)
sudo apt install -y libraspberrypi-bin

# These tools are usually pre-installed on Raspberry Pi OS
```

### Step 4: Test Camera

#### Method 1: Using libcamera (Modern - Bullseye/Bookworm)

**Display Camera Preview**
```bash
# Show 5-second preview window
libcamera-hello

# Show preview for 10 seconds
libcamera-hello -t 10000

# Show preview with specific resolution
libcamera-hello --width 1920 --height 1080
```

**Capture Still Images**
```bash
# Capture a single image
libcamera-still -o test_image.jpg

# Capture with preview
libcamera-still -t 2000 -o test_image.jpg

# Capture high-resolution image
libcamera-still -o test_image.jpg --width 4056 --height 3040

# Capture without preview (faster)
libcamera-still -n -o test_image.jpg

# Capture with timestamp
libcamera-still -o ~/Pictures/image_$(date +%Y%m%d_%H%M%S).jpg
```

**Record Video**
```bash
# Record 10-second video
libcamera-vid -t 10000 -o test_video.h264

# Record 30-second video at 1080p
libcamera-vid -t 30000 --width 1920 --height 1080 -o test_video.h264

# Record with no preview (headless)
libcamera-vid -n -t 10000 -o test_video.h264

# Convert h264 to mp4 (requires ffmpeg)
ffmpeg -i test_video.h264 -c:v copy test_video.mp4
```

#### Method 2: Using Legacy Tools (Buster and earlier)

**Capture Still Images**
```bash
# Capture a single image
raspistill -o test_image.jpg

# Capture with 2-second delay
raspistill -t 2000 -o test_image.jpg

# Capture high-resolution image
raspistill -o test_image.jpg -w 3280 -h 2464

# Capture with effects
raspistill -o test_image.jpg -ex night
raspistill -o test_image.jpg -ifx sketch

# Capture time-lapse (1 image every 5 seconds for 1 minute)
raspistill -o image_%04d.jpg -tl 5000 -t 60000
```

**Record Video**
```bash
# Record 10-second video
raspivid -o test_video.h264 -t 10000

# Record 30-second 1080p video
raspivid -o test_video.h264 -t 30000 -w 1920 -h 1080 -fps 30

# Record 720p video
raspivid -o test_video.h264 -t 10000 -w 1280 -h 720
```

### Step 5: Test Camera with Python

#### Install Python Libraries
```bash
# For modern libcamera (Bullseye/Bookworm)
sudo apt install -y python3-picamera2

# For legacy camera stack (Buster and earlier)
sudo apt install -y python3-picamera
```

#### Test with Python (libcamera - picamera2)
```bash
# Create test script
cat > test_camera.py << 'EOF'
from picamera2 import Picamera2
import time

# Initialize camera
picam2 = Picamera2()

# Configure camera
camera_config = picam2.create_still_configuration()
picam2.configure(camera_config)

# Start camera
picam2.start()
print("Camera started successfully!")

# Wait for camera to warm up
time.sleep(2)

# Capture image
picam2.capture_file("test_picamera2.jpg")
print("Image captured: test_picamera2.jpg")

# Stop camera
picam2.stop()
EOF

# Run the test script
python3 test_camera.py
```

#### Test with Python (Legacy - picamera)
```bash
# Create legacy test script
cat > test_camera_legacy.py << 'EOF'
from picamera import PiCamera
from time import sleep

# Initialize camera
camera = PiCamera()
print("Camera initialized successfully!")

# Start preview (only works with display connected)
# camera.start_preview()

# Wait for camera to warm up
sleep(2)

# Capture image
camera.capture('test_picamera.jpg')
print("Image captured: test_picamera.jpg")

# Stop preview
# camera.stop_preview()

# Close camera
camera.close()
EOF

# Run the test script
python3 test_camera_legacy.py
```

### Step 6: Camera Diagnostics and Troubleshooting

#### Check Camera Status
```bash
# Check camera detection
vcgencmd get_camera

# Check GPU memory allocation
vcgencmd get_mem gpu

# View camera-related kernel messages
dmesg | grep -i camera

# Check for video devices
ls -l /dev/video*

# Detailed video device information
v4l2-ctl --list-formats-ext
```

#### Check Camera Connection
```bash
# For Camera Module v1/v2 (CSI connection)
vcgencmd get_camera

# Check I2C detection (camera uses I2C)
sudo i2cdetect -y 0  # For compute module
sudo i2cdetect -y 1  # For standard Pi
```

#### View Camera Configuration
```bash
# Check boot config
cat /boot/config.txt | grep -E "camera|start_x|gpu_mem"

# Check which camera stack is being used
cat /boot/config.txt | grep camera_auto_detect
```

### Common Camera Commands Summary

#### Quick Camera Test Commands
```bash
# Quick preview test (libcamera)
libcamera-hello -t 5000

# Quick image capture (libcamera)
libcamera-still -o test.jpg

# Quick video recording (libcamera)
libcamera-vid -t 10000 -o test.h264

# Quick image capture (legacy)
raspistill -o test.jpg -t 2000

# Quick video recording (legacy)
raspivid -o test.h264 -t 10000
```

### Camera Types and Compatibility

#### Raspberry Pi Camera Modules
- **Camera Module v1**: 5MP, OV5647 sensor
- **Camera Module v2**: 8MP, IMX219 sensor
- **Camera Module v3**: 12MP, IMX708 sensor (requires Bullseye or later)
- **HQ Camera**: 12MP, IMX477 sensor
- **Camera Module 3 Wide**: 12MP with wide-angle lens

#### USB Webcams
```bash
# List USB cameras
lsusb

# Check video devices
ls -l /dev/video*

# Test USB webcam with fswebcam
sudo apt install fswebcam
fswebcam -r 1280x720 --no-banner test_usb.jpg

# Test USB webcam with ffmpeg
ffmpeg -f v4l2 -i /dev/video0 -frames 1 test_usb.jpg
```

### Advanced Camera Operations

#### Adjust Camera Settings
```bash
# Adjust brightness, contrast, saturation (libcamera)
libcamera-still -o test.jpg --brightness 0.2 --contrast 1.2 --saturation 1.5

# Adjust exposure
libcamera-still -o test.jpg --shutter 50000 --gain 2

# Adjust white balance
libcamera-still -o test.jpg --awb auto
libcamera-still -o test.jpg --awb tungsten
```

#### Create Time-Lapse
```bash
# Capture image every 10 seconds for 1 hour
libcamera-still -t 3600000 --timelapse 10000 -o image_%04d.jpg

# Create video from time-lapse images (requires ffmpeg)
ffmpeg -r 24 -i image_%04d.jpg -c:v libx264 timelapse.mp4
```

#### Stream Camera Over Network
```bash
# Stream using VLC (install first: sudo apt install vlc)
libcamera-vid -t 0 --inline --listen -o tcp://0.0.0.0:8888

# View stream from another computer:
# vlc tcp/h264://RASPBERRY_PI_IP:8888
```

---

## Useful Command Combinations

### Complete Setup Check
```bash
# Check everything in one go
lsblk && echo "---" && ip addr && echo "---" && ip neigh
```

### Safe Unmount Procedure
```bash
# Safely unmount and sync
sync && sudo umount /media/shehriyar-ali-rustam/bootfs && sudo umount /media/shehriyar-ali-rustam/rootfs
```

### Network Troubleshooting Chain
```bash
# Check interface -> DNS -> Connectivity
ip addr show wlan0
cat /etc/resolv.conf
ping -c 4 8.8.8.8
dig google.com
```

---

## Notes and Best Practices

1. Always run `sync` before unmounting SD cards to ensure all data is written
2. Default Raspberry Pi credentials:
   - Username: `pi`
   - Password: `raspberry`
3. Change default password immediately after first login using `passwd`
4. Use `sudo` for commands that require root privileges
5. Replace country code in wpa_supplicant.conf with your actual country code
6. Keep your Raspberry Pi OS updated: `sudo apt update && sudo apt upgrade`

---

## Common Issues and Solutions

### SSH Connection Refused
```bash
# Check if SSH is enabled
ls /media/shehriyar-ali-rustam/bootfs/ssh

# If not present, create it
sudo touch /media/shehriyar-ali-rustam/bootfs/ssh
```

### WiFi Not Connecting
```bash
# Verify wpa_supplicant.conf syntax
cat /media/shehriyar-ali-rustam/bootfs/wpa_supplicant.conf

# Check for correct SSID and password
# Ensure country code is set correctly
```

### Cannot Find Raspberry Pi on Network
```bash
# Use IP scanner or check router's DHCP lease table
ip neigh
nmap -sn 192.168.1.0/24  # Scan local network
```

---

**Document Created:** 2025-11-06
**Raspberry Pi Model:** Raspberry Pi 4
**OS:** Raspberry Pi OS (Linux-based)
