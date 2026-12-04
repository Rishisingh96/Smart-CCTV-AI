
import cv2

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("Camera not found!")
    exit()

print("Press Q to quit.")

while True:
    success, frame = camera.read()

    if not success:
        print("Frame capture failed!")
        break

    # Apply Gaussian Blur
    blurred = cv2.GaussianBlur(frame, (15, 15), 0)

    # Display original and blurred images
    cv2.imshow("Original CCTV Feed", frame)
    cv2.imshow("Gaussian Blur", blurred)

    # Quit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
