# ESP32-CAM firmware

The camera runs the official **CameraWebServer** example that ships with the
Espressif ESP32 Arduino core (no custom code needed).

1. Arduino IDE → **File → Examples → ESP32 → Camera → CameraWebServer**
2. In `board_config.h` enable only `#define CAMERA_MODEL_AI_THINKER`
3. In `CameraWebServer.ino` set your Wi-Fi name and password
4. Board: **AI Thinker ESP32-CAM**, Partition Scheme: **Huge APP (3MB No OTA)**
5. Upload using the ESP32-CAM-MB USB adapter, then open the Serial Monitor (115200)
   and press **RST** to see the camera's IP address

Endpoints used by the Python scripts:
- `http://<CAM_IP>:81/stream` – MJPEG video stream
- `http://<CAM_IP>/capture` – single JPEG frame

Tip: set the resolution to QVGA (320x240) from the camera web page for higher FPS.
