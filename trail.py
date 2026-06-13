from deepface import DeepFace
from joblib import load
import numpy as np
import cv2
import os

# -----------------------------
# Load Database
# -----------------------------
known_faces = load("face_database.joblib")

THRESHOLD = 0.9

# -----------------------------
# OpenCV Face Detector
# -----------------------------
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades +
    "haarcascade_frontalface_default.xml"
)

for image_name in os.listdir("actual_dataset"):

    image_path = os.path.join(
        "random_images",
        image_name
    )

    img = cv2.imread(image_path)

    if img is None:
        print(f"Could not read {image_name}")
        continue

    gray = cv2.cvtColor(
        img,
        cv2.COLOR_BGR2GRAY
    )

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(50, 50)
    )

    if len(faces) == 0:
        print(f"{image_name} -> No face detected")
        continue

    # -----------------------------
    # Process each detected face
    # -----------------------------
    for (x, y, w, h) in faces:

        face_roi = img[y:y+h, x:x+w]

        try:
            result = DeepFace.represent(
                img_path=face_roi,
                model_name="Facenet",
                enforce_detection=False
            )

            if len(result) == 0:
                raise Exception(
                    "No embedding generated"
                )

            test_embedding = np.array(
                result[0]["embedding"]
            )

        except Exception as e:

            print(
                f"{image_name} -> "
                f"Embedding Error: {e}"
            )

            cv2.rectangle(
                img,
                (x, y),
                (x+w, y+h),
                (0, 0, 255),
                2
            )

            cv2.putText(
                img,
                "Unknown",
                (x, y-10),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.8,
                (0, 0, 255),
                2
            )

            continue

        best_match = None
        best_distance = float("inf")

        # -----------------------------
        # Compare with Database
        # -----------------------------
        for person, embeddings in known_faces.items():

            if len(embeddings) == 0:
                continue

            distances = []

            for db_embedding in embeddings:

                db_embedding = np.array(
                    db_embedding
                )

                distance = np.linalg.norm(
                    test_embedding -
                    db_embedding
                )

                distances.append(distance)

            # Minimum distance
            person_distance = min(distances)

            if person_distance < best_distance:

                best_distance = person_distance
                best_match = person

        # -----------------------------
        # Recognition Decision
        # -----------------------------
        if (
            best_match is not None and
            best_distance < THRESHOLD
        ):

            label = (
                f"{best_match} "
                f"({best_distance:.2f})"
            )

            color = (0, 255, 0)

        else:

            label = (
                f"Unknown "
                f"({best_distance:.2f})"
            )

            color = (0, 0, 255)

        # -----------------------------
        # Draw Results
        # -----------------------------
        cv2.rectangle(
            img,
            (x, y),
            (x+w, y+h),
            color,
            2
        )

        cv2.putText(
            img,
            label,
            (x, y-10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            color,
            2
        )

        print(
            f"{image_name} -> {label}"
        )

    cv2.imshow(
        "Face Recognition",
        img
    )

    key = cv2.waitKey(3000)

    if key & 0xFF == ord('q'):
        break

cv2.destroyAllWindows()