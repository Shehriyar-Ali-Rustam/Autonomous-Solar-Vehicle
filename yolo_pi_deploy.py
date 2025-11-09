#!/usr/bin/env python3
"""
YOLO Object Detection for Raspberry Pi 4 Model B
Optimized for real-time autonomous vehicle processing
"""

from ultralytics import YOLO
import cv2
import time
import numpy as np
import argparse

class YOLOPiDetector:
    def __init__(self, model_path='yolov8n.pt', camera_index=0, input_size=(320, 240)):
        """
        Initialize YOLO detector optimized for Raspberry Pi

        Args:
            model_path: Path to YOLO model
            camera_index: Camera device index (0 for USB camera, -1 for video file)
            input_size: Input resolution (lower = faster, recommended: 320x240 or 416x320)
        """
        print("=" * 60)
        print("YOLO Object Detection - Raspberry Pi 4 Optimized")
        print("=" * 60)

        # Load model
        print(f"\nLoading YOLO model: {model_path}")
        self.model = YOLO(model_path)

        # Settings
        self.input_size = input_size
        self.camera_index = camera_index

        # Performance settings for Pi
        self.conf_threshold = 0.4  # Higher = fewer detections, faster
        self.iou_threshold = 0.6   # Higher = less overlap
        self.max_det = 20          # Limit detections for speed

        print(f"Input Resolution: {input_size[0]}x{input_size[1]}")
        print(f"Confidence Threshold: {self.conf_threshold}")
        print(f"Max Detections: {self.max_det}")

    def process_image(self, image_path, show_result=True, save_result=False):
        """Process a single image"""
        print(f"\nProcessing image: {image_path}")

        img = cv2.imread(image_path)
        if img is None:
            print(f"Error: Could not load image {image_path}")
            return

        # Resize for faster processing
        img_resized = cv2.resize(img, self.input_size)

        # Run detection
        start_time = time.time()
        results = self.model(
            img_resized,
            verbose=False,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            agnostic_nms=True,
            max_det=self.max_det
        )
        inference_time = (time.time() - start_time) * 1000

        # Get results
        result = results[0]
        num_objects = len(result.boxes)

        print(f"Inference Time: {inference_time:.2f} ms")
        print(f"FPS: {1000/inference_time:.2f}")
        print(f"Objects Detected: {num_objects}")

        # Draw results on original image
        annotated = result.plot()

        if show_result:
            cv2.imshow('YOLO Detection', annotated)
            cv2.waitKey(0)
            cv2.destroyAllWindows()

        if save_result:
            output_path = image_path.replace('.jpg', '_detected.jpg')
            cv2.imwrite(output_path, annotated)
            print(f"Saved result to: {output_path}")

        return result

    def process_video(self, video_source=0, display=True):
        """
        Process video stream (camera or video file)

        Args:
            video_source: 0 for camera, or path to video file
            display: Show video output (set False for headless mode)
        """
        print(f"\nStarting video processing...")
        print(f"Video Source: {'Camera' if video_source == 0 else video_source}")

        cap = cv2.VideoCapture(video_source)

        if not cap.isOpened():
            print("Error: Could not open video source")
            return

        # Get camera properties
        original_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        original_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"Original Resolution: {original_width}x{original_height}")
        print(f"Processing Resolution: {self.input_size[0]}x{self.input_size[1]}")
        print("\nPress 'q' to quit")

        frame_count = 0
        fps_list = []

        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("End of video stream")
                    break

                # Resize frame
                frame_resized = cv2.resize(frame, self.input_size)

                # Run detection
                start_time = time.time()
                results = self.model(
                    frame_resized,
                    verbose=False,
                    conf=self.conf_threshold,
                    iou=self.iou_threshold,
                    agnostic_nms=True,
                    max_det=self.max_det
                )
                inference_time = (time.time() - start_time) * 1000
                fps = 1000 / inference_time
                fps_list.append(fps)

                # Get annotated frame
                result = results[0]
                annotated = result.plot()

                # Add performance info
                cv2.putText(annotated, f'FPS: {fps:.1f}', (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                cv2.putText(annotated, f'Objects: {len(result.boxes)}', (10, 70),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

                if display:
                    cv2.imshow('YOLO Pi Detection', annotated)

                frame_count += 1

                # Print stats every 30 frames
                if frame_count % 30 == 0:
                    avg_fps = np.mean(fps_list[-30:])
                    print(f"Frame {frame_count} | Avg FPS: {avg_fps:.2f} | Objects: {len(result.boxes)}")

                # Quit on 'q' key
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break

        except KeyboardInterrupt:
            print("\nInterrupted by user")

        finally:
            # Cleanup
            cap.release()
            cv2.destroyAllWindows()

            # Print summary
            if fps_list:
                print("\n" + "=" * 60)
                print("PERFORMANCE SUMMARY")
                print("=" * 60)
                print(f"Total Frames: {frame_count}")
                print(f"Average FPS: {np.mean(fps_list):.2f}")
                print(f"Min FPS: {np.min(fps_list):.2f}")
                print(f"Max FPS: {np.max(fps_list):.2f}")

def main():
    parser = argparse.ArgumentParser(description='YOLO Detection for Raspberry Pi')
    parser.add_argument('--model', type=str, default='yolov8n.pt',
                       help='Path to YOLO model (default: yolov8n.pt)')
    parser.add_argument('--source', type=str, default='0',
                       help='Video source: 0 for camera, or path to video/image file')
    parser.add_argument('--img-size', type=str, default='320,240',
                       help='Input size as width,height (default: 320,240)')
    parser.add_argument('--conf', type=float, default=0.4,
                       help='Confidence threshold (default: 0.4)')
    parser.add_argument('--no-display', action='store_true',
                       help='Run in headless mode (no display)')
    parser.add_argument('--save', action='store_true',
                       help='Save detection results')

    args = parser.parse_args()

    # Parse image size
    try:
        width, height = map(int, args.img_size.split(','))
        input_size = (width, height)
    except:
        print("Invalid image size format. Using default 320x240")
        input_size = (320, 240)

    # Parse video source
    try:
        video_source = int(args.source)
    except:
        video_source = args.source

    # Initialize detector
    detector = YOLOPiDetector(
        model_path=args.model,
        input_size=input_size
    )
    detector.conf_threshold = args.conf

    # Determine if source is image or video
    if isinstance(video_source, str) and video_source.lower().endswith(('.jpg', '.jpeg', '.png')):
        detector.process_image(video_source, show_result=not args.no_display, save_result=args.save)
    else:
        detector.process_video(video_source, display=not args.no_display)

if __name__ == '__main__':
    main()
