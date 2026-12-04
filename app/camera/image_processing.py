
import cv2

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()

print("Press P to inspect center pixel.")
print("Press S to save image.")
print("Press Q to quit.")

while True:
    success, frame = camera.read()

    if not success:
        print("Frame capture failed!")
        break

    height, width, channels = frame.shape

    # Center pixel coordinates
    center_y = height // 2
    center_x = width // 2

    # Read center pixel BGR values
    pixel = frame[center_y, center_x]

    # Display live camera
    cv2.imshow("Smart CCTV Camera", frame)

    key = cv2.waitKey(1) & 0xFF

    if key == ord("p"):
        print("Image Dimensions:", frame.shape)
        print("Center Pixel Position:", center_x, center_y)
        print("Center Pixel BGR:", pixel)

    if key == ord("s"):
        saved = cv2.imwrite(
            "storage/snapshots/pixel_test.jpg",
            frame
        )

        if saved:
            print("Image saved successfully!")
        else:
            print("Image could not be saved!")

    if key == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
