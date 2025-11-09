# Quick Raspberry Pi Connection Setup

## Problem: Cannot ping raspberrypi.local

This means either:
1. Pi is not connected properly
2. SSH/networking not enabled on Pi
3. Need to find Pi's IP address manually

## Solution Options

### Option 1: Enable USB Ethernet (Recommended for USB-C connection)

If connecting Pi 4 via USB-C cable, you need to enable USB gadget mode:

**Do this on the Pi SD card (before first boot or using card reader):**

1. Mount the Pi SD card on your laptop
2. Edit the boot partition files:

```bash
# Mount SD card and find boot partition
lsblk  # Find your SD card (usually /dev/sdb1 or similar)

# Example if boot partition is at /media/shehriyar-ali-rustam/boot
cd /media/shehriyar-ali-rustam/boot  # Or wherever it's mounted

# Enable USB Ethernet
echo "dtoverlay=dwc2" >> config.txt

# Enable SSH (create empty ssh file)
touch ssh

# Edit cmdline.txt - add after 'rootwait' (on same line)
# Open in editor and add: modules-load=dwc2,g_ether
nano cmdline.txt
```

After editing `cmdline.txt`, it should look like:
```
console=serial0,115200 console=tty1 root=PARTUUID=xxxxxxxx-02 rootfstype=ext4 elevator=deadline fsck.repair=yes rootwait modules-load=dwc2,g_ether
```

3. Safely eject SD card, put it back in Pi, boot Pi

4. Wait 2-3 minutes, then try:
```bash
ping raspberrypi.local
# or
ssh pi@raspberrypi.local
```

### Option 2: Connect Pi to Same WiFi Network

1. **If Pi has keyboard/monitor connected:**
```bash
# On Pi, connect to WiFi
sudo raspi-config
# System Options -> Wireless LAN -> Enter SSID and password
```

2. **Without monitor (headless WiFi setup):**
Edit SD card boot partition, create `wpa_supplicant.conf`:
```bash
# On SD card boot partition
nano wpa_supplicant.conf
```

Add:
```
country=US  # Change to your country code
ctrl_interface=DIR=/var/run/wpa_supplicant GROUP=netdev
update_config=1

network={
    ssid="YourWiFiName"
    psk="YourWiFiPassword"
    key_mgmt=WPA-PSK
}
```

### Option 3: Find Pi's IP Address

**Method A: Check your router's connected devices**
- Login to your router admin panel
- Look for "raspberrypi" or "Raspberry Pi" in connected devices
- Note the IP address

**Method B: Scan network**
```bash
# Install nmap if not installed
sudo apt-get install nmap

# Scan your local network (replace 192.168.1.0 with your network)
sudo nmap -sn 192.168.1.0/24

# Look for Raspberry Pi Foundation in the output
# Example output:
# Nmap scan report for 192.168.1.150
# Host is up (0.0012s latency).
# MAC Address: XX:XX:XX:XX:XX:XX (Raspberry Pi Foundation)
```

**Method C: Use arp-scan**
```bash
sudo apt-get install arp-scan
sudo arp-scan --localnet | grep -i raspberry
```

### Option 4: Direct Ethernet Connection

1. Connect Pi to laptop using Ethernet cable (via USB-Ethernet adapter if needed)
2. Enable connection sharing on laptop
3. Find Pi's IP:
```bash
# Check connected devices
ip neigh show
```

## After Finding IP Address

Once you have the IP (e.g., 192.168.1.150):

```bash
# Test connection
ping 192.168.1.150

# Connect via SSH (default password: raspberry)
ssh pi@192.168.1.150

# Update deployment script
cd /home/shehriyar-ali-rustam/AI
nano deploy_to_pi.sh
# Change: PI_HOST="192.168.1.150"

# Deploy
./deploy_to_pi.sh
```

## Verification Checklist

Before deploying, verify:
- [ ] Pi is powered on (red LED on)
- [ ] Pi is connected to network or laptop
- [ ] SSH is enabled (ssh file in boot partition)
- [ ] Can ping Pi's IP address
- [ ] Can SSH into Pi: `ssh pi@<IP_ADDRESS>`

## Default Pi Credentials
- **Username**: pi
- **Password**: raspberry (change this after first login!)

## Enable SSH (if not already enabled)

**Option A: With monitor/keyboard**
```bash
sudo raspi-config
# Interface Options -> SSH -> Enable
```

**Option B: Headless (SD card method)**
```bash
# Mount SD card boot partition
# Create empty file named 'ssh'
touch /media/shehriyar-ali-rustam/boot/ssh
```

## Next Steps After Connection Works

```bash
# SSH into Pi
ssh pi@<PI_IP_ADDRESS>

# Update system
sudo apt-get update
sudo apt-get upgrade -y

# Install prerequisites
sudo apt-get install -y python3-opencv python3-pip libatlas-base-dev libopenblas-dev

# Then run deployment script from your laptop
cd /home/shehriyar-ali-rustam/AI
./deploy_to_pi.sh
```
