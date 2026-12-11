"""Face tracking: detects a face in the ESP32-CAM stream and points the pan/tilt servos at it.

Three threads run in parallel so nothing blocks:
  camera_reader  -> keeps the latest frame from the MJPEG stream
  main loop      -> runs face detection and computes target angles
  servo_sender   -> sends only the newest angles to the servo ESP32 over HTTP
"""
import os
import time
import threading
import cv2
import numpy as np
import requests

CAM_IP = "192.168.1.20"     # ESP32-CAM IP
SERVO_IP = "192.168.1.19"   # servo ESP32 IP (runs servo_web_control.ino)

STREAM_URL = f"http://{CAM_IP}:81/stream"   # continuous MJPEG stream (fast)
CAPTURE_URL = f"http://{CAM_IP}/capture"    # single frames (slow fallback)
SERVO_URL = f"http://{SERVO_IP}/set"

# Sensitivity: degrees the servo turns when the face moves across the whole image
PAN_GAIN = 300
TILT_GAIN = 200

# Set to True if a servo moves in the wrong direction
INVERT_PAN = False
INVERT_TILT = False

MODEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "face_detection_yunet.onnx")
detector = cv2.FaceDetectorYN.create(MODEL, "", (320, 240), 0.8)

latest_frame = None
running = True


def camera_reader():
    """Always keep only the newest frame so latency does not build up."""
    global latest_frame
    cap = cv2.VideoCapture(STREAM_URL)
    if cap.isOpened():
        print("Stream OK")
        while running:
            ok, frame = cap.read()
            if ok:
                latest_frame = frame
            else:
                time.sleep(0.05)
        cap.release()
    else:
        print("Stream did not open, falling back to /capture (slower)")
        s = requests.Session()
        while running:
            try:
                r = s.get(CAPTURE_URL, timeout=3)
                img = cv2.imdecode(np.frombuffer(r.content, np.uint8), cv2.IMREAD_COLOR)
                if img is not None:
                    latest_frame = img
            except requests.RequestException:
                print("Camera not reachable...")
                time.sleep(0.5)


target = {"pan": 90, "tilt": 90}
sent = {"pan": None, "tilt": None}


def servo_sender():
    """Send the newest target angles without blocking the video loop."""
    s = requests.Session()
    while running:
        for name, servo in (("pan", 1), ("tilt", 2)):
            a = target[name]
            if sent[name] is None or abs(a - sent[name]) >= 2:
                try:
                    s.get(SERVO_URL, params={"s": servo, "a": a}, timeout=0.5)
                    sent[name] = a
                except requests.RequestException:
                    print("Servo ESP32 not responding")
                    time.sleep(0.5)
        time.sleep(0.02)


threading.Thread(target=camera_reader, daemon=True).start()
threading.Thread(target=servo_sender, daemon=True).start()

print("Press q in the 'Robot Eye' window to quit")
fps, t_last = 0.0, time.time()

while True:
    if latest_frame is None:
        time.sleep(0.05)
        continue
    img = latest_frame.copy()

    h, w = img.shape[:2]
    detector.setInputSize((w, h))
    _, faces = detector.detect(img)

    if faces is not None:
        x, y, fw, fh = faces[0][:4].astype(int)
        cx, cy = x + fw // 2, y + fh // 2
        cv2.rectangle(img, (x, y), (x + fw, y + fh), (0, 255, 0), 2)
        cv2.circle(img, (cx, cy), 4, (0, 0, 255), -1)

        # Face position in the image (0..1) -> servo angle (image centre = 90°)
        px, py = cx / w, cy / h
        if INVERT_PAN:
            px = 1 - px
        if INVERT_TILT:
            py = 1 - py
        target["pan"] = max(10, min(170, int(90 + (px - 0.5) * PAN_GAIN)))
        target["tilt"] = max(40, min(140, int(90 + (py - 0.5) * TILT_GAIN)))

    now = time.time()
    fps = 0.9 * fps + 0.1 * (1 / max(now - t_last, 1e-3))
    t_last = now
    cv2.putText(img, f"FPS {fps:.0f}  pan {target['pan']}  tilt {target['tilt']}",
                (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)

    cv2.imshow("Robot Eye", img)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break
    if cv2.getWindowProperty("Robot Eye", cv2.WND_PROP_VISIBLE) < 1:
        break

running = False
cv2.destroyAllWindows()
