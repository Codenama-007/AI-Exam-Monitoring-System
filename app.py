import cv2
from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort
import mediapipe as mp
import argparse
import time
import os
import db_manager

# Initialize SQLite database
db_manager.init_db()

# MEDIAPIPE SETUP

mp_face = mp.solutions.face_mesh

face_mesh = mp_face.FaceMesh(
    static_image_mode=False,
    max_num_faces=1,
    refine_landmarks=False,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)


def get_head_direction(frame):
    if frame.size == 0:
        return 0

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = face_mesh.process(rgb)

    if not result.multi_face_landmarks:
        return 0

    landmarks = result.multi_face_landmarks[0].landmark

    left_eye = landmarks[33]
    right_eye = landmarks[263]

    dx = left_eye.x - right_eye.x

    return dx


# MODEL + TRACKER

print("Loading YOLO Model...")
model = YOLO("Models/yolov8n.pt")
print("Model Loaded Successfully")

tracker = DeepSort(max_age=30)


# STORAGE

scores = {}
last_logged = {}


# ARGUMENT PARSING & VIDEO SOURCE SETUP

parser = argparse.ArgumentParser(description="AI Exam Monitoring System")
parser.add_argument("--video", type=str, default=None, help="Path to input video file (defaults to webcam)")
args = parser.parse_args()

# Select input source
video_source = args.video
if video_source is None:
    video_source = 0
    print("No video source specified, attempting to open webcam 0...")
else:
    print(f"Opening video file: {video_source}")

capture = cv2.VideoCapture(video_source)

if not capture.isOpened():
    if video_source == 0:
        print("Webcam 0 not available. Searching for test videos in 'videos' folder...")
        videos_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "videos")
        if os.path.exists(videos_dir):
            video_files = [f for f in os.listdir(videos_dir) if f.endswith(('.mp4', '.avi', '.mov', '.mkv'))]
            if video_files:
                fallback_video = os.path.join(videos_dir, video_files[0])
                print(f"Fallback to video file: {fallback_video}")
                capture = cv2.VideoCapture(fallback_video)
            else:
                print("No video files found in 'videos' directory.")
        else:
            print("'videos' directory does not exist.")
    
    if not capture.isOpened():
        print("Error: Could not open any video source.")
        exit(1)

while True:

    success, frame = capture.read()

    if not success:
        break

    results = model(frame)

    detections = []
    phones = []


    # DETECTIONS

    for result in results:

        for box in result.boxes:

            x1, y1, x2, y2 = box.xyxy[0]
            conf = float(box.conf[0])
            cls = int(box.cls[0])

            x1, y1, x2, y2 = map(int, (x1, y1, x2, y2))

            # PERSON
            if cls == 0 and conf > 0.5:

                detections.append(
                    ([x1, y1, x2 - x1, y2 - y1],
                     conf,
                     "person")
                )

            # PHONE
            elif cls == 67 and conf > 0.4:

                phones.append((x1, y1, x2, y2))

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 255),
                    2
                )

                cv2.putText(
                    frame,
                    "PHONE",
                    (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 255),
                    2
                )


    # TRACKING

    tracks = tracker.update_tracks(
        detections,
        frame=frame
    )

    for track in tracks:

        if not track.is_confirmed():
            continue

        track_id = track.track_id

        x1, y1, x2, y2 = map(
            int,
            track.to_ltrb()
        )


        # SCORE INIT

        if track_id not in scores:

            scores[track_id] = {
                "head": 0,
                "phone": 0,
                "total": 0
            }


        # PERSON CROP

        person_crop = frame[y1:y2, x1:x2]


        # HEAD SCORE

        head_dir = get_head_direction(person_crop)

        if abs(head_dir) > 0.05:
            scores[track_id]["head"] += 0.02
        else:
            scores[track_id]["head"] -= 0.01

        scores[track_id]["head"] = max(
            0,
            min(scores[track_id]["head"], 1)
        )


        # PHONE SCORE

        phone_detected = False

        for px1, py1, px2, py2 in phones:

            center_x = (px1 + px2) // 2
            center_y = (py1 + py2) // 2

            if (
                x1 <= center_x <= x2
                and
                y1 <= center_y <= y2
            ):
                phone_detected = True
                break

        if phone_detected:
            scores[track_id]["phone"] += 0.05
        else:
            scores[track_id]["phone"] -= 0.01

        scores[track_id]["phone"] = max(
            0,
            min(scores[track_id]["phone"], 1)
        )


        # TOTAL SCORE

        scores[track_id]["total"] = (
            scores[track_id]["phone"] * 0.6
            +
            scores[track_id]["head"] * 0.4
        )

        # CLASSIFICATION

        if scores[track_id]["total"] > 0.6:

            color = (0, 0, 255)
            label = "SUSPICIOUS"

            # Determine specific event type
            if scores[track_id]["phone"] > 0.5 and scores[track_id]["head"] > 0.5:
                event_type = "Phone & Head Deviation"
            elif scores[track_id]["phone"] > 0.5:
                event_type = "Phone Detected"
            elif scores[track_id]["head"] > 0.5:
                event_type = "Head Deviation"
            else:
                event_type = "Suspicious Behaviour"

            # Log with cooldown (5 seconds)
            current_time = time.time()
            if track_id not in last_logged or (current_time - last_logged[track_id] >= 5.0):
                db_manager.log_event(track_id, scores[track_id]["total"], event_type)
                last_logged[track_id] = current_time

        else:

            color = (255, 0, 0)
            label = "NORMAL"

        # DRAWING

        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            color,
            2
        )

        cv2.putText(
            frame,
            f"ID:{track_id} {label} {scores[track_id]['total']:.2f}",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            color,
            2
        )

    cv2.imshow(
        "Behavior Analysis System",
        frame
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

capture.release()
cv2.destroyAllWindows()