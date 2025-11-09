from ultralytics import YOLO
import cv2
import psutil
import time
import numpy as np

# Configuration for Autonomous Vehicle
OPTIMIZED_MODE = True  # Set to False for normal classification mode
CAMERA_RESOLUTION = (640, 480)  # Lower resolution = faster processing
CONFIDENCE_THRESHOLD = 0.35  # Adjust based on your needs
MAX_DETECTIONS = 30  # Limit number of objects to detect

# Get process info
process = psutil.Process()

print("=" * 70)
print("YOLOv8 FOR AUTONOMOUS VEHICLE - CAMERA MODE")
print("=" * 70)

# Load model
print("\nLoading YOLOv8n model...")
model = YOLO('yolov8n.pt')

# Open camera
print("Opening camera...")
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Could not open camera")
    exit()

# Set camera resolution for faster capture
cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_RESOLUTION[0])
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_RESOLUTION[1])

actual_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
actual_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

print(f"Camera Resolution: {actual_width}x{actual_height}")
print(f"Mode: {'OPTIMIZED (Agnostic Detection)' if OPTIMIZED_MODE else 'NORMAL (Full Classification)'}")
print(f"Confidence Threshold: {CONFIDENCE_THRESHOLD}")
print(f"Max Detections: {MAX_DETECTIONS}")
print("\nPress 'q' to quit")
print("Press 's' to toggle between Normal and Optimized mode")
print("=" * 70)

# Performance tracking
fps_list = []
inference_list = []
frame_count = 0
start_time = time.time()

while True:
    ret, frame = cap.read()

    if not ret:
        print("Error: Could not read frame")
        break

    frame_count += 1

    # Run inference
    inference_start = time.time()

    if OPTIMIZED_MODE:
        # OPTIMIZED FOR AUTONOMOUS VEHICLE
        # - agnostic_nms=True: No classification, just detection
        # - Higher confidence: Fewer false positives
        # - max_det: Limit detections for speed
        results = model(frame,
                       verbose=False,
                       conf=CONFIDENCE_THRESHOLD,
                       iou=0.5,
                       agnostic_nms=True,
                       max_det=MAX_DETECTIONS)
    else:
        # NORMAL MODE - Full classification
        results = model(frame,
                       verbose=False,
                       conf=0.25)

    inference_time = (time.time() - inference_start) * 1000
    inference_list.append(inference_time)

    # Process results
    for result in results:
        annotated_frame = result.plot()

        # Calculate FPS
        elapsed = time.time() - start_time
        fps = frame_count / elapsed
        fps_list.append(fps)

        # Get RAM usage
        ram = process.memory_info().rss / 1024 / 1024

        # Count objects
        num_objects = len(result.boxes)

        # Calculate averages
        avg_inference = np.mean(inference_list[-30:]) if len(inference_list) > 0 else 0
        avg_fps = np.mean(fps_list[-30:]) if len(fps_list) > 0 else 0

        # Create info panel
        info_panel = np.zeros((150, actual_width, 3), dtype=np.uint8)

        # Display metrics
        mode_text = "OPTIMIZED" if OPTIMIZED_MODE else "NORMAL"
        color = (0, 255, 0) if OPTIMIZED_MODE else (0, 165, 255)

        cv2.putText(info_panel, f"Mode: {mode_text}", (10, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        cv2.putText(info_panel, f"FPS: {avg_fps:.1f}", (10, 55),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(info_panel, f"Inference: {avg_inference:.1f} ms", (10, 85),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(info_panel, f"RAM: {ram:.1f} MB", (10, 115),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        cv2.putText(info_panel, f"Objects: {num_objects}", (300, 25),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(info_panel, f"Frames: {frame_count}", (300, 55),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        # Add optimization status
        if OPTIMIZED_MODE:
            cv2.putText(info_panel, "Agnostic Detection ON", (300, 85),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.putText(info_panel, "(No Classification)", (300, 110),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        else:
            cv2.putText(info_panel, "Classification ON", (300, 85),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)

        # Combine info panel with annotated frame
        combined = np.vstack([info_panel, annotated_frame])

        # Display
        cv2.imshow('YOLOv8 Autonomous Vehicle Mode', combined)

    # Handle key presses
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break
    elif key == ord('s'):
        OPTIMIZED_MODE = not OPTIMIZED_MODE
        print(f"\nSwitched to {'OPTIMIZED' if OPTIMIZED_MODE else 'NORMAL'} mode")

# Cleanup
cap.release()
cv2.destroyAllWindows()

# Final statistics
total_time = time.time() - start_time
avg_fps = np.mean(fps_list)
avg_inference = np.mean(inference_list)

print("\n" + "=" * 70)
print("SESSION STATISTICS")
print("=" * 70)
print(f"Total Frames: {frame_count}")
print(f"Total Time: {total_time:.2f} seconds")
print(f"Average FPS: {avg_fps:.2f}")
print(f"Average Inference: {avg_inference:.2f} ms")
print(f"Final Mode: {'OPTIMIZED (Agnostic)' if OPTIMIZED_MODE else 'NORMAL (Classification)'}")
print("=" * 70)
