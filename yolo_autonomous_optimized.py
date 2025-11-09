from ultralytics import YOLO
import cv2
import psutil
import time
import numpy as np

# Get process info
process = psutil.Process()

print("=" * 70)
print("YOLOv8 OPTIMIZATION COMPARISON")
print("FOR AUTONOMOUS VEHICLE PROJECT")
print("=" * 70)

# Load model
print("\nLoading YOLOv8n model...")
model = YOLO('yolov8n.pt')

# Load test image
img = cv2.imread('bus.jpg')
height, width = img.shape[:2]

# Warm-up
_ = model(img, verbose=False)

print("\nRunning benchmarks...")
print("Test 1: FULL CLASSIFICATION (Normal Mode)")
print("Test 2: DETECTION ONLY (Optimized for Speed)")
print("Test 3: LOW CONFIDENCE (Detect More Objects)")

# ============================================================================
# TEST 1: NORMAL MODE - Full classification
# ============================================================================
print("\n" + "-" * 70)
print("TEST 1: NORMAL MODE (Full Classification)")
print("-" * 70)

inference_times_normal = []
ram_normal = []

for i in range(50):
    start = time.time()
    results = model(img, verbose=False, conf=0.25)  # Default confidence
    inference_times_normal.append((time.time() - start) * 1000)
    ram_normal.append(process.memory_info().rss / 1024 / 1024)

avg_inf_normal = np.mean(inference_times_normal)
avg_ram_normal = np.mean(ram_normal)
fps_normal = 1000 / avg_inf_normal

# Count objects
result = model(img, verbose=False, conf=0.25)[0]
objects_normal = len(result.boxes)

print(f"Average Inference: {avg_inf_normal:.2f} ms")
print(f"FPS: {fps_normal:.2f}")
print(f"RAM: {avg_ram_normal:.2f} MB")
print(f"Objects Detected: {objects_normal}")

# ============================================================================
# TEST 2: OPTIMIZED MODE - Faster inference, agnostic detection
# ============================================================================
print("\n" + "-" * 70)
print("TEST 2: OPTIMIZED MODE (Detection Only - For Autonomous Vehicle)")
print("-" * 70)

inference_times_optimized = []
ram_optimized = []

for i in range(50):
    start = time.time()
    # Optimizations:
    # - agnostic_nms=True: Treats all objects the same (no classification)
    # - conf=0.3: Slightly higher confidence for fewer false positives
    # - iou=0.5: Higher IOU threshold to reduce overlapping boxes
    # - max_det=50: Limit maximum detections (faster)
    results = model(img, verbose=False, conf=0.3, iou=0.5, agnostic_nms=True, max_det=50)
    inference_times_optimized.append((time.time() - start) * 1000)
    ram_optimized.append(process.memory_info().rss / 1024 / 1024)

avg_inf_optimized = np.mean(inference_times_optimized)
avg_ram_optimized = np.mean(ram_optimized)
fps_optimized = 1000 / avg_inf_optimized

# Count objects
result = model(img, verbose=False, conf=0.3, iou=0.5, agnostic_nms=True, max_det=50)[0]
objects_optimized = len(result.boxes)

print(f"Average Inference: {avg_inf_optimized:.2f} ms")
print(f"FPS: {fps_optimized:.2f}")
print(f"RAM: {avg_ram_optimized:.2f} MB")
print(f"Objects Detected: {objects_optimized}")

# ============================================================================
# TEST 3: ULTRA-FAST MODE - Maximum speed
# ============================================================================
print("\n" + "-" * 70)
print("TEST 3: ULTRA-FAST MODE (Maximum Speed)")
print("-" * 70)

inference_times_ultra = []
ram_ultra = []

# Resize image to lower resolution for faster processing
img_small = cv2.resize(img, (640, 480))  # Smaller input = faster

for i in range(50):
    start = time.time()
    # Ultra-fast settings:
    # - Lower resolution input
    # - agnostic_nms=True
    # - Higher confidence threshold
    # - Fewer max detections
    results = model(img_small, verbose=False, conf=0.4, iou=0.6, agnostic_nms=True, max_det=30)
    inference_times_ultra.append((time.time() - start) * 1000)
    ram_ultra.append(process.memory_info().rss / 1024 / 1024)

avg_inf_ultra = np.mean(inference_times_ultra)
avg_ram_ultra = np.mean(ram_ultra)
fps_ultra = 1000 / avg_inf_ultra

# Count objects
result = model(img_small, verbose=False, conf=0.4, iou=0.6, agnostic_nms=True, max_det=30)[0]
objects_ultra = len(result.boxes)

print(f"Average Inference: {avg_inf_ultra:.2f} ms")
print(f"FPS: {fps_ultra:.2f}")
print(f"RAM: {avg_ram_ultra:.2f} MB")
print(f"Objects Detected: {objects_ultra}")
print(f"Input Resolution: 640x480 (reduced from {width}x{height})")

# ============================================================================
# COMPARISON MATRIX
# ============================================================================
print("\n" + "=" * 70)
print("PERFORMANCE COMPARISON MATRIX")
print("=" * 70)

speed_improvement = ((avg_inf_normal - avg_inf_optimized) / avg_inf_normal) * 100
fps_improvement = ((fps_optimized - fps_normal) / fps_normal) * 100
ram_reduction = ((avg_ram_normal - avg_ram_optimized) / avg_ram_normal) * 100

ultra_speed_improvement = ((avg_inf_normal - avg_inf_ultra) / avg_inf_normal) * 100
ultra_fps_improvement = ((fps_ultra - fps_normal) / fps_normal) * 100

print(f"\n╔════════════════════════════╦═══════════════╦═══════════════╦═══════════════╗")
print(f"║ Metric                     ║ Normal Mode   ║ Optimized     ║ Ultra-Fast    ║")
print(f"╠════════════════════════════╬═══════════════╬═══════════════╬═══════════════╣")
print(f"║ Inference Time (ms)        ║ {avg_inf_normal:6.2f}        ║ {avg_inf_optimized:6.2f}        ║ {avg_inf_ultra:6.2f}        ║")
print(f"║ FPS                        ║ {fps_normal:6.2f}        ║ {fps_optimized:6.2f}        ║ {fps_ultra:6.2f}        ║")
print(f"║ RAM Usage (MB)             ║ {avg_ram_normal:6.2f}        ║ {avg_ram_optimized:6.2f}        ║ {avg_ram_ultra:6.2f}        ║")
print(f"║ Objects Detected           ║ {objects_normal:6d}        ║ {objects_optimized:6d}        ║ {objects_ultra:6d}        ║")
print(f"║ Classification             ║ Yes           ║ No (Agnostic) ║ No (Agnostic) ║")
print(f"║ Input Resolution           ║ {width}x{height}   ║ {width}x{height}   ║ 640x480       ║")
print(f"╚════════════════════════════╩═══════════════╩═══════════════╩═══════════════╝")

print(f"\n" + "=" * 70)
print("PERFORMANCE GAINS")
print("=" * 70)
print(f"\nOptimized Mode vs Normal Mode:")
print(f"  Speed Improvement: {speed_improvement:.1f}% faster")
print(f"  FPS Improvement: {fps_improvement:.1f}% higher")
print(f"  RAM Reduction: {ram_reduction:.1f}% less memory")

print(f"\nUltra-Fast Mode vs Normal Mode:")
print(f"  Speed Improvement: {ultra_speed_improvement:.1f}% faster")
print(f"  FPS Improvement: {ultra_fps_improvement:.1f}% higher")

print(f"\n" + "=" * 70)
print("RECOMMENDATIONS FOR AUTONOMOUS VEHICLE FYP")
print("=" * 70)
print("\n1. USE OPTIMIZED MODE if you need:")
print("   - Good balance between speed and detection")
print("   - Just need to know 'object exists' not 'what object'")
print("   - Better for obstacle avoidance")
print("   - Full resolution detection")

print("\n2. USE ULTRA-FAST MODE if you need:")
print("   - Maximum speed for real-time processing")
print("   - Running on limited hardware (Raspberry Pi, Jetson Nano)")
print("   - Don't need to detect very small objects")
print("   - Emergency obstacle detection")

print("\n3. KEY OPTIMIZATIONS FOR AUTONOMOUS VEHICLES:")
print("   • agnostic_nms=True → Treats all objects equally (faster)")
print("   • Lower resolution → Faster processing")
print("   • Higher conf threshold → Fewer false positives")
print("   • max_det limit → Prevents processing too many objects")
print("   • Higher IOU → Reduces overlapping bounding boxes")

print("\n" + "=" * 70)
