from ultralytics import YOLO
import cv2
import psutil
import time
import numpy as np

# Get process info
process = psutil.Process()

# Performance metrics storage
fps_list = []
ram_list = []
inference_time_list = []

# Load the YOLOv8 model
print("=" * 60)
print("YOLOv8 PERFORMANCE MONITORING")
print("=" * 60)
print("\nLoading YOLOv8 model...")
start_load = time.time()
model = YOLO('yolov8n.pt')
load_time = time.time() - start_load

# Initial memory measurement
initial_memory = process.memory_info().rss / 1024 / 1024  # MB

print(f"Model loaded in: {load_time:.2f} seconds")
print(f"Initial RAM usage: {initial_memory:.2f} MB")

# Open laptop camera
print("\nOpening camera...")
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Could not open camera")
    exit()

# Get camera properties
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
print(f"Camera resolution: {width}x{height}")

print("\nStarting detection...")
print("Press 'q' to quit and see final statistics")
print("=" * 60)

frame_count = 0
start_time = time.time()

# Run real-time detection
while True:
    # Read frame from camera
    ret, frame = cap.read()

    if not ret:
        print("Error: Could not read frame")
        break

    frame_count += 1

    # Measure inference time
    inference_start = time.time()
    results = model(frame, stream=True, verbose=False)

    # Process results
    for result in results:
        inference_time = time.time() - inference_start
        inference_time_list.append(inference_time * 1000)  # Convert to ms

        # Get the annotated frame
        annotated_frame = result.plot()

        # Calculate FPS
        elapsed_time = time.time() - start_time
        fps = frame_count / elapsed_time
        fps_list.append(fps)

        # Get current RAM usage
        current_memory = process.memory_info().rss / 1024 / 1024  # MB
        ram_list.append(current_memory)

        # Count detected objects
        num_objects = len(result.boxes)

        # Display metrics on frame
        y_offset = 30
        cv2.putText(annotated_frame, f"FPS: {fps:.1f}", (10, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(annotated_frame, f"RAM: {current_memory:.1f} MB", (10, y_offset + 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(annotated_frame, f"Inference: {inference_time*1000:.1f} ms", (10, y_offset + 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(annotated_frame, f"Objects: {num_objects}", (10, y_offset + 90),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Display the frame
        cv2.imshow('YOLOv8 Performance Monitor', annotated_frame)

    # Break loop if 'q' is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()

# Calculate statistics
total_time = time.time() - start_time
avg_fps = np.mean(fps_list)
avg_ram = np.mean(ram_list)
avg_inference = np.mean(inference_time_list)
max_ram = np.max(ram_list)
min_inference = np.min(inference_time_list)
max_inference = np.max(inference_time_list)

# Display final statistics
print("\n" + "=" * 60)
print("PERFORMANCE STATISTICS")
print("=" * 60)
print(f"\nModel Information:")
print(f"  Model: YOLOv8n (Nano)")
print(f"  Model Load Time: {load_time:.2f} seconds")
print(f"  Input Resolution: {width}x{height}")

print(f"\nProcessing Performance:")
print(f"  Total Frames Processed: {frame_count}")
print(f"  Total Runtime: {total_time:.2f} seconds")
print(f"  Average FPS: {avg_fps:.2f}")

print(f"\nInference Time:")
print(f"  Average: {avg_inference:.2f} ms")
print(f"  Min: {min_inference:.2f} ms")
print(f"  Max: {max_inference:.2f} ms")

print(f"\nRAM Usage:")
print(f"  Initial: {initial_memory:.2f} MB")
print(f"  Average: {avg_ram:.2f} MB")
print(f"  Peak: {max_ram:.2f} MB")
print(f"  Additional RAM used: {avg_ram - initial_memory:.2f} MB")

print(f"\nCPU Usage:")
cpu_percent = process.cpu_percent(interval=1)
print(f"  Current CPU: {cpu_percent:.1f}%")

print("\n" + "=" * 60)
print("Performance Matrix Summary")
print("=" * 60)
print(f"| Metric              | Value                 |")
print(f"|---------------------|----------------------|")
print(f"| FPS                 | {avg_fps:.2f}                |")
print(f"| Inference Time      | {avg_inference:.2f} ms           |")
print(f"| RAM Usage           | {avg_ram:.2f} MB            |")
print(f"| Peak RAM            | {max_ram:.2f} MB            |")
print(f"| CPU Usage           | {cpu_percent:.1f}%               |")
print("=" * 60)
