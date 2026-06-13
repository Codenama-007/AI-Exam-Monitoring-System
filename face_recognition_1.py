import cv2

capture = cv2.VideoCapture(0)

faces_Cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

while True:
    
    success , frame = capture.read()
    
    if not success:
        print(" No frames Found ")
        break
    
    gray = cv2.cvtColor(frame , cv2.COLOR_BGR2RGB)
    
    faces = faces_Cascade.detectMultiScale(
        gray ,
        scaleFactor = 1.1 ,
        minNeighbors = 5
    )
    
    for x , y , width , height in faces:
        cv2.rectangle(frame , (x , y) , (x + width , y + height) , (0 , 255 , 0) , 2)
        cv2.putText(frame , f"face detected" , (x-10 , y-10) , cv2.FONT_HERSHEY_COMPLEX , 1 , (0 , 255 , 0) , 2)
        
    cv2.imshow("Face Recognition",frame)
    
    if cv2.waitKey(1) == ord("q"):
        print(" Thank You for using opencv ")
        break
    
capture.release()
cv2.destroyAllWindows()