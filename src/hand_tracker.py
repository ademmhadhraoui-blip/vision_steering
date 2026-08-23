import cv2
import mediapipe as mp
import time 
import math
from pynput.keyboard import Controller, Key
from gesture import  calculate_finger_angle , get_finger_state , get_hand_gesture


MODEL_PATH = "models/hand_landmarker.task"
camera = cv2.VideoCapture(0)
keyboard = Controller()

options = mp.tasks.vision.HandLandmarkerOptions(
    base_options = mp.tasks.BaseOptions(model_asset_path=MODEL_PATH) , 
    running_mode=mp.tasks.vision.RunningMode.VIDEO,
    num_hands=2,
    min_hand_detection_confidence=0.5,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5,    
)

def update_action_keys(action, accelerate_pressed, brake_pressed):
    if action == "ACCELERATE" and not accelerate_pressed:
        keyboard.press("z")
        accelerate_pressed = True
    if brake_pressed and action == "ACCELERATE":
        keyboard.release("s")
        brake_pressed = False
    if action == "BRAKE" and not brake_pressed:
        keyboard.press("s")
        brake_pressed = True
    if accelerate_pressed and action == "BRAKE":
        keyboard.release("z")
        accelerate_pressed = False
    if action == "NEUTRAL":
        if accelerate_pressed:
            keyboard.release("z")
            accelerate_pressed = False
        if brake_pressed:
            keyboard.release("s")
            brake_pressed = False
    return accelerate_pressed, brake_pressed


def update_direction_keys(direction , left_pressed, right_pressed):
    if direction == 'LEFT' and  not left_pressed:
        keyboard.press("q") 
        left_pressed = True
    if  right_pressed == True and direction == "LEFT" :
        keyboard.release("d")
        right_pressed = False
    if direction == 'RIGHT' and not right_pressed:
        keyboard.press('d')
        right_pressed = True
    if left_pressed == True and direction == "RIGHT" : 
        keyboard.release('q')
        left_pressed = False
    if direction == "NEUTRAL":
        if left_pressed:
            keyboard.release("q")
            left_pressed = False

        if right_pressed:
            keyboard.release("d")
            right_pressed = False
    return left_pressed, right_pressed

try :
    with mp.tasks.vision.HandLandmarker.create_from_options(options) as landmarker:
        alpha = 0.7
        angle_filtered = 0.0
        left_pressed = False
        right_pressed = False
        accelerate_pressed = False
        brake_pressed = False   
        while True :
            success, frame = camera.read()
            
            if not success : 
                raise RuntimeError("Impossible de lire une frame")
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB )
            mp_image = mp.Image(
                image_format=mp.ImageFormat.SRGB,
                data=rgb_frame
            )
            timestamp_ms = int(time.perf_counter() * 1000)
            result = landmarker.detect_for_video(mp_image, timestamp_ms)
            left_point = None
            right_point = None
            centre_main_droite = None 
            centre_main_gauche = None
            left_gesture = None
            right_gesture = None
            if result.hand_landmarks:
        
                for hand_index, hand_landmarks in enumerate(result.hand_landmarks):
                    index_state = get_finger_state(hand_landmarks, 5, 6, 8)
                    middle_state = get_finger_state(hand_landmarks, 9, 10, 12)
                    ring_state = get_finger_state(hand_landmarks, 13, 14, 16)
                    pinky_state = get_finger_state(hand_landmarks, 17, 18, 20)
                    print(
                    "Index:", index_state,
                    "Middle:", middle_state,
                    "Ring:", ring_state,
                    "Pinky:", pinky_state
                    )
                    middle_angle = calculate_finger_angle(hand_landmarks, 9, 10, 12)
                    print("Middle angle :", middle_angle)
                    hand_gesture = get_hand_gesture(hand_landmarks)
                    print("Gesture :", hand_gesture)

                    hand_category = result.handedness[hand_index][0]
                    if hand_category.category_name == "Left":
                        left_gesture = hand_gesture
                    elif hand_category.category_name == "Right":
                        right_gesture = hand_gesture
                    
                    wrist = hand_landmarks[0]
                    height, width, _ = frame.shape
                    wrist_x = int(wrist.x * width)
                    wrist_y = int(wrist.y * height)
                    centre_x = (
                        hand_landmarks[5].x
                        + hand_landmarks[0].x
                        + hand_landmarks[9].x
                        + hand_landmarks[13].x
                        + hand_landmarks[17].x
                    ) / 5
                    centre_x_pixel = int(centre_x *width)
                    
                    centre_y = (
                        hand_landmarks[5].y
                        + hand_landmarks[0].y
                        + hand_landmarks[9].y
                        + hand_landmarks[13].y
                        + hand_landmarks[17].y
                    ) / 5
                    centre_y_pixel = int(centre_y * height) 
                    if hand_category.category_name == "Left":
                        left_point = (wrist_x, wrist_y)
                        centre_main_gauche = (centre_x_pixel , centre_y_pixel)
                    elif hand_category.category_name == "Right":
                        right_point = (wrist_x, wrist_y)
                        centre_main_droite = (centre_x_pixel ,centre_y_pixel)
                    label = f"{hand_category.category_name} {hand_category.score:.2f}"
                    cv2.putText(
                        frame,
                        label,
                        (wrist_x + 10, wrist_y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2,
                    )
                    mp.tasks.vision.drawing_utils.draw_landmarks(
                        frame,
                        hand_landmarks,
                        mp.tasks.vision.HandLandmarksConnections.HAND_CONNECTIONS,
                    )
                
            if left_gesture == "GRIP" and right_gesture == "GRIP" : 
                    action = "ACCELERATE"
            elif left_gesture == "OPEN_HAND"  and right_gesture == "OPEN_HAND" :
                    action = "BRAKE"
            else : 
                    action = "NEUTRAL"
            print("ACTION :", action)
            print("LEFT :", left_gesture, "| RIGHT :", right_gesture)
            accelerate_pressed, brake_pressed = update_action_keys(
                    action,
                    accelerate_pressed,
                    brake_pressed
                )
            if centre_main_gauche is not None and centre_main_droite is not None:
                cv2.line(
                frame,
                centre_main_gauche,
                centre_main_droite,
                (255, 0, 0),
                4,
                )

                dx = centre_main_gauche[0] - centre_main_droite[0] 
                dy = centre_main_gauche[1] - centre_main_droite[1] 
                angle_radians = math.atan2(dy, dx)
                angle_degrees = math.degrees(angle_radians)
                angle_filtered = alpha * angle_degrees + (1 - alpha) * angle_filtered
                
                if abs(angle_filtered) < 1 :
                    angle_filtered = 0 
                angle_label = f"Angle : {angle_filtered:.1f} deg"
                if angle_filtered < 0 : 
                    steering = angle_filtered / 15 
                elif angle_filtered > 0 : 
                    steering = angle_filtered / 20
                else : 
                    steering = 0
                steering = max(-1, min(1, steering))
                if steering < -0.15:
                    direction = "LEFT"
                elif steering > 0.15:
                    direction = "RIGHT"
                else:
                    direction = "NEUTRAL"
                (left_pressed , right_pressed) = update_direction_keys( direction, left_pressed, right_pressed)

            

                cv2.putText(
                    frame,
                    angle_label,
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8,
                    (0, 255, 255),
                    2,
                )
            else : 
                steering = 0
                angle_filtered = 0
                direction = "NEUTRAL"
                (left_pressed , right_pressed) = update_direction_keys( direction, left_pressed, right_pressed)
            cv2.imshow("frame analyséé" ,frame)
            if cv2.waitKey(1) == ord("x"):
                break
            
finally : 
    keyboard.release("q")
    keyboard.release("d")
    keyboard.release("z")
    keyboard.release("s")
    camera.release()
    cv2.destroyAllWindows()
