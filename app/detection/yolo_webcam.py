
import cv2
from ultralytics import YOLO

# Load pretrained YOLO model
print("Loading YOLO model...")

model = YOLO("yolov8n.pt")

print("YOLO model loaded successfully!")

# Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()

print("Human detection started!")
print("Press Q to quit.")

while True:

    # Capture frame
    success, frame = camera.read()

    if not success:
        print("Frame capture failed!")
        break

    # Detect only humans (class ID 0)
    results = model(
        frame,
        classes=[0],
        conf=0.50,
        verbose=False
    )

    # Draw detection boxes
    annotated_frame = results[0].plot()

    # Display output
    cv2.imshow(
        "Smart CCTV - Human Detection",
        annotated_frame
    )

    # Quit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Release resources
camera.release()
cv2.destroyAllWindows()

print("Human detection stopped.")
