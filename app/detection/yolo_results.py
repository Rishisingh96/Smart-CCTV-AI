
import cv2
from ultralytics import YOLO

model = YOLO("yolov8n.pt")
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()

print("Detection started!")
print("Press P to print detection details.")
print("Press Q to quit.")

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

    annotated_frame = results[0].plot()
    cv2.imshow("Smart CCTV - Detection Results", annotated_frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("p"):
        print("\n--- Detection Details ---")

        for box in boxes:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            x1, y1, x2, y2 = map(
                int, box.xyxy[0].tolist()
            )

            print(f"Class ID: {class_id}")
            print(f"Confidence: {confidence:.2f}")
            print(f"Coordinates: {x1}, {y1}, {x2}, {y2}")
            print("------------------------")

    if key == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
print("Detection stopped.")
