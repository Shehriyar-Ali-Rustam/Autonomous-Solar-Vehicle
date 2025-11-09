#!/usr/bin/env python3
"""
Ultra-optimized YOLO for Raspberry Pi 4
Skips frames and uses minimal processing for real-time performance
"""

from ultralytics import YOLO
import cv2
import time
import numpy as np
import sys

# Settings for maximum speed on Pi
INPUT_SIZE = (256, 192)  # Very small
CONF_THRESHOLD = 0.6
SKIP_FRAMES = 3  # Process every 3rd frame
MAX_DET = 10

print("Loading YOLOv8n model...")
model = YOLO('yolov8n.pt')

# Get camera index from command line or default to 0
camera_index = int(sys.argv[1]) if len(sys.argv) > 1 else 0
print(f"Using camera: /dev/video{camera_index}")

cap = cv2.VideoCapture(camera_index)
if not cap.isOpened():
    print("Error: Cannot open camera")
    exit()

# Set camera to low resolution for speed
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
cap.set(cv2.CAP_PROP_FPS, 30)

print(f"\nUltra-Fast Mode:")
print(f"- Processing Resolution: {INPUT_SIZE}")
print(f"- Skipping {SKIP_FRAMES-1} frames between detections")
print(f"- Confidence: {CONF_THRESHOLD}")
print("\nPress 'q' to quit\n")

frame_count = 0
last_result = None
fps_list = []

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        frame_count += 1

        # Only process every Nth frame
        if frame_count % SKIP_FRAMES == 0:
            # Resize to very small
            frame_small = cv2.resize(frame, INPUT_SIZE)

            # Run detection
            start_time = time.time()
            results = model(
                frame_small,
                verbose=False,
                conf=CONF_THRESHOLD,
                iou=0.6,
                agnostic_nms=True,
                max_det=MAX_DET,
                half=False  # No half precision on CPU
            )
            inference_time = (time.time() - start_time) * 1000
            fps = 1000 / inference_time
            fps_list.append(fps)

            last_result = results[0]

            # Print stats
            if frame_count % 30 == 0:
                avg_fps = np.mean(fps_list[-10:]) if fps_list else 0
                print(f"Frame {frame_count} | Inference FPS: {avg_fps:.1f} | Objects: {len(last_result.boxes)}")

        # Always display (even if not processing)
        display_frame = frame.copy()

        # Show last detection result
        if last_result is not None:
            # Draw bounding boxes from last detection
            for box in last_result.boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                # Scale coordinates back to display size
                scale_x = frame.shape[1] / INPUT_SIZE[0]
                scale_y = frame.shape[0] / INPUT_SIZE[1]
                x1, x2 = int(x1 * scale_x), int(x2 * scale_x)
                y1, y2 = int(y1 * scale_y), int(y2 * scale_y)

                cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

            # Show info
            avg_fps = np.mean(fps_list[-10:]) if fps_list else 0
            cv2.putText(display_frame, f'FPS: {avg_fps:.1f}', (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(display_frame, f'Objects: {len(last_result.boxes)}', (10, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.imshow('YOLO Pi Ultra-Fast', display_frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("\nStopped by user")

finally:
    cap.release()
    cv2.destroyAllWindows()

    if fps_list:
        print(f"\n=== Performance Summary ===")
        print(f"Average Inference FPS: {np.mean(fps_list):.1f}")
        print(f"Total Frames: {frame_count}")
        print(f"Frames Processed: {len(fps_list)}")
