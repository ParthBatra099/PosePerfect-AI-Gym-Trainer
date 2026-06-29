# 🏋️ Pose Perfect – AI Gym Trainer v2.0

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.8.1-green.svg)](https://opencv.org/)
[![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10.7-orange.svg)](https://mediapipe.dev/)

## 📋 Project Overview

**Pose Perfect** is a real-time AI-powered gym trainer application that uses computer vision and pose estimation to monitor exercises. The application detects the user's movements through a webcam, calculates angles, counts repetitions, and provides instant feedback on exercise form.

## ✨ Features

- **Multi-Exercise Support**: Bicep Curl and Push-Up (more coming)
- **Real-time Pose Detection**: MediaPipe's BlazePose model
- **Smart Repetition Counting**: State machine-based counting
- **Form Validation**: Real-time form correction feedback
- **Sound Alerts**: Audio feedback for form correction
- **Visual Progress Bar**: Real-time extension tracking
- **Workout Summary**: Detailed statistics on completion
- **Keyboard Shortcuts**: Quick exercise switching (1, 2, R, Q)

## 🛠️ Technology Used

- **Language**: Python 3.11+
- **Computer Vision**: OpenCV
- **Pose Estimation**: MediaPipe (BlazePose)
- **Mathematical Computation**: NumPy
- **Sound**: playsound / winsound

## 🤖 AI Model

Uses **MediaPipe Pose** (BlazePose) for real-time pose estimation of 33 body landmarks.

## 📐 How It Works

### Bicep Curl Detection
1. Tracks shoulder, elbow, and wrist
2. Calculates elbow angle using vector mathematics
3. State machine: START → UP → DOWN → UP
4. Counts reps and validates form

### Push-Up Detection
1. Tracks shoulder, elbow, wrist, hip, and knee
2. Calculates elbow angle and body alignment
3. Validates body straightness
4. State machine: START → UP → DOWN → UP

## 🎮 Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `1` | Switch to Bicep Curl |
| `2` | Switch to Push-Up |
| `R` | Reset Workout |
| `Q` | Quit Application |

## 📁 Project Structure
