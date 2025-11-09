from ultralytics import YOLO
import psutil
import time
import cv2
import numpy as np

# Get process info
process = psutil.Process()

print("=" * 70)
print("YOLOv8 BENCHMARK & PERFORMANCE MATRIX")
print("=" * 70)

# Measure initial memory
initial_memory = process.memory_info().rss / 1024 / 1024  # MB
print(f"\nInitial RAM: {initial_memory:.2f} MB")

# Load model and measure
print("\nLoading YOLOv8n model...")
start_load = time.time()
model = YOLO('yolov8n.pt')
load_time = time.time() - start_load
after_load_memory = process.memory_info().rss / 1024 / 1024  # MB

print(f"Model loaded in: {load_time:.2f} seconds")
print(f"RAM after loading: {after_load_memory:.2f} MB")
print(f"Model size in RAM: {after_load_memory - initial_memory:.2f} MB")

# Load test image
print("\nLoading test image (bus.jpg)...")
img = cv2.imread('bus.jpg')
if img is None:
    print("Error: Could not load bus.jpg")
    exit()

height, width = img.shape[:2]
print(f"Image resolution: {width}x{height}")

# Warm-up run
print("\nPerforming warm-up inference...")
_ = model(img, verbose=False)

# Benchmark inference
print("\nRunning benchmark (100 inferences)...")
inference_times = []
ram_usage = []

for i in range(100):
    start_inference = time.time()
    results = model(img, verbose=False)
    inference_time = (time.time() - start_inference) * 1000  # ms
    inference_times.append(inference_time)

    # Measure RAM
    current_ram = process.memory_info().rss / 1024 / 1024
    ram_usage.append(current_ram)

    if (i + 1) % 20 == 0:
        print(f"  Progress: {i + 1}/100 inferences completed")

# Calculate statistics
avg_inference = np.mean(inference_times)
min_inference = np.min(inference_times)
max_inference = np.max(inference_times)
std_inference = np.std(inference_times)

avg_ram = np.mean(ram_usage)
max_ram = np.max(ram_usage)

# Calculate theoretical max FPS
max_fps = 1000 / avg_inference

# Get CPU info
cpu_percent = process.cpu_percent(interval=1)
cpu_count = psutil.cpu_count()
total_ram = psutil.virtual_memory().total / 1024 / 1024  # MB

# Display results
print("\n" + "=" * 70)
print("SYSTEM INFORMATION")
print("=" * 70)
print(f"CPU Cores: {cpu_count}")
print(f"Total System RAM: {total_ram:.0f} MB ({total_ram/1024:.2f} GB)")
print(f"CPU Usage: {cpu_percent:.1f}%")

print("\n" + "=" * 70)
print("MODEL INFORMATION")
print("=" * 70)
print(f"Model: YOLOv8n (Nano)")
print(f"Model File Size: {6.5} MB (approx)")
print(f"Model Load Time: {load_time:.2f} seconds")
print(f"Input Resolution: {width}x{height}")

print("\n" + "=" * 70)
print("PERFORMANCE METRICS")
print("=" * 70)

print(f"\nInference Time (100 runs):")
print(f"  Average: {avg_inference:.2f} ms")
print(f"  Minimum: {min_inference:.2f} ms")
print(f"  Maximum: {max_inference:.2f} ms")
print(f"  Std Dev: {std_inference:.2f} ms")

print(f"\nFrames Per Second:")
print(f"  Theoretical Max FPS: {max_fps:.2f}")
print(f"  Realistic FPS (with overhead): {max_fps * 0.8:.2f}")

print(f"\nRAM Usage:")
print(f"  Initial RAM: {initial_memory:.2f} MB")
print(f"  After Model Load: {after_load_memory:.2f} MB")
print(f"  During Inference (Avg): {avg_ram:.2f} MB")
print(f"  Peak RAM: {max_ram:.2f} MB")
print(f"  Model Memory Footprint: {after_load_memory - initial_memory:.2f} MB")
print(f"  Total Memory Used: {max_ram - initial_memory:.2f} MB")

print(f"\nCPU Usage:")
print(f"  Average CPU: {cpu_percent:.1f}%")
print(f"  Per Core: {cpu_percent / cpu_count:.1f}%")

print("\n" + "=" * 70)
print("PERFORMANCE MATRIX")
print("=" * 70)
print(f"╔════════════════════════════════════╦═══════════════════════════╗")
print(f"║ Metric                             ║ Value                     ║")
print(f"╠════════════════════════════════════╬═══════════════════════════╣")
print(f"║ Model                              ║ YOLOv8n (Nano)            ║")
print(f"║ Model Load Time                    ║ {load_time:.2f} seconds             ║")
print(f"║ Average Inference Time             ║ {avg_inference:.2f} ms                  ║")
print(f"║ Min Inference Time                 ║ {min_inference:.2f} ms                  ║")
print(f"║ Max Inference Time                 ║ {max_inference:.2f} ms                  ║")
print(f"║ Theoretical Max FPS                ║ {max_fps:.2f}                     ║")
print(f"║ Realistic FPS (with overhead)      ║ {max_fps * 0.8:.2f}                     ║")
print(f"║ Model Memory Footprint             ║ {after_load_memory - initial_memory:.2f} MB                  ║")
print(f"║ Average RAM Usage                  ║ {avg_ram:.2f} MB                  ║")
print(f"║ Peak RAM Usage                     ║ {max_ram:.2f} MB                  ║")
print(f"║ Total Memory Used                  ║ {max_ram - initial_memory:.2f} MB                  ║")
print(f"║ CPU Usage                          ║ {cpu_percent:.1f}%                     ║")
print(f"║ CPU Cores Available                ║ {cpu_count}                         ║")
print(f"║ Input Resolution                   ║ {width}x{height}                ║")
print(f"╚════════════════════════════════════╩═══════════════════════════╝")

print("\n" + "=" * 70)
print("RECOMMENDATIONS")
print("=" * 70)
if max_fps > 30:
    print("✓ Performance: Excellent for real-time applications")
elif max_fps > 15:
    print("✓ Performance: Good for most real-time applications")
else:
    print("! Performance: May struggle with real-time video")

if max_ram < 500:
    print("✓ Memory: Low memory footprint, suitable for edge devices")
elif max_ram < 1000:
    print("✓ Memory: Moderate memory usage")
else:
    print("! Memory: High memory usage")

print("=" * 70)
