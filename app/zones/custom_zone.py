
import cv2
import numpy as np
import json

from pathlib import Path
from ultralytics import YOLO


# --------------------------------
# 1. Project paths
# --------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

ZONE_FILE = PROJECT_ROOT / "configs" / "zones.json"


# --------------------------------
# 2. Load YOLO model
# --------------------------------

model = YOLO("yolov8n.pt")


# --------------------------------
# 3. Open webcam
# --------------------------------

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()


# --------------------------------
# 4. Zone variables
# --------------------------------

zone_points = []
zone_completed = False

window_name = "Smart CCTV - Custom Zone"


# --------------------------------
# 5. Mouse callback
# --------------------------------

def draw_zone(event, x, y, flags, param):

    global zone_points

    if event == cv2.EVENT_LBUTTONDOWN and not zone_completed:

        zone_points.append((x, y))

        print(f"Point added: {x}, {y}")


cv2.namedWindow(window_name)

cv2.setMouseCallback(window_name, draw_zone)


# --------------------------------
# 6. Save zone in JSON
# --------------------------------

def save_zone(frame_width, frame_height):

    if len(zone_points) < 3 or not zone_completed:

        print("Complete a polygon before saving!")
        return

    normalized_points = []

    for x, y in zone_points:

        normalized_points.append({
            "x": round((x / frame_width) * 100, 2),
            "y": round((y / frame_height) * 100, 2)
        })

    data = {
        "camera_id": "camera_01",
        "zone_name": "Restricted Area",
        "frame_width": frame_width,
        "frame_height": frame_height,
        "points": normalized_points
    }

    ZONE_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(ZONE_FILE, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4
        )

    print("Zone saved successfully!")
    print(f"File location: {ZONE_FILE}")


# --------------------------------
# 7. Load zone from JSON
# --------------------------------

def load_zone(frame_width, frame_height):

    global zone_points
    global zone_completed

    if not ZONE_FILE.exists():

        print("No saved zone found!")
        return

    try:

        with open(ZONE_FILE, "r", encoding="utf-8") as file:

            data = json.load(file)

        saved_points = data.get("points", [])

        if len(saved_points) < 3:

            print("Invalid zone data!")
            return

        loaded_points = []

        for point in saved_points:

            x = round(
                (point["x"] / 100) * frame_width
            )

            y = round(
                (point["y"] / 100) * frame_height
            )

            loaded_points.append((x, y))

        zone_points = loaded_points
        zone_completed = True

        print("Zone loaded successfully!")

    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:

        print(f"Error loading zone: {error}")


# --------------------------------
# 8. Main camera loop
# --------------------------------

print("Custom Zone Detection Started!")

print("Left Click: Add points")
print("C: Complete polygon")
print("S: Save zone")
print("L: Load saved zone")
print("R: Reset current zone")
print("Q: Quit")


while True:

    success, frame = camera.read()

    if not success:

        print("Frame capture failed!")
        break

    frame_height, frame_width = frame.shape[:2]


    # --------------------------------
    # 9. Human detection and tracking
    # --------------------------------

    results = model.track(
        frame,
        persist=True,
        tracker="bytetrack.yaml",
        classes=[0],
        conf=0.50,
        verbose=False
    )

    boxes = results[0].boxes


    # --------------------------------
    # 10. Draw polygon
    # --------------------------------

    if len(zone_points) >= 2:

        zone_array = np.array(
            zone_points,
            dtype=np.int32
        ).reshape((-1, 1, 2))

        cv2.polylines(
            frame,
            [zone_array],
            zone_completed,
            (0, 0, 255),
            2
        )

        for point in zone_points:

            cv2.circle(
                frame,
                point,
                5,
                (255, 255, 0),
                -1
            )


    # --------------------------------
    # 11. Intrusion detection
    # --------------------------------

    intrusion_count = 0

    for box in boxes:

        x1, y1, x2, y2 = map(
            int,
            box.xyxy[0].tolist()
        )

        center_x = (x1 + x2) // 2
        center_y = (y1 + y2) // 2

        inside_zone = -1

        if zone_completed:

            inside_zone = cv2.pointPolygonTest(
                zone_array,
                (center_x, center_y),
                False
            )

        if zone_completed and inside_zone >= 0:

            intrusion_count += 1

            color = (0, 0, 255)
            status = "INTRUSION!"

        else:

            color = (0, 255, 0)

            status = (
                "NORMAL" if zone_completed
                else "ZONE NOT READY"
            )

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        cv2.circle(
            frame,
            (center_x, center_y),
            5,
            color,
            -1
        )

        cv2.putText(
            frame,
            status,
            (x1, max(y1 - 10, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2
        )


    # --------------------------------
    # 12. Display information
    # --------------------------------

    cv2.putText(
        frame,
        f"Intrusions: {intrusion_count}",
        (20, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 0, 255),
        2
    )

    instruction = (
        "Click: Points | C: Complete | S: Save | "
        "L: Load | R: Reset | Q: Quit"
    )

    cv2.putText(
        frame,
        instruction,
        (20, 70),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.45,
        (255, 255, 255),
        1
    )


    # --------------------------------
    # 13. Display camera
    # --------------------------------

    cv2.imshow(window_name, frame)

    key = cv2.waitKey(1) & 0xFF


    # --------------------------------
    # 14. Keyboard controls
    # --------------------------------

    if key == ord("c") and len(zone_points) >= 3:

        zone_completed = True

        print("Restricted Zone Created!")

    elif key == ord("s"):

        save_zone(frame_width, frame_height)

    elif key == ord("l"):

        load_zone(frame_width, frame_height)

    elif key == ord("r"):

        zone_points.clear()

        zone_completed = False

        print("Current zone reset!")

    elif key == ord("q"):

        break


# --------------------------------
# 15. Release resources
# --------------------------------

camera.release()

cv2.destroyAllWindows()

print("Custom Zone Detection Stopped!")
