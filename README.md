# 🤖 Robotic Arm Gesture Control Project

A real-time hand gesture-controlled robotic arm using **MediaPipe**, **OpenCV**, and **Arduino**. Control your robotic arm naturally with simple hand movements!

## 🎬 Demo

![Robotic Arm Demo](/gif/demo.gif)

*Real-time gesture control in action - seamless hand tracking and robotic arm response*

## 🎯 Project Overview

This project demonstrates gesture-based control of a robotic arm, where hand gestures captured through a webcam are processed in real-time and translated into robotic arm movements. The system recognizes 12+ different hand gestures and sends corresponding commands to an Arduino/Esp32-controlled robotic arm.

**🎥 See it in action:** [LinkedIn Demo Video](https://www.linkedin.com/posts/abdul-manan404_robotics-opencv-mediapipe-activity-7373418217777754112-vFcf?utm_source=share&utm_medium=member_desktop&rcm=ACoAAEmC3K8BzJfHF-EUWr1dS80Nrql8ESB10qI)

## ✨ Features

- **Real-time gesture recognition** using MediaPipe hand tracking
- **12+ gesture commands** including OPEN, FIST, PEACE, OK, GUN, etc.
- **Smooth gesture filtering** with 5-frame averaging to reduce noise
- **Arduino serial communication** for robotic arm control
- **Visual feedback** with hand skeleton overlay on black background
- **Video recording** capability for demonstration purposes
- **High accuracy** detection (85% confidence threshold)

## 🎮 Supported Gestures

| Gesture | Description | Use Case |
|---------|-------------|----------|
| OPEN | All fingers extended | Open gripper |
| FIST | All fingers closed | Close gripper |
| PEACE | Index + Middle finger | Two-step movement |
| THUMB | Only thumb up | Base rotation |
| INDEX | Only index finger | Precise pointing |
| OK | Thumb-index circle | Confirm action |
| GUN | Thumb + Index | Specific positioning |
| FOUR | Four fingers (no thumb) | Multi-step command |


## 📦 Software Dependencies

Install the required packages:

```bash
pip install opencv-python mediapipe pyserial numpy
```

Or use the provided requirements file:
```bash
pip install -r requirements.txt
```

## 🚀 Setup & Usage

1. **Connect your Arduino** to the computer via USB
2. **Update the COM port** in the code (line 10):
   ```python
   arduino = serial.Serial('COM3', 9600, timeout=1)  # Change COM3 to your port
   ```
3. **Run the gesture tracker**:
   ```bash
   python hand_gesture_tracker_main.py
   ```
4. **Position your hand** in front of the camera
5. **Make gestures** to control the robotic arm
6. **Press 'q'** to quit the application

## 🔧 Technical Details

- **Hand Detection**: MediaPipe with 85% confidence threshold
- **Gesture Classification**: Custom algorithm using finger tip/PIP landmark analysis
- **Communication**: Serial protocol at 9600 baud rate
- **Video Output**: XVID codec at 20 FPS
- **Smoothing**: 5-frame gesture history for stable recognition


## 🐛 Troubleshooting

- **No hand detected**: Ensure good lighting and clear hand visibility
- **Arduino connection issues**: Check COM port and baud rate
- **Gesture not recognized**: Make clear, distinct gestures within camera frame
- **Lag in response**: Check system performance and reduce video resolution if needed

## 🎉 Project Showcase

This project was successfully implemented and demonstrated, showcasing smooth and responsive gesture control. The integration of computer vision with embedded systems provides an intuitive way to interact with robotic hardware.

*Built with passion for robotics and AI! 🤖💡*

---

**Tech Stack:** Python | OpenCV | MediaPipe | Arduino | Serial Communication | Computer Vision

**Project Type:** Robotics | Human-Computer Interaction | Embedded Systems