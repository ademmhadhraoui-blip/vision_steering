import cv2
import time 
camera = cv2.VideoCapture(0)
camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

start_time = time.perf_counter()
frame_count = 0
try :
    while True:
        success, frame = camera.read()

        if not success:
            print("Impossible de lire une frame")
            break


        frame = cv2.flip(frame, 1)

        frame_count += 1
        elapsed_time = time.perf_counter() - start_time

        if elapsed_time >= 1.0:
            fps = frame_count / elapsed_time
            print(f"FPS : {fps:.1f}")

            frame_count = 0
            start_time = time.perf_counter()
        cv2.imshow("Webcam", frame)

        if cv2.waitKey(1) == ord("q"):
            break

finally :
    camera.release()
    cv2.destroyAllWindows()