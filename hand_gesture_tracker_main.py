import cv2
import mediapipe as mp
import math
import serial
import time
from collections import deque
import numpy as np

# ---- Arduino Serial Setup ----
arduino = serial.Serial('COM3', 9600, timeout=1)  # Change COM3 to your Arduino port
time.sleep(2)  # wait for Arduino to reset

# ---- Mediapipe Setup ----
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.85,
    min_tracking_confidence=0.85
)

FINGER_TIPS = [4, 8, 12, 16, 20]
FINGER_PIPS = [2, 6, 10, 14, 18]

SMOOTHING_FRAMES = 5
gesture_history = deque(maxlen=SMOOTHING_FRAMES)

# ---- Video Recorder Setup ----
cap = cv2.VideoCapture(0)
frame_width = int(cap.get(3))
frame_height = int(cap.get(4))
out = cv2.VideoWriter(
    "hand_output.avi",
    cv2.VideoWriter_fourcc(*'XVID'),
    20.0,
    (frame_width, frame_height)
)

# ---- Helper Functions ----
def calculate_distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])

def calculate_angle(a, b, c):
    ab = [a[0] - b[0], a[1] - b[1]]
    bc = [c[0] - b[0], c[1] - b[1]]
    dot = ab[0]*bc[0] + ab[1]*bc[1]
    mag_ab = math.hypot(ab[0], ab[1])
    mag_bc = math.hypot(bc[0], bc[1])
    if mag_ab * mag_bc == 0: 
        return 0
    return math.degrees(math.acos(dot / (mag_ab * mag_bc)))

def is_thumb_open(landmarks, handedness):
    thumb_mcp = [landmarks[2].x, landmarks[2].y]
    thumb_ip = [landmarks[3].x, landmarks[3].y]
    thumb_tip = [landmarks[4].x, landmarks[4].y]
    angle = calculate_angle(thumb_mcp, thumb_ip, thumb_tip)
    threshold_angle = 45
    if angle > threshold_angle:
        if handedness == "Left" and thumb_tip[0] > thumb_mcp[0]:
            return True
        elif handedness == "Right" and thumb_tip[0] < thumb_mcp[0]:
            return True
    return False

def classify_hand_gesture(landmarks, hand_label="Right"):
    finger_states = []
    # Thumb
    finger_states.append(1 if is_thumb_open(landmarks, hand_label) else 0)
    # Other fingers
    for tip, pip in zip(FINGER_TIPS[1:], FINGER_PIPS[1:]):
        finger_states.append(1 if landmarks[tip].y < landmarks[pip].y else 0)

    # ---- Gesture Mapping ----
    if finger_states == [1,1,1,1,1]:
        return "OPEN"      
    if finger_states == [0,0,0,0,0]:
        return "FIST"      
    if finger_states[1]==1 and finger_states[2]==1 and finger_states[0]==0 and finger_states[3]==0 and finger_states[4]==0:
        return "PEACE"     
    if finger_states[0]==1 and sum(finger_states[1:])==0:
        return "THUMB"     
    if finger_states[1]==1 and sum(finger_states[2:])==0 and finger_states[0]==0:
        return "INDEX"     
    if finger_states[1]==1 and finger_states[2]==1 and finger_states[3]==1 and finger_states[4]==1 and finger_states[0]==0:
        return "FOUR"      
    if finger_states[2]==1 and sum([finger_states[0], finger_states[1], finger_states[3], finger_states[4]])==0:
        return "MIDDLE"    
    # OK Sign
    thumb_tip = [landmarks[4].x, landmarks[4].y]
    index_tip = [landmarks[8].x, landmarks[8].y]
    dist = calculate_distance(thumb_tip, index_tip)
    if dist < 0.05 and finger_states[2]==1 and finger_states[3]==1 and finger_states[4]==1:
        return "OK"
    # Gun Sign
    if finger_states[0]==1 and finger_states[1]==1 and finger_states[2]==0 and finger_states[3]==0 and finger_states[4]==0:
        return "GUN"
    # Index Down
    if finger_states[0]==1 and finger_states[1]==0 and finger_states[2]==1 and finger_states[3]==1 and finger_states[4]==1:
        return "INDEX_DOWN"
    # Pinky + Ring only
    if finger_states[0]==0 and finger_states[1]==0 and finger_states[2]==0 and finger_states[3]==1 and finger_states[4]==1:
        return "PINKY_RING"
    if finger_states[0]==1 and finger_states[1]==1 and finger_states[2]==1 and finger_states[3]==0 and finger_states[4]==0:
        return "THUMB_PEACE"
    if finger_states[0]==1 and finger_states[1]==0 and finger_states[2]==1 and finger_states[3]==0 and finger_states[4]==0:
        return "THUMB_MIDDLE"

    return "UNKNOWN"

# ---- OpenCV Loop ----
last_gesture = None

while True:
    ret, frame = cap.read()
    if not ret:
        break
    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)
    gesture = "No Hand Detected"

    # ---- Create Black Background ----
    black_frame = np.zeros_like(frame)

    if result.multi_hand_landmarks:
        for hand_landmarks, hand_handedness in zip(result.multi_hand_landmarks, result.multi_handedness):
            hand_label = hand_handedness.classification[0].label
            landmarks = hand_landmarks.landmark

            # Draw skeleton on black background
            mp_drawing.draw_landmarks(black_frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # Gesture classification
            gesture = classify_hand_gesture(landmarks, hand_label)
            gesture_history.append(gesture)
            gesture = max(set(gesture_history), key=gesture_history.count)

    # ---- Send to Arduino ----
    if gesture != last_gesture and gesture not in ["No Hand Detected", "UNKNOWN"]:
        arduino.write((gesture + "\n").encode())
        print(f"Sent to Arduino: {gesture}")
        last_gesture = gesture

    # ---- Display Gesture Text ----
    cv2.putText(black_frame, f"Gesture: {gesture}", (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,0), 2)

    cv2.imshow("Hand Gesture Recognition", black_frame)

    out.write(black_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
out.release()
cv2.destroyAllWindows()
arduino.close()
