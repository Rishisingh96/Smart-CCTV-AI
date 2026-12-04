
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

    # Convert BGR image to Grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Apply Binary Thresholding
    threshold_value, binary = cv2.threshold(
        gray,
        127,
        255,
        cv2.THRESH_BINARY
    )

    # Display images
    cv2.imshow("Original Image", frame)
    cv2.imshow("Grayscale Image", gray)
    cv2.imshow("Binary Threshold Image", binary)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
