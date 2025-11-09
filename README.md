# Autonomous Solar Car - YOLO Object Detection

Real-time object detection system for autonomous solar-powered vehicles using YOLOv8. This project provides optimized computer vision capabilities for detecting obstacles, vehicles, pedestrians, and other objects on the road.

## Features

- **Real-time Object Detection**: Uses YOLOv8n (nano) model for fast, efficient detection
- **Detection-Only Mode**: Optimized mode that detects objects without classification for faster processing
- **Performance Monitoring**: Live FPS, CPU usage, and inference time metrics
- **Multiple Implementations**:
  - `yolo_detection_only.py` - Detection without classification (fastest)
  - `yolo_autonomous_camera.py` - Full autonomous camera system
  - `yolo_autonomous_optimized.py` - Optimized version for embedded systems
  - `yolo_pi_deploy.py` - Raspberry Pi deployment version
  - `yolo_pi_ultra_fast.py` - Ultra-fast version for Pi with minimal overhead

## Project Structure

```
AI/
├── yolo_detection_only.py          # Main detection-only script
├── yolo_autonomous_camera.py       # Autonomous camera implementation
├── yolo_autonomous_optimized.py    # Optimized for performance
├── yolo_benchmark.py               # Performance benchmarking
├── yolo_performance.py             # Performance testing
├── yolo_pi_deploy.py              # Raspberry Pi deployment
├── yolo_pi_ultra_fast.py          # Ultra-fast Pi version
├── run_yolo.py                    # Simple runner script
├── yolov8n.pt                     # YOLOv8 nano model weights
├── requirements_pi.txt            # Raspberry Pi dependencies
├── deploy_to_pi.sh               # Deployment script
├── PI_DEPLOYMENT_GUIDE.md        # Pi deployment guide
├── QUICK_PI_SETUP.md             # Quick setup instructions
├── raspberry_pi_setup_commands.md # Detailed Pi setup
└── README_AUTONOMOUS.md          # Autonomous system documentation
```

## Requirements

- Python 3.8+
- OpenCV (cv2)
- Ultralytics YOLO
- NumPy
- psutil

## Installation

### On Development Machine

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/autonomous-solar-car-yolo.git
cd autonomous-solar-car-yolo
```

2. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

### On Raspberry Pi

See [PI_DEPLOYMENT_GUIDE.md](PI_DEPLOYMENT_GUIDE.md) for detailed Raspberry Pi setup instructions.

Quick setup:
```bash
pip install -r requirements_pi.txt
```

## Usage

### Basic Detection

Run the detection-only mode (fastest performance):

```bash
python3 yolo_detection_only.py
```

By default, it uses camera index 2. To specify a different camera:

```bash
python3 yolo_detection_only.py 0  # Use camera 0
```

### Configuration

Edit the constants at the top of `yolo_detection_only.py`:

```python
INPUT_SIZE = (320, 240)  # Processing resolution
CONF_THRESHOLD = 0.4     # Detection confidence threshold
IOU_THRESHOLD = 0.6      # IoU threshold for NMS
MAX_DETECTIONS = 20      # Maximum number of detections
SKIP_FRAMES = 1          # Process every Nth frame
```

### Performance Tips

1. **Lower Resolution**: Reduce `INPUT_SIZE` for faster processing
2. **Skip Frames**: Increase `SKIP_FRAMES` to process fewer frames
3. **Reduce Detections**: Lower `MAX_DETECTIONS` for less computation
4. **Adjust Confidence**: Increase `CONF_THRESHOLD` to reduce false positives

## Performance Metrics

The system displays real-time metrics:
- **FPS**: Frames per second (inference speed)
- **CPU Usage**: Processor utilization percentage
- **Inference Time**: Time taken for each detection (in milliseconds)
- **Objects**: Number of detected objects
- **Frame Count**: Total frames processed

### Typical Performance

**On Laptop/Desktop (with GPU):**
- FPS: 30-60+
- Inference Time: 15-30ms
- CPU Usage: 20-40%

**On Raspberry Pi 4:**
- FPS: 5-15
- Inference Time: 60-200ms
- CPU Usage: 40-80%

## Controls

- Press `q` to quit the application
- The window shows live video feed with bounding boxes around detected objects
- Green rectangles indicate detected objects
- Red dots show object centers

## Deployment

### Raspberry Pi Deployment

Use the deployment script:

```bash
chmod +x deploy_to_pi.sh
./deploy_to_pi.sh
```

Or manually copy files to your Raspberry Pi. See [PI_DEPLOYMENT_GUIDE.md](PI_DEPLOYMENT_GUIDE.md) for complete instructions.

## Documentation

- [PI_DEPLOYMENT_GUIDE.md](PI_DEPLOYMENT_GUIDE.md) - Complete Raspberry Pi deployment guide
- [QUICK_PI_SETUP.md](QUICK_PI_SETUP.md) - Quick setup for Raspberry Pi
- [raspberry_pi_setup_commands.md](raspberry_pi_setup_commands.md) - Detailed Pi commands
- [README_AUTONOMOUS.md](README_AUTONOMOUS.md) - Autonomous system details

## Technical Details

### YOLO Model

This project uses **YOLOv8n** (nano), the smallest and fastest YOLO variant:
- Model size: ~6MB
- Parameters: 3.2M
- Optimized for edge devices and real-time applications

### Detection-Only Mode

The `agnostic_nms=True` parameter enables class-agnostic Non-Maximum Suppression, which:
- Detects objects without classifying them
- Reduces computational overhead
- Increases processing speed
- Ideal for scenarios where only object presence matters

## Future Enhancements

- [ ] Integration with motor control system
- [ ] Lane detection and tracking
- [ ] Distance estimation using depth cameras
- [ ] Multi-camera support for 360° awareness
- [ ] Object tracking across frames
- [ ] Path planning based on detected obstacles
- [ ] Integration with GPS and IMU sensors

## Hardware Compatibility

Tested on:
- Raspberry Pi 4 (4GB/8GB RAM)
- USB webcams (various models)
- Laptop built-in cameras
- External USB cameras

## Troubleshooting

### Camera Not Found

If you get "Cannot open camera" error:
```bash
# List available cameras on Linux
v4l2-ctl --list-devices

# On Raspberry Pi
vcgencmd get_camera
```

### Low FPS

- Reduce `INPUT_SIZE`
- Increase `SKIP_FRAMES`
- Close other applications
- Use lighter YOLO model (already using nano)

### High CPU Usage

- Normal for CPU-only inference
- Consider using GPU acceleration if available
- Reduce frame processing rate

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is open source and available under the MIT License.

## Acknowledgments

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics) - Object detection framework
- OpenCV - Computer vision library
- The open-source computer vision community

## Contact

For questions or support, please open an issue on GitHub.

---

**Note**: This system is designed for educational and research purposes. Always ensure proper safety measures when deploying autonomous systems.
