import cv2
import math 
import mediapipe as mp

def calculate_finger_angle(hand_landmarks, base_index, joint_index, tip_index):
    p_base = hand_landmarks[base_index]
    p_joint = hand_landmarks[joint_index]
    p_tip = hand_landmarks[tip_index]
    u_x = p_base.x - p_joint.x
    u_y = p_base.y - p_joint.y
    v_x = p_tip.x - p_joint.x
    v_y = p_tip.y - p_joint.y
    dot_product = u_x * v_x + u_y * v_y
    norm_u = math.sqrt(u_x * u_x + u_y * u_y)
    norm_v = math.sqrt(v_x * v_x + v_y * v_y)
    cos_angle = dot_product / (norm_u * norm_v)
    cos_angle = max(-1.0, min(1.0, cos_angle))
    angle_radians = math.acos(cos_angle)
    angle_degrees = math.degrees(angle_radians)
    return angle_degrees
def get_finger_state(hand_landmarks, base_index, joint_index, tip_index):
    angle = calculate_finger_angle(
        hand_landmarks,
        base_index,
        joint_index,
        tip_index
    )
    if angle > 150 : 
        return "OPEN"
    elif  angle < 100 :
        return "BENT" 
    else : 
        return "UNKNOWN"
def get_hand_gesture(hand_landmarks):
    index_state = get_finger_state(hand_landmarks, 5, 6, 8)
    middle_state = get_finger_state(hand_landmarks, 9, 10, 12)
    ring_state = get_finger_state(hand_landmarks, 13, 14, 16)
    pinky_state = get_finger_state(hand_landmarks, 17, 18, 20)
    if (
        index_state == "OPEN" 
        and middle_state == "OPEN" 
        and ring_state == "OPEN" 
        and pinky_state == "OPEN" 
        ):
        return "OPEN_HAND"
    elif (
        index_state == "BENT" and 
        middle_state == "BENT" and 
        ring_state == "BENT" and 
        pinky_state == "BENT" 
        ): 
        return "GRIP"
    else:
        return "UNKNOWN"
