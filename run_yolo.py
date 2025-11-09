from ultralytics import YOLO
import cv2

# Load the YOLOv8 model
print("Loading YOLOv8 model...")
model = YOLO('yolov8n.pt')

# Open laptop camera (0 is usually the default camera)
print("Opening camera...")
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Could not open camera")
    exit()

print("Camera opened successfully!")
print("Press 'q' to quit")

# Run real-time detection
while True:
    # Read frame from camera
    ret, frame = cap.read()

    if not ret:
        print("Error: Could not read frame")
        break

    # Run YOLO detection on the frame
    results = model(frame, stream=True, verbose=False)

    # Process results
    for result in results:
        # Get the annotated frame (with bounding boxes)
        annotated_frame = result.plot()

        # Display the frame
        cv2.imshow('YOLOv8 Camera Detection', annotated_frame)

    # Break loop if 'q' is pressed
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# Release resources
cap.release()
cv2.destroyAllWindows()
print("Camera closed")
