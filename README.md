# Monkey Meme Camera App

This application uses your webcam (or OBS Virtual Camera) to track your face and hands, displaying a specific "Monkey Meme" image based on your gestures.

## Features

- **Face & Hand Tracking**: Uses Mediapipe to detect face and hand landmarks.
- **Dynamic Image Switching**:
  - **Hand + Face**: Shows `1.jpg` (Monkey covering face/hand visible).
  - **Hand near Mouth**: Shows `2.jpeg` (Monkey with hand on mouth).
  - **Face Only**: Shows `3.png` (Neutral Monkey).
- **Debug View**: Shows the raw camera feed with tracking landmarks.

## Prerequisites

- Python 3.8+
- Webcam or OBS Virtual Camera

## Installation

1.  **Clone or Download** the repository.
2.  **Create a Virtual Environment** (optional but recommended):
    ```bash
    python -m venv .venv
    # Windows
    .venv\Scripts\activate
    # Mac/Linux
    source .venv/bin/activate
    ```
3.  **Install Dependencies**:
    ```bash
    pip install opencv-python mediapipe numpy
    ```

## Usage

1.  **Prepare Images**: Ensure you have `1.jpg`, `2.jpeg`, and `3.png` in the project directory.
2.  **Run the App**:
    ```bash
    python run_monkey.py
    ```
3.  **Controls**:
    - The app will attempt to open "OBS Virtual Camera" first. If not found, it tries default webcams.
    - Press `q` to quit the application.

## Logic Details

- **State 1 (Hand + Face)**: If both a face and a hand are detected, and the hand is NOT near the mouth, it shows `1.jpg`.
- **State 2 (Mouth)**: If a face and hand are detected, and the index finger is close to the mouth center, it shows `2.jpeg`.
- **State 3 (Face)**: If only a face is detected (no hand), it shows `3.png`.
- **Fallback**: If only a hand is detected, it falls back to `1.jpg`. If nothing is detected, it defaults to `3.png`.
