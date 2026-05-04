from ultralytics import YOLO
import cv2
import numpy as np
import requests
import paho.mqtt.client as mqtt
import json
import time

# MQTT CONFIGURATION
MQTT_BROKER = "broker.hivemq.com"
MQTT_PORT = 1883
MQTT_TOPIC = "esp32/camera/yolo"

# Load the model and class-name map
model = YOLO("yolov8s.pt")
names = model.names  # e.g. {0: 'person', 1: 'bicycle', …}

# Create and connect the MQTT client
mqtt_client = mqtt.Client()
mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)

# Get one frame from ESP32 CAM
while 1:
    try:
        response = requests.get("http://192.168.142.97/capture", timeout=5)
        img_array = np.frombuffer(response.content, np.uint8)
        image = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
        if image is None:
            print("[WARN] Empty frame, skipping")
            time.sleep(0.5)
            continue

        results = model.predict(source=image, conf=0.5, verbose=False)
        boxes = results[0].boxes

        detections = []
        for box in boxes:
            cls_id = int(box.cls[0])
            detections.append({"class_name": names[cls_id]})

        payload = json.dumps({"detections": detections})
        mqtt_client.publish(MQTT_TOPIC, payload)
        print(f"[MQTT] Published: {payload}")
    except requests.RequestException as e:
        print(f"[WARN] Cam fetch failed: {e}")
        time.sleep(1)
    except Exception as e:
        print(f"[ERROR] {e}")
        time.sleep(1)
