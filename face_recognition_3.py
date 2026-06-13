from deepface import DeepFace
from joblib import load
import numpy as np
import os
import cv2

# Loading the predefined Model
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')



for images in os.listdir('random_images'):
    pass

known_faces = load('face_database.joblib')
print(" Model Successfully Loaded ")

for images in os.listdir('datasets'):
    result = DeepFace.represent(
        img_path = f"datasets/{images}" ,
        model_name = 'Facenet' ,
        enforce_detection = True
    )
    
    best_match = None 
    best_distance = float("inf")   
    test_embedding = np.array(result[0]['embedding'])
    
    for person , embeddings in known_faces.items():
        embedding = np.array(embeddings)
        
        distance = np.linalg.norm(
            test_embedding - embedding
        )
        
        if distance < best_distance:
            best_distance = distance
            best_match = person
            
        print(" person recognized ",person)
        print(" Distance ",distance)