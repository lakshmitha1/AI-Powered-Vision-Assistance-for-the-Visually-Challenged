import cv2
import numpy as np
from gtts import gTTS
import os
from playsound import playsound
import time

# ------------------------------------------------------------
# 🔧 YOLO Model Paths
# ------------------------------------------------------------
config_path = "yolov3.cfg"
weights_path = "yolov3.weights"
names_path = "coco.names"

# Check for files
if not all(os.path.exists(p) for p in [config_path, weights_path, names_path]):
    print("❌ Missing YOLO model files! Please ensure yolov3.cfg, yolov3.weights, and coco.names are in the same folder.")
    exit()

# ------------------------------------------------------------
# ✅ Load YOLO Network
# ------------------------------------------------------------
net = cv2.dnn.readNetFromDarknet(config_path, weights_path)
net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)

layer_names = net.getLayerNames()
output_layers = [layer_names[i - 1] for i in net.getUnconnectedOutLayers().flatten()]

# ------------------------------------------------------------
# 🐾 Load COCO Class Names
# ------------------------------------------------------------
with open(names_path, "r") as f:
    classes = [line.strip() for line in f.readlines()]

animal_classes = [
    "bird", "cat", "dog", "horse", "sheep", "cow",
    "elephant", "bear", "zebra", "giraffe"
]

# ------------------------------------------------------------
# 📷 Initialize Camera
# ------------------------------------------------------------
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

font = cv2.FONT_HERSHEY_SIMPLEX
colors = np.random.uniform(0, 255, size=(len(classes), 3))

print("🔍 Detecting animals... Press 'q' or click ❌ to quit.")
detected_animals = set()
last_speak_time = 0

# ------------------------------------------------------------
# 🚀 Detection Loop
# ------------------------------------------------------------
while True:
    ret, frame = cap.read()
    if not ret:
        print("⚠️ Camera disconnected or frame not captured.")
        break

    frame = cv2.resize(frame, (640, 480))
    height, width, _ = frame.shape

    # Prepare input blob
    blob = cv2.dnn.blobFromImage(frame, 1/255.0, (320, 320), swapRB=True, crop=False)
    net.setInput(blob)
    outs = net.forward(output_layers)

    class_ids, confidences, boxes = [], [], []

    for out in outs:
        for detection in out:
            scores = detection[5:]
            class_id = np.argmax(scores)
            confidence = scores[class_id]
            if confidence > 0.5:
                center_x = int(detection[0] * width)
                center_y = int(detection[1] * height)
                w = int(detection[2] * width)
                h = int(detection[3] * height)
                x = int(center_x - w / 2)
                y = int(center_y - h / 2)
                boxes.append([x, y, w, h])
                confidences.append(float(confidence))
                class_ids.append(class_id)

    indexes = cv2.dnn.NMSBoxes(boxes, confidences, 0.5, 0.4)
    current_animals = set()

    for i in indexes.flatten():
        label = str(classes[class_ids[i]])
        if label in animal_classes:
            x, y, w, h = boxes[i]
            color = colors[class_ids[i]]
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            cv2.putText(frame, label, (x, y - 10), font, 1, color, 2)
            current_animals.add(label)

    # Display detection info
    if current_animals:
        text = f"Animals detected: {', '.join(current_animals)}"
        cv2.putText(frame, text, (20, 50), font, 1, (255, 255, 255), 2)
        detected_animals.update(current_animals)

        # Speak every 10 seconds
        if time.time() - last_speak_time > 10:
            tts = gTTS(f"I see {', '.join(current_animals)}")
            tts.save("detected.mp3")
            playsound("detected.mp3")
            os.remove("detected.mp3")
            last_speak_time = time.time()
    else:
        cv2.putText(frame, "No animals detected", (20, 50), font, 1, (0, 0, 255), 2)

    cv2.imshow("🐾 Fast Animal Detection", frame)

    # 🛑 Exit if 'q' pressed or window closed (❌)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
    if cv2.getWindowProperty("🐾 Fast Animal Detection", cv2.WND_PROP_VISIBLE) < 1:
        break

# ------------------------------------------------------------
# 🧹 Cleanup
# ------------------------------------------------------------
cap.release()
cv2.destroyAllWindows()
print("👋 Camera closed and program ended safely.")
