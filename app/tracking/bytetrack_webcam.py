
import cv2
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()

print("ByteTrack started!")
print("Press Q to quit.")

while True:
    success, frame = camera.read()

    if not success:
        break

    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        classes=[0],
        conf=0.50,
        verbose=False
    )

    result = results[0]
    boxes = result.boxes

    human_count = len(boxes)

    annotated_frame = result.plot()

    cv2.putText(
        annotated_frame,
        f"Humans: {human_count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2
    )

    # Display Track IDs
    if boxes.id is not None:
        track_ids = boxes.id.int().cpu().tolist()
        ids_text = f"Track IDs: {track_ids}"
    else:
        ids_text = "Track IDs: None"

    cv2.putText(
        annotated_frame,
        ids_text,
        (20, 80),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 255),
        2
    )

    cv2.imshow(
        "Smart CCTV - ByteTrack",
        annotated_frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("ByteTrack stopped.")
