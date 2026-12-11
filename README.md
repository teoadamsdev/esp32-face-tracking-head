# ESP32 Face-Tracking Robot Head

A low-cost vision system where an **ESP32-CAM** streams video over Wi-Fi, a
**Python + OpenCV** program detects faces, and a second **ESP32** drives two
servos (pan/tilt) to point towards the detected face.

It follows the basic robotics loop: **sense → process → act**.

```
ESP32-CAM  --(Wi-Fi, MJPEG)-->  PC: Python + OpenCV  --(Wi-Fi, HTTP)-->  ESP32 + 2x SG90 servos
  (sense)                         (face detection)                         (act)
```

## Hardware
- ESP32 DevKit (ESP-32D, CP2102 USB)
- ESP32-CAM (AI Thinker, OV3660) + ESP32-CAM-MB USB adapter (only for uploading)
- 2x SG90 micro servos
- 5 V / 3 A power supply, DC barrel-jack-to-screw-terminal adapter
- Breadboard and jumper wires

## Wiring
All parts share one 5 V supply through the breadboard power rails.

| From | To |
|---|---|
| PSU + (screw terminal) | breadboard **+** rail |
| PSU − (screw terminal) | breadboard **−** rail |
| Servo 1 & 2 red | **+** rail |
| Servo 1 & 2 brown | **−** rail |
| Servo 1 orange (signal) | ESP32 **GPIO 18** (pan) |
| Servo 2 orange (signal) | ESP32 **GPIO 19** (tilt) |
| ESP32 **5V** pin | **+** rail (do not connect USB at the same time) |
| ESP32 **GND** | **−** rail (common ground) |
| ESP32-CAM **5V** | **+** rail |
| ESP32-CAM **GND** | **−** rail |

The servos are powered from the external supply, not from the ESP32, and all
grounds are connected together so the PWM signal has a common reference.

## Software
| Part | File |
|---|---|
| Servo ESP32 (web server + sliders, HTTP API) | `firmware/servo_web_control/servo_web_control.ino` |
| ESP32-CAM | Espressif *CameraWebServer* example – see `firmware/camera/README.md` |
| Face detection test | `face_test.py` |
| Face tracking | `face_follow.py` |

Servo control uses the ESP32 LEDC peripheral: 50 Hz PWM, 16-bit resolution,
0.5–2.5 ms pulse for 0–180°.

`face_follow.py` uses three threads (video reader, detection, servo sender) so
network requests never block the video loop.

## How to run
1. Flash `servo_web_control.ino` (set your Wi-Fi name/password) and note its IP.
2. Flash the CameraWebServer example on the ESP32-CAM and note its IP.
3. Install the Python packages:
   ```
   pip install -r requirements.txt
   ```
4. Set `CAM_IP` and `SERVO_IP` at the top of `face_follow.py`, then run:
   ```
   python face_follow.py
   ```
   Press `q` to quit.

You can also control the servos manually from a phone at `http://<SERVO_IP>/`.

## Status / next steps
- [x] Servo control over Wi-Fi (web sliders + HTTP API)
- [x] Live video from ESP32-CAM, powered from the shared 5 V rail
- [x] Real-time face detection (OpenCV YuNet)
- [x] Servos follow the face position (open-loop mapping)
- [ ] Mechanical pan/tilt mount with the camera on the servos
- [ ] Closed-loop tracking (keep the face in the image centre)
- [ ] Automatic Wi-Fi reconnect on the servo ESP32

## Credits
- Face detection model: [YuNet](https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet) from OpenCV Zoo (MIT License).
- Camera firmware: CameraWebServer example from the [Espressif Arduino-ESP32](https://github.com/espressif/arduino-esp32) core.
