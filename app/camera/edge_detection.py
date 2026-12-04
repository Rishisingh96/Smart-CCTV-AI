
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

    # Convert to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Apply Gaussian Blur to reduce noise
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)

    # Apply Canny Edge Detection
    edges = cv2.Canny(blurred, 150, 250)

    # Display results
    cv2.imshow("Original CCTV Feed", frame)
    cv2.imshow("Grayscale Image", gray)
    cv2.imshow("Canny Edge Detection", edges)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()
