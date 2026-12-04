
import cv2
from ultralytics import YOLO

model = YOLO("yolov8n.pt")
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()

while True:
    success, frame = camera.read()

    if not success:
        break

    results = model(
        frame,
        classes=[0],
        conf=0.50,
        verbose=False
    )

    boxes = results[0].boxes

    # Count detected humans
    human_count = len(boxes)

    annotated_frame = results[0].plot()

    # Display human count
    cv2.putText(
        annotated_frame,
        f"Humans: {human_count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    cv2.imshow("Smart CCTV - Human Counting", annotated_frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
