#!/usr/bin/env python3
"""
YOLO Object Detection Only (No Classification)
Shows FPS, CPU Usage, and Processing Speed
Optimized for Autonomous Vehicle - detects objects without identifying them
"""

from ultralytics import YOLO
import cv2
import time
import numpy as np
import psutil
import sys

# Configuration
INPUT_SIZE = (320, 240)  # Processing resolution
CONF_THRESHOLD = 0.4
IOU_THRESHOLD = 0.6
MAX_DETECTIONS = 20
SKIP_FRAMES = 1  # Process every frame (set to 2 or 3 to skip frames)

class DetectionMonitor:
    def __init__(self, camera_index=0):
        self.camera_index = camera_index

        # Performance tracking
        self.fps_list = []
        self.cpu_list = []
        self.inference_times = []
        self.process = psutil.Process()

        # Load model
        print("=" * 60)
        print("YOLO DETECTION-ONLY MODE")
        print("For Autonomous Vehicle - Object Detection Without Classification")
        print("=" * 60)
        print("\nLoading YOLOv8n model...")
        self.model = YOLO('yolov8n.pt')
        print("✓ Model loaded")

        # Setup camera
        print(f"\nOpening camera {camera_index}...")
        self.cap = cv2.VideoCapture(camera_index)

        if not self.cap.isOpened():
            print(f"✗ Error: Cannot open camera {camera_index}")
            sys.exit(1)

        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)

        actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        print(f"✓ Camera opened")
        print(f"  Camera Resolution: {actual_width}x{actual_height}")
        print(f"  Processing Resolution: {INPUT_SIZE[0]}x{INPUT_SIZE[1]}")
        print(f"  Confidence Threshold: {CONF_THRESHOLD}")
        print(f"  Max Detections: {MAX_DETECTIONS}")
        print("\n" + "=" * 60)
        print("Press 'q' to quit")
        print("=" * 60 + "\n")

    def run(self):
        frame_count = 0
        start_time = time.time()

        try:
            while True:
                ret, frame = self.cap.read()
                if not ret:
                    print("End of video stream")
                    break

                frame_count += 1

                # Process every Nth frame
                if frame_count % SKIP_FRAMES == 0:
                    # Get CPU usage before inference
                    cpu_before = self.process.cpu_percent(interval=None)

                    # Resize frame
                    frame_resized = cv2.resize(frame, INPUT_SIZE)

                    # Run detection (agnostic_nms=True means no classification)
                    inference_start = time.time()
                    results = self.model(
                        frame_resized,
                        verbose=False,
                        conf=CONF_THRESHOLD,
                        iou=IOU_THRESHOLD,
                        agnostic_nms=True,  # No classification, just detection
                        max_det=MAX_DETECTIONS
                    )
                    inference_time = (time.time() - inference_start) * 1000

                    # Get CPU usage after inference
                    cpu_after = self.process.cpu_percent(interval=None)
                    cpu_usage = (cpu_before + cpu_after) / 2

                    # Calculate FPS
                    fps = 1000 / inference_time if inference_time > 0 else 0

                    # Store metrics
                    self.inference_times.append(inference_time)
                    self.fps_list.append(fps)
                    self.cpu_list.append(cpu_usage)

                    # Get detection results
                    result = results[0]
                    num_objects = len(result.boxes)

                    # Draw bounding boxes (without labels)
                    display_frame = frame.copy()
                    for box in result.boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()

                        # Scale coordinates back to display size
                        scale_x = frame.shape[1] / INPUT_SIZE[0]
                        scale_y = frame.shape[0] / INPUT_SIZE[1]
                        x1 = int(x1 * scale_x)
                        y1 = int(y1 * scale_y)
                        x2 = int(x2 * scale_x)
                        y2 = int(y2 * scale_y)

                        # Draw rectangle (green for detected object)
                        cv2.rectangle(display_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

                        # Draw center point
                        center_x = (x1 + x2) // 2
                        center_y = (y1 + y2) // 2
                        cv2.circle(display_frame, (center_x, center_y), 4, (0, 0, 255), -1)

                    # Calculate average metrics
                    avg_fps = np.mean(self.fps_list[-30:]) if self.fps_list else 0
                    avg_cpu = np.mean(self.cpu_list[-30:]) if self.cpu_list else 0
                    avg_inference = np.mean(self.inference_times[-30:]) if self.inference_times else 0

                    # Display performance metrics
                    y_offset = 30
                    line_height = 35

                    # Background for text
                    overlay = display_frame.copy()
                    cv2.rectangle(overlay, (5, 5), (400, 180), (0, 0, 0), -1)
                    cv2.addWeighted(overlay, 0.6, display_frame, 0.4, 0, display_frame)

                    # Performance text
                    cv2.putText(display_frame, f'FPS: {avg_fps:.1f}',
                               (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

                    cv2.putText(display_frame, f'CPU: {avg_cpu:.1f}%',
                               (10, y_offset + line_height), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)

                    cv2.putText(display_frame, f'Inference: {avg_inference:.1f}ms',
                               (10, y_offset + line_height*2), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)

                    cv2.putText(display_frame, f'Objects: {num_objects}',
                               (10, y_offset + line_height*3), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 0, 255), 2)

                    cv2.putText(display_frame, f'Frame: {frame_count}',
                               (10, y_offset + line_height*4), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

                    # Print to terminal every 30 frames
                    if frame_count % 30 == 0:
                        elapsed = time.time() - start_time
                        print(f"Frame: {frame_count:4d} | "
                              f"FPS: {avg_fps:5.1f} | "
                              f"CPU: {avg_cpu:5.1f}% | "
                              f"Inference: {avg_inference:6.1f}ms | "
                              f"Objects: {num_objects:2d} | "
                              f"Time: {elapsed:.1f}s")

                    # Show frame
                    cv2.imshow('YOLO Detection Only', display_frame)

                # Check for quit
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        except KeyboardInterrupt:
            print("\n\nStopped by user")

        finally:
            self.cleanup()

    def cleanup(self):
        """Release resources and print summary"""
        self.cap.release()
        cv2.destroyAllWindows()

        if self.fps_list:
            print("\n" + "=" * 60)
            print("PERFORMANCE SUMMARY")
            print("=" * 60)
            print(f"Total Frames Processed: {len(self.fps_list)}")
            print(f"Average FPS: {np.mean(self.fps_list):.2f}")
            print(f"Min FPS: {np.min(self.fps_list):.2f}")
            print(f"Max FPS: {np.max(self.fps_list):.2f}")
            print(f"Average CPU Usage: {np.mean(self.cpu_list):.2f}%")
            print(f"Average Inference Time: {np.mean(self.inference_times):.2f} ms")
            print(f"Min Inference Time: {np.min(self.inference_times):.2f} ms")
            print(f"Max Inference Time: {np.max(self.inference_times):.2f} ms")
            print("=" * 60)

def main():
    # Get camera index from command line (default to 2 for external webcam)
    camera_index = int(sys.argv[1]) if len(sys.argv) > 1 else 2

    # Create and run monitor
    monitor = DetectionMonitor(camera_index)
    monitor.run()

if __name__ == '__main__':
    main()
