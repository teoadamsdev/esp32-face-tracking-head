"""Face detection test: grabs frames from the ESP32-CAM and draws a box around faces."""
import os
import cv2
import numpy as np
import requests

CAM_IP = "192.168.1.20"   # ESP32-CAM IP (shown as "Camera Ready!" in the Serial Monitor)
URL = f"http://{CAM_IP}/capture"

# YuNet face detector (OpenCV Zoo), stored next to this script
MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "face_detection_yunet.onnx")
detector = cv2.FaceDetectorYN.create(MODEL, "", (320, 240), 0.8)

print("Connecting to camera:", URL)
print("Press q in the 'Robot Eye' window to quit")

while True:
    try:
        r = requests.get(URL, timeout=3)
    except requests.RequestException as e:
        print("Camera not reachable...", e)
        continue

    img = cv2.imdecode(np.frombuffer(r.content, np.uint8), cv2.IMREAD_COLOR)
    if img is None:
        continue

    h, w = img.shape[:2]
    detector.setInputSize((w, h))
    _, faces = detector.detect(img)

    if faces is not None:
        for f in faces:
            x, y, fw, fh = f[:4].astype(int)
            cv2.rectangle(img, (x, y), (x + fw, y + fh), (0, 255, 0), 2)

    cv2.imshow("Robot Eye", img)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
    if cv2.getWindowProperty("Robot Eye", cv2.WND_PROP_VISIBLE) < 1:
        break

cv2.destroyAllWindows()
