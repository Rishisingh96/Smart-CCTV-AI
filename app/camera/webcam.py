
import cv2


def start_webcam():
    # Connect to the default webcam (camera index 0)
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Webcam could not be opened.")
        return

    print("Webcam started successfully!")
    print("Press 'q' to close the camera.")

    try:
        while True:
            # Read a frame from webcam
            success, frame = camera.read()

            if not success:
                print("Error: Could not read frame.")
                break

            # Display the live video
            cv2.imshow("Smart CCTV - Live Camera", frame)

            # Press q to exit
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print("Webcam stopped.")


if __name__ == "__main__":
    start_webcam()
