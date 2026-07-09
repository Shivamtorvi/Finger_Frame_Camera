# Finger Frame Camera 📸

A gesture-controlled camera built using Python, OpenCV, and MediaPipe. The application allows users to create a virtual photo frame using their fingers. When the frame remains stable, a countdown starts automatically and the selected area is captured and saved as an image.

## Demo

The application follows this workflow:

```text
Show both hands
      ↓
Create a frame using thumb and index fingers
      ↓
Hold the frame still
      ↓
Countdown: 3 → 2 → 1
      ↓
Capture the selected area
      ↓
Save the photo
```

## Features

- Real-time webcam processing
- Two-hand detection
- Thumb and index fingertip tracking
- Dynamic virtual photo frame
- Rectangle smoothing to reduce shaking
- Automatic frame stability detection
- Automatic 3-second countdown
- Locks the selected frame during the countdown
- Crops only the selected area
- Automatically saves captured photos with unique filenames

## Technologies Used

- Python
- OpenCV
- MediaPipe
- Collections `deque`
- Python `time`, `os`, and `datetime` modules

## How It Works

MediaPipe detects 21 landmarks on each hand. This project uses two landmarks from each detected hand:

- Landmark `4` — Thumb tip
- Landmark `8` — Index fingertip

The four fingertip positions from both hands are used to calculate the boundaries of a rectangular photo frame.

The last few rectangle positions are stored and averaged to reduce shaking. When the rectangle remains within a small movement threshold for one second, its position is locked and the countdown begins.

After the countdown finishes, OpenCV crops the area inside the locked rectangle and saves it as an image.

## Project Structure

```text
finger-frame-camera/
│
├── main.py
├── README.md
├── requirements.txt
├── .gitignore
│
└── captured_photos/
    └── Captured images are saved here
```

## Installation

### 1. Clone the repository

```bash
git clone <your-repository-url>
```

Move into the project folder:

```bash
cd finger-frame-camera
```

### 2. Create a virtual environment

This project was developed using Python 3.11.

```bash
py -3.11 -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install the required packages

```bash
pip install -r requirements.txt
```

## Run the Project

```bash
python main.py
```

## How to Use

1. Run the program.
2. Show both hands to the webcam.
3. Use the thumb and index finger of both hands to create a frame.
4. Adjust the frame to select the area you want to capture.
5. Hold your hands still for about one second.
6. The frame will lock automatically.
7. Wait for the `3 → 2 → 1` countdown.
8. The selected area will be captured automatically.
9. The photo will be saved inside the `captured_photos` folder.
10. Press `Q` to close the application.

## Key Concepts

This project demonstrates:

- Computer vision
- Real-time video processing
- Hand landmark detection
- Coordinate conversion
- Moving-average smoothing
- Stability detection
- State management
- Countdown timers
- Image cropping
- Image saving

## Future Improvements

- Detect the exact frame gesture instead of only checking for two hands
- Cancel the countdown if the hands move too much
- Add a camera shutter sound
- Show a preview of the captured photo
- Improve frame stability using exponential smoothing
- Add support for different frame shapes and aspect ratios
- Build a graphical user interface

## Author

**Subham Mohanty**

Built as a computer vision learning project using Python, OpenCV, and MediaPipe.
