import cv2
import pygame
from gtts import gTTS
import os
import math
import tkinter as tk
from PIL import Image, ImageTk

import tempfile
import time
import threading

# Initialize pygame mixer
try:
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
except Exception as e:
    print("Warning: pygame.mixer.init() failed:", e)

thres = 0.5  # Detection threshold


# Load class names
classNames = []

with open('coco.names', 'rt') as f:
    classNames = f.read().rstrip('\n').split('\n')
    

# Load the pre-trained model (SSD MobileNet)
configPath = 'ssd_mobilenet_v3_large_coco_2020_01_14.pbtxt'
weightsPath = 'frozen_inference_graph.pb'
net = cv2.dnn_DetectionModel(weightsPath, configPath)
net.setInputSize(320, 320)
net.setInputScale(1.0 / 127.5)
net.setInputMean((127.5, 127.5, 127.5))
net.setInputSwapRB(True)

# Cooldown to avoid repeated speech
SPEECH_COOLDOWN = 3.0
last_spoken = {}

# ---------- Background audio thread ----------
def speak_text_async(text, obj_name):
    def _speak():
        try:
            tts = gTTS(text=text, lang='en', slow=False)
            fd, path = tempfile.mkstemp(suffix=".mp3")
            os.close(fd)
            try:
                tts.save(path)
                if not pygame.mixer.get_init():
                    pygame.mixer.init()
                pygame.mixer.music.load(path)
                pygame.mixer.music.play()




                
                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)
            finally:
                try:
                    os.remove(path)
                except:
                    pass
        except Exception as e:
            print("Audio Error:", e)

    threading.Thread(target=_speak, daemon=True).start()
    last_spoken[obj_name] = time.time()

# ---------- Object Detection ----------
def getObjects(img, draw=True, objects=[]):
    height, width, _ = img.shape
    center_x, center_y = width // 2, height // 2
    classIds, confs, bbox = net.detect(img, confThreshold=thres, nmsThreshold=0.2)
    

    if len(objects) == 0:
        objects = classNames
    objectInfo = []

    if len(classIds) != 0:
        for classId, confidence, box in zip(classIds.flatten(), confs.flatten(), bbox):
            className = classNames[classId - 1]
            if className in objects:
                objectInfo.append([box, className])
                obj_center_x = (box[0] + box[2]) // 2
                obj_center_y = (box[1] + box[3]) // 2

                
                dx, dy = obj_center_x - center_x, obj_center_y - center_y
                angle = math.atan2(dy, dx) * 180 / math.pi

                if draw:
                    cv2.rectangle(img, box, color=(0, 255, 0), thickness=2)
                    cv2.putText(img, f"{className.upper()} {round(confidence * 100, 2)}%",
                                (box[0] + 10, box[1] + 30), cv2.FONT_HERSHEY_COMPLEX, 1, (0, 255, 0), 2)

                    if angle < -45:
                        direction = "to your left"
                    elif -45 <= angle <= 45:
                        direction = "in front of you"
                    else:
                        direction = "to your right"

                    info_text = f"{className} detected {direction}."
                    direction_label.config(text=f"Direction: {info_text}")

                    # Speak once per object every cooldown seconds
                    if className not in last_spoken or (time.time() - last_spoken[className] > SPEECH_COOLDOWN):
                        speak_text_async(info_text, className)

    return img, objectInfo

# ---------- Video Update ----------
def update_video_feed():
    ret, frame = cap.read()
    if not ret:
        root.after(100, update_video_feed)
        return

    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    frame, _ = getObjects(frame)
    img = cv2.resize(frame, (640, 480))
    photo = ImageTk.PhotoImage(image=Image.fromarray(img))

    display_label.imgtk = photo
    display_label.configure(image=photo)
    display_label.after(20, update_video_feed)

# ---------- Main Program ----------
if __name__ == "__main__":
    cap = cv2.VideoCapture(0)
    cap.set(3, 640)
    cap.set(4, 480)

    root = tk.Tk()
    root.title("Object Detection with Voice Assistance")

    display_label = tk.Label(root)
    display_label.pack()

    direction_label = tk.Label(root, text="Direction: ", font=("Arial", 14))
    direction_label.pack(fill="x")

    update_video_feed()
    root.mainloop()

    cap.release()
    cv2.destroyAllWindows()
