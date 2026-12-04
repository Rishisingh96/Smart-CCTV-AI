
import cv2
import numpy as np
from ultralytics import YOLO


# 1. Load YOLO model
model = YOLO("yolov8n.pt")


# 2. Open webcam
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()


# 3. Define restricted zone coordinates
zone_points = np.array([
    [150, 150],
    [550, 150],
    [550, 450],
    [150, 450]
], dtype=np.int32)


print("Restricted Zone Detection Started!")
print("Press Q to quit.")


# 4. Main camera loop
while True:

    success, frame = camera.read()

    if not success:
        print("Frame capture failed!")
        break


    # 5. Detect and track humans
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


    # 6. Draw restricted zone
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


    # 7. Process every detected person
    for box in boxes:

        # Get bounding box coordinates
        x1, y1, x2, y2 = map(
            int,
            box.xyxy[0].tolist()
        )


        # 8. Calculate bounding box center
        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2


        # 9. Check whether center point is inside zone
        inside_zone = cv2.pointPolygonTest(
            zone_points,
            (center_x, center_y),
            False
        )


        # 10. Decide intrusion status
        if inside_zone >= 0:

            intrusion_count += 1

            color = (0, 0, 255)
            status = "INTRUSION!"

        else:

            color = (0, 255, 0)
            status = "NORMAL"


        # 11. Draw person bounding box
        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            color,
            2
        )


        # 12. Draw center point
        cv2.circle(
            frame,
            (center_x, center_y),
            6,
            color,
            -1
        )


        # 13. Display person status
        cv2.putText(
            frame,
            status,
            (x1, max(y1 - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            color,
            2
        )


    # 14. Display intrusion count
    cv2.putText(
        frame,
        f"Intrusions: {intrusion_count}",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 0, 255),
        2
    )


    # 15. Display camera frame
    cv2.imshow(
        "Smart CCTV - Restricted Zone",
        frame
    )


    # 16. Quit program
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


# 17. Release resources
camera.release()
cv2.destroyAllWindows()

print("Restricted Zone Detection Stopped!")
