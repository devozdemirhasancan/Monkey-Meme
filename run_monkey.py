import cv2
import mediapipe as mp
import numpy as np
import os
import time

# --- Configuration ---
IMG_FILES = {
    "hand_only": "1.jpg",    # Only hand visible
    "mouth": "2.jpeg",       # Hand near mouth
    "face": "3.png",         # Face visible
}

MOUTH_THRESHOLD = 0.05  # Threshold for hand-mouth distance

# --- Mediapipe Setup ---
mp_hands = mp.solutions.hands.Hands(
    model_complexity=0,
    max_num_hands=1,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

mp_face = mp.solutions.face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

def load_images():
    images = {}
    for key, path in IMG_FILES.items():
        if not os.path.exists(path):
            print(f"Warning: Image not found: {path}")
            # Create a black placeholder if missing
            images[key] = np.zeros((500, 500, 3), dtype=np.uint8)
        else:
            img = cv2.imread(path)
            if img is None:
                 print(f"Warning: Could not read image: {path}")
                 images[key] = np.zeros((500, 500, 3), dtype=np.uint8)
            else:
                images[key] = img
    return images

def get_mouth_center(face_landmarks):
    # Landmarks 13 and 14 are upper and lower lips
    upper = face_landmarks.landmark[13]
    lower = face_landmarks.landmark[14]
    return (upper.x + lower.x) / 2, (upper.y + lower.y) / 2

def get_index_finger_tip(hand_landmarks):
    # Landmark 8 is index finger tip
    return hand_landmarks.landmark[8]

def main():
    # Try to open OBS Virtual Camera specifically using DirectShow
    # This often works on Windows for named devices
    cap = cv2.VideoCapture('video="OBS Virtual Camera"', cv2.CAP_DSHOW)
    
    if not cap.isOpened():
        print("Could not open OBS Virtual Camera by name. Trying indices...")
        # Fallback to indices 0-3
        for i in range(4):
            cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
            if cap.isOpened():
                print(f"Opened camera index {i}")
                # Read a frame to see if it's valid
                ret, frame = cap.read()
                if ret and frame is not None and np.sum(frame) > 0:
                    print(f"Camera index {i} seems to have content.")
                    break
                else:
                    print(f"Camera index {i} opened but returned empty/black frame.")
                    cap.release()
            
    if not cap.isOpened():
        print("Error: Could not open any video capture device.")
        return

    # Set resolution (optional, helps with performance)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)

    images = load_images()
    current_state = "face" # Default start
    
    # Create windows
    cv2.namedWindow("Debug", cv2.WINDOW_NORMAL)
    cv2.namedWindow("Monkey Meme", cv2.WINDOW_NORMAL)

    print("Starting Monkey Meme App... Press 'q' to quit.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process Mediapipe
        hand_results = mp_hands.process(rgb_frame)
        face_results = mp_face.process(rgb_frame)

        # Logic
        face_detected = False
        hand_detected = False
        near_mouth = False

        if face_results.multi_face_landmarks:
            face_detected = True
            face_landmarks = face_results.multi_face_landmarks[0]
            
            # Draw face landmarks on debug
            mp.solutions.drawing_utils.draw_landmarks(
                frame,
                face_landmarks,
                mp.solutions.face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp.solutions.drawing_styles.get_default_face_mesh_tesselation_style()
            )

        if hand_results.multi_hand_landmarks:
            hand_detected = True
            hand_landmarks = hand_results.multi_hand_landmarks[0]
            
            # Draw hand landmarks on debug
            mp.solutions.drawing_utils.draw_landmarks(
                frame,
                hand_landmarks,
                mp.solutions.hands.HAND_CONNECTIONS
            )

        # Check for "Hand near Mouth"
        if face_detected and hand_detected:
            mx, my = get_mouth_center(face_landmarks)
            tip = get_index_finger_tip(hand_landmarks)
            
            # Calculate distance (normalized coordinates)
            # Aspect ratio correction might be needed for precise measurement, 
            # but raw normalized distance is usually "good enough" for this simple logic
            # if the frame isn't extremely stretched.
            dist = np.hypot(mx - tip.x, my - tip.y)
            
            if dist < MOUTH_THRESHOLD:
                near_mouth = True

        # Determine State
        if face_detected and hand_detected:
            if near_mouth:
                new_state = "mouth"  # 2.jpeg
            else:
                new_state = "hand_only" # 1.jpg (User said "El ve yüz varken 1. fotoğraf")
        elif face_detected:
            new_state = "face"       # 3.png
        elif hand_detected:
            new_state = "hand_only"  # 1.jpg (Fallback for hand only as well)
        else:
            # Default to face if nothing detected, or keep last state
            new_state = "face" 

        current_state = new_state
        
        # Show Debug
        cv2.imshow("Debug", frame)

        # Show Monkey Meme
        # Resize image to fit a reasonable window if needed, or just show as is.
        # The images might be different sizes, so let's resize them to a fixed display size for consistency.
        display_img = images[current_state]
        if display_img is not None:
             # Resize for display consistency (e.g., 800px height)
             h, w = display_img.shape[:2]
             target_h = 600
             scale = target_h / h
             target_w = int(w * scale)
             display_img_resized = cv2.resize(display_img, (target_w, target_h))
             cv2.imshow("Monkey Meme", display_img_resized)

        if cv2.waitKey(5) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
