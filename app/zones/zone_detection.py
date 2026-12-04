
import cv2
import numpy as np
from ultralytics import YOLO

model = YOLO("yolov8n.pt")

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()

# Restricted zone polygon coordinates
# Change these coordinates according to your camera view.
zone_points = np.array([
    [150, 150],
    [550, 150],
    [550, 450],
    [150, 450]
], dtype=np.int32)

print("Restricted Zone Detection Started!")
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

    # Draw restricted zone
    cv2.polylines(
        frame,
        [zone_points],
        True,
        (0, 0, 255),
        2
    )

    cv2.putText(
        frame,
        "RESTRICTED ZONE",
        (150, 135),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 0, 255),
        2
    )

    intrusion_count = 0

    for box in boxes:
        x1, y1, x2, y2 = map(
            int, box.xyxy[0].tolist()
        )

        # Calculate bottom-center point of person
        center_x = (x1 + x2) // 2
        bottom_y = y2

        # Check whether person is inside zone
        inside_zone = cv2.pointPolygonTest(
            zone_points,
            (center_x, bottom_y),
            False
        )

        if inside_zone >= 0:
            intrusion_count += 1

            color = (0, 0, 255)
            status = "INTRUSION!"
        else:
            color = (0, 255, 0)
            status = "NORMAL"

        # Draw person bounding box
        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        # Draw person's bottom-center point
        cv2.circle(
            frame,
            (center_x, bottom_y),
            6,
            color,
            -1
        )

        cv2.putText(
            frame,
            status,
            (x1, max(y1 - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2
        )

    cv2.putText(
        frame,
        f"Intrusions: {intrusion_count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 0, 255),
        2
    )

    cv2.imshow(
        "Smart CCTV - Restricted Zone",
        frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()

print("Restricted Zone Detection Stopped!")
