// ESP32 pan/tilt servo controller with a small web interface.
// Open http://<ESP32_IP>/ to move the servos with sliders,
// or send GET /set?s=<1|2>&a=<0-180> (used by face_follow.py).

#include <WiFi.h>
#include <WebServer.h>

const char* WIFI_NAME = "YOUR_WIFI_NAME";
const char* WIFI_PASS = "YOUR_WIFI_PASSWORD";

const int SERVO1_PIN = 18;   // pan  (left/right)
const int SERVO2_PIN = 19;   // tilt (up/down)

WebServer server(80);

// Convert an angle (0-180) to a servo pulse (0.5-2.5 ms) on a 50 Hz, 16-bit PWM channel
void setAngle(int pin, int angle) {
  int pulse_us = 500 + angle * 2000 / 180;
  int duty = (long)pulse_us * 65536 / 20000;
  ledcWrite(pin, duty);
}

const char PAGE[] = R"rawliteral(
<!DOCTYPE html><html><head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
 body{font-family:sans-serif;text-align:center;padding:20px}
 input{width:90%}
</style></head><body>
<h2>Robot Head</h2>
<p>Pan: <span id="v1">90</span></p>
<input type="range" min="0" max="180" value="90" oninput="send(1,this.value)">
<p>Tilt: <span id="v2">90</span></p>
<input type="range" min="0" max="180" value="90" oninput="send(2,this.value)">
<script>
function send(s,a){
  document.getElementById('v'+s).innerText=a;
  fetch('/set?s='+s+'&a='+a);
}
</script></body></html>
)rawliteral";

void handleRoot() {
  server.send(200, "text/html", PAGE);
}

void handleSet() {
  int s = server.arg("s").toInt();
  int a = constrain(server.arg("a").toInt(), 0, 180);
  if (s == 1) setAngle(SERVO1_PIN, a);
  if (s == 2) setAngle(SERVO2_PIN, a);
  server.send(200, "text/plain", "OK");
}

void setup() {
  Serial.begin(115200);
  ledcAttach(SERVO1_PIN, 50, 16);
  ledcAttach(SERVO2_PIN, 50, 16);
  setAngle(SERVO1_PIN, 90);
  setAngle(SERVO2_PIN, 90);

  WiFi.begin(WIFI_NAME, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.print("Open in browser: http://");
  Serial.println(WiFi.localIP());

  server.on("/", handleRoot);
  server.on("/set", handleSet);
  server.begin();
}

void loop() {
  server.handleClient();
}
