import cv2
import numpy as np
import datetime
import os
from gtts import gTTS
from playsound import playsound

# Load Haar Cascade for face detection
face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

# Open webcam
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # CAP_DSHOW fixes camera not opening issue on Windows
cap.set(3, 640)
cap.set(4, 480)

if not cap.isOpened():
    print("❌ Error: Unable to open the camera.")
    exit()

print("✅ Camera opened successfully! Press ESC or close window to exit.")

# Focal length (tuned for your camera)
focalLength = 3.85 * 100

# Variables to control repeated audio
last_message = ""
last_audio_time = datetime.datetime.now()

while True:
    ret, img = cap.read()
    if not ret:
        print("⚠️ Unable to read from camera.")
        break

    img = cv2.flip(img, 1)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.GaussianBlur(gray, (5, 5), 0)

    # Detect faces
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=5, minSize=(30, 30))
    count = len(faces)

    for (x, y, w, h) in faces:
        cv2.rectangle(img, (x, y), (x + w, y + h), (255, 0, 0), 2)

        roi_gray = gray[y:y + h, x:x + w]
        length = roi_gray.shape[0]
        breadth = roi_gray.shape[1]

        # Distance calculation (approx)
        Distance = (length * breadth) / focalLength

        cv2.putText(img, f"Person Detected", (30, 80),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
        cv2.putText(img, f"Distance: {round(Distance, 2)}", (30, 110),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Select spoken message
        if Distance < 20:
            message = "Person is very close"
        elif Distance < 60:
            message = "Person is near"
        elif Distance < 120:
            message = "Person is at medium distance"
        else:
            message = "Person is far away"

        now = datetime.datetime.now()
        if message != last_message or (now - last_audio_time).total_seconds() > 5:
            try:
                tts = gTTS(message)
                tts.save("distance.mp3")
                playsound("distance.mp3")
                os.remove("distance.mp3")
            except:
                pass
            last_message = message
            last_audio_time = now

    # Show camera output
    cv2.imshow("Person Detection", img)

    # Exit on ESC key
    key = cv2.waitKey(1) & 0xFF
    if key == 27:  # ESC key
        break

    # Exit if window closed manually (X button)
    if cv2.getWindowProperty("Person Detection", cv2.WND_PROP_VISIBLE) < 1:
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
print("✅ Camera closed successfully.")
