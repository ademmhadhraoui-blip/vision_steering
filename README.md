# Vision-Based Driving Controller

A real-time Computer Vision project that allows a user to control a racing game using hand movements and gestures captured through a webcam.

The system uses MediaPipe to detect both hands, estimates a steering angle from their positions, recognizes hand gestures, and converts them into keyboard commands.

## Features

- Real-time webcam processing with OpenCV
- Two-hand tracking with MediaPipe
- 21 landmarks detected per hand
- Left and right hand identification
- Palm center estimation
- Steering angle calculation
- Steering smoothing using an Exponential Moving Average
- Steering dead zone
- Steering normalization between `-1` and `1`
- Finger angle calculation
- Hand gesture recognition
- Acceleration using a `GRIP` gesture
- Braking using an `OPEN_HAND` gesture
- Automatic neutral state when hands disappear
- Keyboard state management to avoid repeated key presses
- Safe key release when the application exits

## Controls

The current version uses an AZERTY keyboard layout.

| Movement / Gesture | Action | Key |
|---|---|---|
| Tilt hands left | Turn left | Q |
| Tilt hands right | Turn right | D |
| Grip with both hands | Accelerate | Z |
| Open both hands | Brake | S |
| Unknown / no hands | Neutral | Release keys |
| X | Quit application | - |

## How It Works

```text
Webcam
   ↓
OpenCV
   ↓
MediaPipe Hand Landmarker
   ↓
21 landmarks per hand
   ↓
Palm centers + finger geometry
   ↓
Steering estimation + Gesture recognition
   ↓
Driving commands
   ↓
Q / D / Z / S
   ↓
Racing Game
```

## Gesture Recognition

For each finger, an angle is calculated using three landmarks:

```text
Base → Joint → Tip
```

Two vectors are created:

```text
u = Base - Joint
v = Tip - Joint
```

The angle between the vectors is calculated using the dot product.

Current thresholds:

```text
Angle > 150° → OPEN
Angle < 100° → BENT
Otherwise    → UNKNOWN
```

The four fingers used are:

- Index
- Middle
- Ring
- Pinky

The thumb is currently ignored.

### GRIP

```text
Index  = BENT
Middle = BENT
Ring   = BENT
Pinky  = BENT
```

Result:

```text
GRIP
```

If both hands are detected as `GRIP`:

```text
GRIP + GRIP
→ ACCELERATE
→ Z
```

### OPEN_HAND

```text
Index  = OPEN
Middle = OPEN
Ring   = OPEN
Pinky  = OPEN
```

Result:

```text
OPEN_HAND
```

If both hands are detected as `OPEN_HAND`:

```text
OPEN_HAND + OPEN_HAND
→ BRAKE
→ S
```

All other configurations produce:

```text
NEUTRAL
```

## Steering Estimation

The center of each palm is calculated using landmarks:

```text
0, 5, 9, 13, 17
```

A vector is created between both palm centers:

```python
dx = left_hand_x - right_hand_x
dy = left_hand_y - right_hand_y
```

The steering angle is calculated with:

```python
angle = math.atan2(dy, dx)
```

and converted from radians to degrees.

## Steering Smoothing

To reduce small variations and jitter, an Exponential Moving Average is used:

```text
filtered_angle =
alpha × current_angle
+
(1 - alpha) × previous_angle
```

Current value:

```text
alpha = 0.7
```

A small dead zone is also applied:

```text
|angle| < 1° → 0°
```

## Steering Normalization

The steering angle is converted to a value between:

```text
-1 and +1
```

Current calibration:

```text
Maximum left  ≈ -15°
Maximum right ≈ +20°
```

Example:

```text
-1.0 → full left
-0.5 → partial left
 0.0 → center
+0.5 → partial right
+1.0 → full right
```

The current keyboard implementation converts the steering value into:

```text
steering < -0.15 → LEFT
steering > +0.15 → RIGHT
otherwise        → NEUTRAL
```

## Project Structure

```text
vision_steering/
│
├── models/
│   └── hand_landmarker.task
│
├── src/
│   ├── hand_tracker.py
│   └── gesture.py
│
├── requirements.txt
│
└── README.md
```

## Installation

Install the required dependencies:

```bash
pip install opencv-python mediapipe numpy pynput
```

Place the MediaPipe Hand Landmarker model inside:

```text
models/hand_landmarker.task
```

## Run

From the project root:

```bash
python src/hand_tracker.py
```

Press:

```text
X
```

to stop the application.

## Technologies

- Python
- OpenCV
- MediaPipe
- NumPy
- pynput
- Computer Vision
- Hand Tracking
- Gesture Recognition
- Geometric Feature Extraction
- Real-Time Processing

## Current Status

- [x] Webcam capture
- [x] Hand landmark detection
- [x] Two-hand tracking
- [x] Palm center estimation
- [x] Steering angle estimation
- [x] Steering smoothing
- [x] Steering normalization
- [x] Left / right keyboard steering
- [x] Finger angle estimation
- [x] GRIP gesture recognition
- [x] OPEN_HAND gesture recognition
- [x] Acceleration control
- [x] Brake control
- [x] Neutral fail-safe
- [x] Keyboard key state management
- [ ] Analog virtual gamepad
- [ ] Automatic calibration
- [ ] Gesture temporal filtering
- [ ] Custom Machine Learning gesture classifier
- [ ] Temporal gesture recognition
- [ ] Performance evaluation

## Roadmap

### Analog Steering

The current system calculates a continuous steering value between `-1` and `1`, but the game currently receives binary keyboard commands.

The next step is to use a virtual gamepad:

```text
Hand position
     ↓
Steering angle
     ↓
Steering [-1, 1]
     ↓
Virtual joystick
     ↓
Racing Game
```

This will allow small hand movements to produce small steering movements.

### Automatic Calibration

A future calibration system will allow the user to define:

```text
Neutral position
Maximum left angle
Maximum right angle
```

This will make the controller adapt automatically to different users.

### Machine Learning Gesture Recognition

The current gesture recognition system is based on geometric rules.

A future version could train a custom model using the 21 hand landmarks:

```text
Hand landmarks
      ↓
Feature vector
      ↓
Machine Learning model
      ↓
GRIP / OPEN_HAND / OTHER
```

This would allow a comparison between rule-based gesture recognition and learned gesture recognition.

### Temporal Gesture Recognition

Future versions could recognize gestures based on movement across multiple frames using models such as:

- LSTM
- GRU
- Temporal CNN
- Transformer

## Goal

The long-term goal is to create a complete vision-based driving interface where steering, acceleration and braking are controlled naturally using hand movements without requiring a physical controller.