"""Generate IoT_Python_Documentation.docx describing the full pipeline."""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "IoT_Python_Documentation.docx"

# Full Arduino source files (pasted by the user).
APP_HTTPD_SRC = (ROOT / "_arduino_src" / "app_httpd.cpp").read_text()
CAMERA_INDEX_SRC = (ROOT / "_arduino_src" / "camera_index_excerpt.h").read_text()

doc = Document()

# ---------- styles ----------
styles = doc.styles
normal = styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)


def H1(text):
    p = doc.add_heading(text, level=1)
    return p


def H2(text):
    p = doc.add_heading(text, level=2)
    return p


def H3(text):
    p = doc.add_heading(text, level=3)
    return p


def P(text, bold=False, italic=False):
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.bold = bold
    run.italic = italic
    return p


def BULLET(text):
    p = doc.add_paragraph(style="List Bullet")
    p.add_run(text)
    return p


def NUM(text):
    p = doc.add_paragraph(style="List Number")
    p.add_run(text)
    return p


def CODE(text, language=""):
    """Render a code block as a monospaced, shaded paragraph."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.15)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.name = "Consolas"
    run.font.size = Pt(9)
    return p


def INLINE(text):
    """Inline monospace style — used inside paragraphs."""
    return text


# ============================================================
# COVER
# ============================================================
title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = title.add_run("IoT Object Detection Pipeline")
r.bold = True
r.font.size = Pt(26)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = subtitle.add_run("ESP32-S3 Camera + YOLO Inference + MQTT + Streamlit Dashboard")
r.italic = True
r.font.size = Pt(13)

doc.add_paragraph()
meta = doc.add_paragraph()
meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
meta.add_run(
    "Technical Documentation\n"
    "Project: IoT_Python-master\n"
).italic = True

doc.add_page_break()

# ============================================================
# 1. SYSTEM OVERVIEW
# ============================================================
H1("1. System Overview")

P(
    "This project is a complete end-to-end IoT object-detection pipeline. "
    "It is composed of three independent processes that communicate over the "
    "network. Together they capture images from a Wi-Fi camera, run real-time "
    "object detection on those images, broadcast the detected class names over "
    "MQTT, and visualise the live counts in a browser dashboard."
)

H2("1.1 High-Level Architecture")

CODE(
    "  ┌──────────────┐    HTTP     ┌─────────────────┐    MQTT    ┌──────────────────┐    MQTT    ┌──────────────┐\n"
    "  │ ESP32-S3 CAM │  ────────▶  │ main.py (YOLO)  │  ───────▶  │  HiveMQ Broker   │  ───────▶  │ app.py (UI)  │\n"
    "  │ /capture     │   JPEG      │ inference loop  │  publish   │ broker.hivemq    │  subscribe │ Streamlit    │\n"
    "  └──────────────┘             └─────────────────┘            └──────────────────┘            └──────────────┘"
)

P(
    "The three actors are deliberately decoupled. The camera does not know "
    "anything about YOLO; the inference script does not know anything about the "
    "dashboard; the dashboard does not know anything about the camera. They are "
    "all bound together by two well-defined contracts: an HTTP endpoint that "
    "returns a JPEG, and an MQTT topic that carries a JSON payload of detected "
    "class names."
)

H2("1.2 Components and Responsibilities")

BULLET(
    "ESP32-S3-EYE camera module — runs the firmware in cameraWebServer.ino "
    "and app_httpd.cpp. Hosts a web server that serves single JPEG snapshots "
    "(/capture), an MJPEG stream (/stream), and a configuration UI (/)."
)
BULLET(
    "main.py — Python script running on a host machine. Polls the camera over "
    "HTTP, runs YOLO object detection on each frame, and publishes the list of "
    "detected class names to an MQTT topic."
)
BULLET(
    "app.py — Streamlit dashboard. Subscribes to the same MQTT topic, "
    "aggregates detection counts, and renders a live bar chart and table."
)
BULLET(
    "broker.hivemq.com — public MQTT broker. Acts as the message bus between "
    "the publisher (main.py) and the subscriber (app.py). No authentication."
)

H2("1.3 Data Contracts")

P("Two contracts are shared across the system:", bold=True)

P("HTTP contract (camera ↔ inference):", bold=True)
BULLET("Method: GET")
BULLET("URL: http://<camera-ip>/capture")
BULLET("Response: image/jpeg (raw JPEG bytes from the OV-series sensor)")

P("MQTT contract (inference ↔ dashboard):", bold=True)
BULLET("Broker: broker.hivemq.com:1883")
BULLET("Topic: esp32/camera/yolo")
BULLET('Payload (JSON): {"detections": [{"class_name": "person"}, {"class_name": "bottle"}]}')

doc.add_page_break()

# ============================================================
# 2. END-TO-END FLOW
# ============================================================
H1("2. End-to-End Flow")

P(
    "The following timeline describes what happens from the moment all three "
    "components are running, for a single round-trip detection cycle."
)

NUM(
    "The ESP32-S3 boots, joins the configured Wi-Fi network, initialises the "
    "OV-series camera sensor, and starts two HTTP servers (one on port 80 for "
    "control + capture, one on port 81 for live MJPEG streaming)."
)
NUM(
    "main.py loads the YOLO model weights (YOLO26x.pt) and connects to the "
    "MQTT broker. It then enters an infinite loop."
)
NUM(
    "Each iteration of that loop, main.py issues an HTTP GET to "
    "http://192.168.142.97/capture. The board's capture_handler grabs the "
    "latest frame from the camera ring buffer, sets the appropriate headers, "
    "and returns the JPEG bytes."
)
NUM(
    "main.py decodes the JPEG into an OpenCV image, runs YOLO inference with "
    "a confidence threshold of 0.5, and extracts the class name of every "
    "detected bounding box."
)
NUM(
    "main.py wraps the class names in a JSON envelope and publishes the "
    "envelope to the topic esp32/camera/yolo."
)
NUM(
    "The HiveMQ broker fans the message out to every subscriber. app.py, "
    "running its MQTT client on a background daemon thread, receives the "
    "message in its on_message callback."
)
NUM(
    "on_message decodes the JSON, appends each label to a global "
    "detection_log list, and increments the matching counters in a "
    "collections.Counter."
)
NUM(
    "Every two seconds the Streamlit UI loop redraws the dashboard, showing "
    "the cumulative count per class as a bar chart and table, plus the last "
    "20 raw labels seen."
)

P(
    "Steps 3 through 8 repeat indefinitely, producing a near-real-time "
    "stocktake view of whatever the camera can see."
)

doc.add_page_break()

# ============================================================
# 3. FIRMWARE — cameraWebServer.ino
# ============================================================
H1("3. Firmware: cameraWebServer.ino")

P(
    "This is the Arduino sketch that runs on the ESP32-S3 board. It is the "
    "entry point of the firmware: setup() runs once at boot, and loop() runs "
    "forever afterwards. Its responsibilities are board configuration, camera "
    "initialisation, Wi-Fi connection, and starting the web server."
)

H2("3.1 Source Code")

INO_SRC = """\
#include "esp_camera.h"
#include <WiFi.h>

#define CAMERA_MODEL_ESP32S3_EYE  // Has PSRAM
#include "camera_pins.h"

#define lightsensorPin 42  // Pin number for light sensor input
#define ledPin         41  // Pin number for led output

// Wi-Fi credentials
const char *ssid     = "Faculty 123";
const char *password = "112233445566";

int lightSensorVal = 0;  // current ambient light reading (0-1)

void startCameraServer();
void setupLedFlash(int pin);

void setup() {
  pinMode(lightsensorPin, INPUT);
  pinMode(ledPin, OUTPUT);

  Serial.begin(115200);
  Serial.setDebugOutput(true);
  Serial.println();

  camera_config_t config;
  config.ledc_channel  = LEDC_CHANNEL_0;
  config.ledc_timer    = LEDC_TIMER_0;
  config.pin_d0        = Y2_GPIO_NUM;
  config.pin_d1        = Y3_GPIO_NUM;
  config.pin_d2        = Y4_GPIO_NUM;
  config.pin_d3        = Y5_GPIO_NUM;
  config.pin_d4        = Y6_GPIO_NUM;
  config.pin_d5        = Y7_GPIO_NUM;
  config.pin_d6        = Y8_GPIO_NUM;
  config.pin_d7        = Y9_GPIO_NUM;
  config.pin_xclk      = XCLK_GPIO_NUM;
  config.pin_pclk      = PCLK_GPIO_NUM;
  config.pin_vsync     = VSYNC_GPIO_NUM;
  config.pin_href      = HREF_GPIO_NUM;
  config.pin_sccb_sda  = SIOD_GPIO_NUM;
  config.pin_sccb_scl  = SIOC_GPIO_NUM;
  config.pin_pwdn      = PWDN_GPIO_NUM;
  config.pin_reset     = RESET_GPIO_NUM;
  config.xclk_freq_hz  = 20000000;
  config.frame_size    = FRAMESIZE_UXGA;
  config.pixel_format  = PIXFORMAT_JPEG;
  config.grab_mode     = CAMERA_GRAB_WHEN_EMPTY;
  config.fb_location   = CAMERA_FB_IN_PSRAM;
  config.jpeg_quality  = 12;
  config.fb_count      = 1;

  if (config.pixel_format == PIXFORMAT_JPEG) {
    if (psramFound()) {
      config.jpeg_quality = 10;
      config.fb_count     = 2;
      config.grab_mode    = CAMERA_GRAB_LATEST;
    } else {
      config.frame_size  = FRAMESIZE_SVGA;
      config.fb_location = CAMERA_FB_IN_DRAM;
    }
  } else {
    config.frame_size = FRAMESIZE_240X240;
#if CONFIG_IDF_TARGET_ESP32S3
    config.fb_count = 2;
#endif
  }

  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed with error 0x%x", err);
    return;
  }

  sensor_t *s = esp_camera_sensor_get();
  if (s->id.PID == OV3660_PID) {
    s->set_vflip(s, 1);
    s->set_brightness(s, 1);
    s->set_saturation(s, -2);
  }
  if (config.pixel_format == PIXFORMAT_JPEG) {
    s->set_framesize(s, FRAMESIZE_QVGA);
  }

#if defined(CAMERA_MODEL_ESP32S3_EYE)
  s->set_vflip(s, 1);
#endif

#if defined(LED_GPIO_NUM)
  setupLedFlash(LED_GPIO_NUM);
#endif

  WiFi.begin(ssid, password);
  WiFi.setSleep(false);
  Serial.print("WiFi connecting");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println("");
  Serial.println("WiFi connected");

  startCameraServer();

  Serial.print("Camera Ready! Use 'http://");
  Serial.print(WiFi.localIP());
  Serial.println("' to connect");
}

void loop() {
  lightSensorVal = digitalRead(lightsensorPin);

  if (digitalRead(lightSensorVal) == 0)
    digitalWrite(ledPin, HIGH);
  else
    digitalWrite(ledPin, LOW);

  delay(1000);
}
"""

CODE(INO_SRC)

H2("3.2 Detailed Explanation")

H3("3.2.1 Includes and board selection")

P(
    "esp_camera.h provides the high-level camera API. WiFi.h is the standard "
    "Arduino-ESP32 networking library. The CAMERA_MODEL_ESP32S3_EYE macro is "
    "consumed by camera_pins.h, which conditionally exposes the correct GPIO "
    "macro names (Y2_GPIO_NUM, XCLK_GPIO_NUM, SIOD_GPIO_NUM, etc.) for the "
    "specific board variant. The ESP32 camera ecosystem ships with a single "
    "camera_pins.h file containing pin maps for around 15 different boards; "
    "the #define selects which pin map is active."
)

H3("3.2.2 Auxiliary I/O")

P(
    "GPIO 42 is wired to a digital light sensor and GPIO 41 drives an LED. "
    "These are entirely independent of the camera and are used by loop() to "
    "switch the LED on when ambient light is low. Note that there is a bug in "
    "the original code: digitalRead(lightSensorVal) reads the pin whose "
    "*number* equals the sensor value, not the sensor pin itself. The intended "
    "expression is simply lightSensorVal == 0."
)

H3("3.2.3 Wi-Fi credentials")

P(
    "ssid and password are hard-coded as string literals. This is acceptable "
    "for a lab/demo environment but is a security concern for production: any "
    "copy of the source contains the credentials in plaintext."
)

H3("3.2.4 Camera configuration struct")

P(
    "camera_config_t collects every parameter the camera driver needs in one "
    "struct. The pin assignments tell the driver which physical GPIOs are "
    "wired to the sensor's data, clock, sync, and SCCB (I2C) lines. The "
    "remaining fields are runtime parameters:"
)

BULLET("xclk_freq_hz = 20 MHz — the master clock the ESP32 generates to drive the sensor.")
BULLET("frame_size = FRAMESIZE_UXGA (1600×1200) — the maximum resolution available.")
BULLET("pixel_format = PIXFORMAT_JPEG — frames come out already JPEG-compressed by the sensor's built-in encoder, dramatically reducing memory and bandwidth.")
BULLET("grab_mode = CAMERA_GRAB_WHEN_EMPTY — the driver fills a buffer only when one is empty (initial setting).")
BULLET("fb_location = CAMERA_FB_IN_PSRAM — frame buffers live in external PSRAM. UXGA JPEGs cannot fit in the ESP32's internal SRAM.")
BULLET("jpeg_quality = 12 — initial quality (lower number = higher quality).")
BULLET("fb_count = 1 — initial number of frame buffers in the ring.")

H3("3.2.5 PSRAM-aware configuration")

P(
    "If PSRAM is detected at runtime, the firmware enables higher quality "
    "(jpeg_quality = 10), allocates two frame buffers, and switches to "
    "CAMERA_GRAB_LATEST. Two buffers allow the sensor to fill one buffer while "
    "the HTTP server is still transmitting the other, which prevents stalls. "
    "GRAB_LATEST guarantees that whoever requests a frame always gets the "
    "newest one rather than a queued, stale frame — critical for an inference "
    "pipeline. Without PSRAM, the firmware falls back to SVGA in DRAM."
)

H3("3.2.6 Camera initialisation")

P(
    "esp_camera_init(&config) brings the sensor up. After that, "
    "esp_camera_sensor_get() returns a sensor_t pointer that exposes per-"
    "sensor tuning functions. The code applies model-specific corrections — "
    "OV3660 ships with the image vertically flipped and somewhat over-"
    "saturated, and the ESP32-S3-EYE module also needs vflip — and drops the "
    "live framesize down to QVGA so the initial stream comes up at a high "
    "frame rate."
)

H3("3.2.7 Wi-Fi connection")

P(
    "WiFi.begin() is non-blocking, so the firmware busy-waits on "
    "WiFi.status() printing dots to the serial console until association "
    "succeeds. WiFi.setSleep(false) disables modem sleep, which keeps "
    "round-trip latency low at the cost of higher idle power consumption — "
    "an appropriate trade-off for a permanently powered device serving a "
    "real-time HTTP API."
)

H3("3.2.8 Starting the web server")

P(
    "startCameraServer() (defined in app_httpd.cpp, covered next) creates two "
    "HTTP server instances and registers all the URI handlers. The IP that "
    "WiFi.localIP() prints is the address that main.py later hits — it is "
    "currently 192.168.142.97 in this deployment."
)

H3("3.2.9 The runtime loop")

P(
    "All HTTP traffic is handled by FreeRTOS tasks spawned by httpd_start(); "
    "the Arduino loop() is therefore free to do other work. In this firmware "
    "loop() polls the light sensor every second and drives the LED. The "
    "current implementation has the digitalRead(digitalRead(...)) bug "
    "described above, but the architectural intent is clear: turn on the LED "
    "when ambient light drops, so the camera can still see at night."
)

doc.add_page_break()

# ============================================================
# 4. FIRMWARE — app_httpd.cpp
# ============================================================
H1("4. Firmware: app_httpd.cpp")

P(
    "This file implements every HTTP endpoint the camera exposes. It builds on "
    "Espressif's esp_http_server component and the camera driver. Two separate "
    "HTTP server instances are started: one on port 80 for control and "
    "single-frame capture, and one on port 81 dedicated to live MJPEG "
    "streaming (so a long-lived stream connection cannot block other requests)."
)

H2("4.1 Server Architecture")

P("Two servers are started, each with its own URI table:", bold=True)
BULLET("camera_httpd on port 80 — handles /, /status, /control, /capture, /bmp, /xclk, /reg, /greg, /pll, /resolution.")
BULLET("stream_httpd on port 81 — handles /stream only.")

P(
    "The split exists because /stream uses multipart/x-mixed-replace, a "
    "long-lived response that streams frame after frame indefinitely. If it "
    "shared the same server instance as the other endpoints, it would block "
    "them. Splitting also lets each server have its own internal worker queue."
)

H2("4.2 Key Endpoints")

H3("4.2.1 GET /capture — single JPEG snapshot")

P(
    "This is the endpoint that main.py calls in production. The handler:"
)

NUM("Optionally turns the LED illuminator on, waits 150 ms, grabs a frame, then turns the LED off.")
NUM("Calls esp_camera_fb_get() to retrieve a camera_fb_t pointer holding the JPEG bytes, length, format, dimensions, and a microsecond timestamp.")
NUM("Sets headers: Content-Type: image/jpeg, Content-Disposition: inline; filename=capture.jpg, Access-Control-Allow-Origin: * (so browsers can fetch cross-origin), and X-Timestamp.")
NUM("If the frame is already JPEG (it is), writes fb->buf directly to the response. Otherwise re-encodes to JPEG quality 80 in chunks via frame2jpg_cb.")
NUM("Calls esp_camera_fb_return(fb) — failing to return the buffer would deadlock the next request.")

H2("4.5 Full Source Code: app_httpd.cpp")

P(
    "The complete source of app_httpd.cpp follows. It implements all the HTTP "
    "endpoints described above, plus helpers for query-string parsing, "
    "running-average frame-time computation, and LED illuminator control."
)

CODE(APP_HTTPD_SRC)

H3("4.2.2 GET /stream — live MJPEG video")

P(
    "Sends a single response with Content-Type: multipart/x-mixed-replace; "
    "boundary=123456789000000000000987654321 and then enters an infinite loop "
    "that, for each frame, sends a boundary line, a per-part Content-Type and "
    "Content-Length header, and the JPEG bytes. Browsers display this in an "
    "<img> tag as a continuously updating video. Frame time is fed through "
    "ra_filter_run (a 20-sample running-average filter) so the firmware can "
    "log average FPS."
)

H3("4.2.3 GET /control?var=<name>&val=<n> — runtime camera tuning")

P(
    "Parses the var and val query parameters, then a long if/else chain "
    "dispatches to the correct sensor_t setter. Supported variables include:"
)

BULLET("framesize, quality, contrast, brightness, saturation")
BULLET("gainceiling, agc, agc_gain, aec, aec_value, aec2, ae_level")
BULLET("awb, awb_gain, wb_mode")
BULLET("hmirror, vflip, dcw, bpc, wpc, raw_gma, lenc")
BULLET("special_effect, colorbar, led_intensity")

P(
    "This is the back-end for every slider, checkbox, and dropdown on the "
    "embedded web UI. Sliders changed in the browser take effect immediately "
    "for subsequent /capture and /stream requests, which means a user can "
    "tune image quality on the fly while YOLO is running on the other end of "
    "the pipeline."
)

H3("4.2.4 GET /status — current settings as JSON")

P(
    "Reads every status field from the sensor and assembles a single JSON "
    "blob. For OV5640/OV3660/OV2640 sensors it also dumps a curated set of "
    "raw sensor registers. The web UI fetches /status on load to populate "
    "every control with the current value."
)

H3("4.2.5 GET /bmp — single BMP snapshot")

P(
    "Identical to /capture but converts the JPEG to a BMP via frame2bmp() "
    "first. Useful for clients that cannot decode JPEG."
)

H3("4.2.6 GET / — embedded web UI")

P(
    "Serves a single gzipped HTML page from camera_index.h. The exact page "
    "depends on the sensor PID (OV2640, OV3660, or OV5640) so each sensor "
    "gets controls tuned to its capabilities. The response is sent with "
    "Content-Encoding: gzip so the browser decompresses it on the fly."
)

H3("4.2.7 Low-level diagnostic endpoints")

BULLET("GET /xclk?xclk=<MHz> — change the master clock frequency.")
BULLET("GET /reg?reg=<addr>&mask=<m>&val=<v> — write a raw sensor register.")
BULLET("GET /greg?reg=<addr>&mask=<m> — read a raw sensor register.")
BULLET("GET /pll?... — reconfigure the sensor PLL.")
BULLET("GET /resolution?... — set a custom windowing/scaling/binning region.")

P(
    "These are escape hatches for advanced sensor tuning that is not exposed "
    "through /control. They are not used by main.py or the standard UI."
)

H2("4.3 Concurrency and Resource Management")

BULLET(
    "esp_camera_fb_get / esp_camera_fb_return must always be paired. Every "
    "handler does this defensively."
)
BULLET(
    "isStreaming is a single bool that says \"we are currently inside the "
    "streaming loop.\" enable_led() reads it to clamp brightness, and "
    "cmd_handler reads it so changing led_intensity mid-stream takes effect "
    "immediately."
)
BULLET(
    "ra_filter is a fixed-size circular buffer used for rolling-average "
    "frame-time computation. It only affects log output; it does not gate "
    "any behaviour."
)

H2("4.4 startCameraServer()")

P(
    "Builds an httpd_uri_t descriptor for each route, calls httpd_start() "
    "with the default config (port 80), registers every URI on the resulting "
    "handle, then increments the port and starts the second server (port 81) "
    "for /stream only. ra_filter is initialised with sample_size = 20."
)

doc.add_page_break()

# ============================================================
# 5. FIRMWARE — camera_index.h
# ============================================================
H1("5. Firmware: camera_index.h")

P(
    "This header file contains three byte arrays — index_ov2640_html_gz, "
    "index_ov3660_html_gz, and index_ov5640_html_gz — that hold the gzipped "
    "bytes of three pre-built HTML pages, one per supported camera sensor. "
    "Each array begins with the standard gzip magic header (0x1F, 0x8B, 0x08, "
    "0x08, ...) and is several thousand bytes long."
)

P(
    "index_handler in app_httpd.cpp inspects the sensor's PID and selects "
    "the matching array, then sends it as the HTTP response body with the "
    "Content-Encoding: gzip header so the browser decompresses it on the fly. "
    "This is how a self-contained single-page web UI ships embedded inside "
    "the firmware binary, without needing an SD card or a filesystem."
)

P(
    "The build process is: write index.html separately, gzip it, run a tool "
    "(typically a Python or shell script) to convert the resulting bytes into "
    "a C array, and paste that array into camera_index.h."
)

P(
    "The three sensor-specific variants exist because OV2640, OV3660, and "
    "OV5640 expose different sets of controls and registers. Shipping a "
    "tailored UI for each is simpler than building one runtime-adaptive UI."
)

H2("5.1 Source Excerpt: camera_index.h")

P(
    "The full file is approximately 6.5 KB per array (three arrays, ~20 KB "
    "total) of raw gzipped bytes. The excerpt below shows the header and the "
    "first portion of the OV2640 array. The remainder of the file follows the "
    "same pattern: continued bytes for index_ov2640_html_gz, then equivalent "
    "definitions for index_ov3660_html_gz and index_ov5640_html_gz.",
    italic=True,
)

CODE(CAMERA_INDEX_SRC)

doc.add_page_break()

# ============================================================
# 6. main.py
# ============================================================
H1("6. main.py — YOLO Inference and MQTT Publisher")

P(
    "This is the host-side script that drives the inference pipeline. It "
    "polls the camera, runs YOLO, and publishes the results to MQTT."
)

H2("6.1 Source Code")

main_py_src = (ROOT / "main.py").read_text()
CODE(main_py_src)

H2("6.2 Detailed Explanation")

H3("6.2.1 Imports")

BULLET("ultralytics.YOLO — the inference engine. Loads .pt weights and runs predictions.")
BULLET("cv2 (OpenCV) — used to decode JPEG bytes into a NumPy ndarray.")
BULLET("numpy — provides the uint8 buffer type cv2 expects.")
BULLET("requests — issues the HTTP GET to the camera's /capture endpoint.")
BULLET("paho.mqtt.client — the MQTT client library.")
BULLET("json — encodes the detection payload.")
BULLET("time — for sleeping after errors.")

H3("6.2.2 MQTT configuration")

P(
    "MQTT_BROKER points to broker.hivemq.com, a free public broker that "
    "requires no authentication. MQTT_PORT is the standard MQTT TCP port "
    "1883. MQTT_TOPIC is esp32/camera/yolo. These three constants must match "
    "exactly between main.py and app.py for the messages to flow."
)

H3("6.2.3 Loading the YOLO model")

P(
    "model = YOLO(\"YOLO26x.pt\") loads pre-trained YOLO weights from disk. "
    "The .pt file is approximately 118 MB. model.names is a dictionary "
    "mapping class IDs (integers) to class names (strings) such as 'person', "
    "'bicycle', 'bottle', etc. This dictionary is baked into the weights and "
    "depends on the dataset YOLO was trained on (typically COCO's 80 classes)."
)

H3("6.2.4 MQTT client setup")

P(
    "An mqtt.Client() is instantiated and connect() is called with a 60-"
    "second keepalive. The client.loop_start() pattern is intentionally not "
    "used here. For QoS 0 publishes (the default), simply calling publish() "
    "and letting the underlying socket handle the write is enough. The "
    "trade-off is that there is no automatic reconnect handling — if the "
    "TCP connection drops, subsequent publishes will fail silently."
)

H3("6.2.5 The main loop")

P(
    "while 1: runs forever. Each iteration:"
)

NUM(
    "Issues requests.get(..., timeout=5) to fetch a single JPEG snapshot "
    "from the camera. The 5-second timeout prevents a hung Wi-Fi link from "
    "stalling the loop indefinitely."
)
NUM(
    "Decodes the JPEG into a BGR NumPy array using "
    "np.frombuffer(response.content, np.uint8) followed by "
    "cv2.imdecode(...). If the decode fails (returns None), the iteration "
    "logs a warning, sleeps 0.5 s, and continues."
)
NUM(
    "Calls model.predict(source=image, conf=0.5, verbose=False). conf=0.5 "
    "filters out low-confidence detections; verbose=False suppresses the "
    "default per-frame stdout spam."
)
NUM(
    "Iterates over results[0].boxes, extracts the class ID with int(box.cls[0]), "
    "looks up the class name in model.names, and appends a small dict "
    "{\"class_name\": <name>} to the detections list. Note that bounding box "
    "coordinates and confidence scores are intentionally discarded — only "
    "the labels travel over MQTT."
)
NUM(
    "JSON-encodes the payload and publishes it to the MQTT topic. Logs the "
    "payload to stdout for live monitoring."
)

H3("6.2.6 Error handling")

BULLET(
    "requests.RequestException — covers timeouts, DNS failures, refused "
    "connections, etc. Logs and sleeps 1 s before retrying."
)
BULLET(
    "Generic Exception — catch-all for everything else (malformed JPEG, "
    "YOLO errors, MQTT errors). Logs and sleeps 1 s."
)

P(
    "The loop never exits. Errors slow it down briefly and it retries. This "
    "is appropriate for a long-running edge service."
)

doc.add_page_break()

# ============================================================
# 7. app.py
# ============================================================
H1("7. app.py — Streamlit Dashboard and MQTT Subscriber")

P(
    "This script is the visualisation front-end. It runs as a Streamlit web "
    "app and subscribes to the same MQTT topic that main.py publishes to."
)

H2("7.1 Source Code")

app_py_src = (ROOT / "app.py").read_text()
CODE(app_py_src)

H2("7.2 Detailed Explanation")

H3("7.2.1 Imports")

BULLET("streamlit — the dashboard framework.")
BULLET("paho.mqtt.client — the MQTT client (same library as main.py).")
BULLET("json — to decode incoming payloads.")
BULLET("pandas — to convert the Counter into a DataFrame for charting.")
BULLET("collections.Counter — accumulates per-class counts.")
BULLET("threading — runs the MQTT loop on a daemon thread.")

H3("7.2.2 Shared state")

P(
    "Two module-level globals are mutated by the MQTT thread and read by the "
    "Streamlit thread:"
)

BULLET(
    "detection_log — a flat list of every label ever seen. Used to show the "
    "most recent 20."
)
BULLET(
    "counts — a collections.Counter aggregating total occurrences per class."
)

P(
    "There is no explicit lock. CPython's GIL makes list.extend and "
    "Counter.update individually atomic for these specific operations, and "
    "a stale read between the two updates is acceptable for a dashboard. "
    "If the code grew (for example to support multi-process Streamlit), "
    "explicit synchronisation would be needed."
)

H3("7.2.3 MQTT callbacks")

P(
    "on_connect subscribes to MQTT_TOPIC as soon as the broker handshake "
    "completes. on_message decodes the JSON payload, extracts the list of "
    "class_name strings, and appends them to detection_log while updating "
    "counts in one go."
)

H3("7.2.4 Background thread")

P(
    "start_mqtt() builds a fresh MQTT client, wires the callbacks, connects, "
    "and calls client.loop_forever(), which blocks. It is launched on a "
    "daemon thread so it dies with the main process. Streamlit owns the "
    "main thread, so the MQTT listener has to live elsewhere — running it "
    "in the foreground would prevent the UI from rendering."
)

H3("7.2.5 Streamlit UI loop")

NUM("st.title and st.markdown render the page header and a status line.")
NUM("placeholder = st.empty() reserves a slot whose contents can be replaced atomically.")
NUM("while True: redraws the placeholder every 2 seconds. The loop is what makes the dashboard live; without it Streamlit would render once and freeze.")
NUM("Inside each redraw: if counts has data, build a pandas DataFrame from it, sort by Count descending, render a bar chart in column 1 and a dataframe in column 2. Otherwise show an info banner. Always render the last 20 raw labels at the bottom.")
NUM("time.sleep(2) at the end of each iteration paces the refresh rate.")

H3("7.2.6 How the threads cooperate")

P(
    "The MQTT thread continuously appends to detection_log and increments "
    "counts. The Streamlit main thread reads them every 2 seconds and "
    "renders. Because the rendering is read-only and the writes are atomic "
    "at the level of individual operations, the worst case is a one-frame "
    "render delay — perfectly acceptable for a dashboard."
)

doc.add_page_break()

# ============================================================
# 8. requirements.txt
# ============================================================
H1("8. requirements.txt — Python Dependencies")

req_src = (ROOT / "requirements.txt").read_text()
CODE(req_src)

P("Each dependency:", bold=True)
BULLET("streamlit — dashboard framework, used by app.py.")
BULLET("paho-mqtt — MQTT client library, used by both app.py and main.py.")
BULLET("pandas — DataFrame construction for the bar chart in app.py.")
BULLET("numpy — image buffer type, transitively used everywhere.")
BULLET("requests — HTTP client used by main.py to fetch /capture.")
BULLET("ultralytics — YOLO model loader and inference runner.")

P(
    "Note that opencv-python (cv2) is missing from this file but is required "
    "by main.py. ultralytics installs it transitively, so it works in "
    "practice, but listing it explicitly would be cleaner."
)

doc.add_page_break()

# ============================================================
# 9. END-TO-END TIMELINE
# ============================================================
H1("9. End-to-End Timeline of a Single Detection")

P(
    "This section traces a single object detection event from camera sensor "
    "to dashboard pixel."
)

NUM(
    "T+0 ms — main.py executes requests.get(\"http://192.168.142.97/capture\", "
    "timeout=5). A TCP connection is opened to the ESP32-S3."
)
NUM(
    "T+~5 ms — esp_http_server on the board accepts the request, parses the "
    "URL, dispatches to capture_handler."
)
NUM(
    "T+~5 ms — capture_handler calls esp_camera_fb_get(). Because grab_mode "
    "is CAMERA_GRAB_LATEST, the call returns immediately with the most "
    "recent frame."
)
NUM(
    "T+~10 ms — capture_handler writes the response headers and the JPEG "
    "bytes to the TCP socket."
)
NUM(
    "T+~50 ms — Wi-Fi transmission completes; main.py's requests.get "
    "returns response.content."
)
NUM(
    "T+~55 ms — cv2.imdecode turns the bytes into a NumPy ndarray."
)
NUM(
    "T+~150–500 ms — model.predict runs YOLO inference. Latency depends "
    "heavily on whether the host has GPU/CPU and the model size."
)
NUM(
    "T+~510 ms — main.py builds the JSON payload and calls "
    "mqtt_client.publish(MQTT_TOPIC, payload). The TCP write to broker.hivemq.com "
    "is asynchronous."
)
NUM(
    "T+~600 ms — HiveMQ receives and fans out the message to all subscribers."
)
NUM(
    "T+~650 ms — app.py's MQTT thread receives the message in on_message. "
    "detection_log and counts are updated."
)
NUM(
    "T+up to 2000 ms — Streamlit's UI loop wakes up after time.sleep(2) "
    "and redraws the placeholder. The user sees the new counts."
)

P(
    "End-to-end latency is dominated by YOLO inference time and the 2-second "
    "Streamlit refresh interval. Reducing the sleep to 0.5 s would tighten "
    "responsiveness at the cost of more redraws."
)

doc.add_page_break()

# ============================================================
# 10. NOTES, LIMITATIONS, IMPROVEMENTS
# ============================================================
H1("10. Notes, Limitations, and Suggested Improvements")

H2("10.1 Security")

BULLET(
    "Wi-Fi credentials are hard-coded in cameraWebServer.ino. Anyone who "
    "obtains the source has the credentials. Move them to a non-committed "
    "secrets file or use Wi-Fi provisioning."
)
BULLET(
    "MQTT uses broker.hivemq.com, a public broker with no authentication. "
    "Anyone who knows the topic can read or spoof messages. For production, "
    "switch to an authenticated broker (Mosquitto with username/password, "
    "or HiveMQ Cloud with TLS)."
)
BULLET(
    "All ESP32 HTTP endpoints are unauthenticated and CORS-open. Anyone on "
    "the same LAN can fetch frames or change settings."
)

H2("10.2 Reliability")

BULLET(
    "main.py's MQTT client never calls loop_start() and does not handle "
    "reconnects. If the TCP link drops, publishes will silently fail until "
    "the script is restarted."
)
BULLET(
    "The camera IP (192.168.142.97) is hard-coded in main.py. If the router "
    "issues a different DHCP lease, the script breaks. Either reserve a "
    "static lease or implement mDNS discovery."
)
BULLET(
    "loop() in cameraWebServer.ino contains a digitalRead(digitalRead(...)) "
    "bug that prevents the LED from tracking ambient light correctly."
)

H2("10.3 Performance")

BULLET(
    "JPEG quality 10 is aggressive and may hurt YOLO accuracy on small or "
    "distant objects. Try 6–8 (lower number = higher quality)."
)
BULLET(
    "Streamlit polls every 2 seconds. Reduce to 0.5 s for a snappier feel."
)
BULLET(
    "Bounding boxes and confidence scores are discarded by main.py. "
    "Forwarding them would let the dashboard render an annotated frame."
)

H2("10.4 Code Quality")

BULLET(
    "Filename casing mismatch: main.py loads YOLO26x.pt but the file on "
    "disk is yolo26x.pt. Works on case-insensitive APFS, breaks on Linux."
)
BULLET(
    "opencv-python is used but not listed in requirements.txt. It is "
    "installed transitively via ultralytics, but listing it explicitly "
    "is cleaner."
)
BULLET(
    "app.py mutates module-level globals from a background thread. Works "
    "on CPython but is fragile. Wrap in a small thread-safe class."
)

doc.add_page_break()

# ============================================================
# 11. APPENDIX — FILE TREE
# ============================================================
H1("Appendix A. File Tree")

CODE(
    "IoT_Python-master/\n"
    "├── app.py                     # Streamlit dashboard + MQTT subscriber\n"
    "├── main.py                    # YOLO inference + MQTT publisher\n"
    "├── requirements.txt           # Python dependencies\n"
    "├── yolo26x.pt                 # YOLO weights (~118 MB)\n"
    "├── yolov8s.pt                 # alternative YOLO weights (~22 MB)\n"
    "├── yolo.log                   # runtime log file\n"
    "├── cameraWebServer.ino        # ESP32 entry-point sketch\n"
    "├── app_httpd.cpp              # ESP32 HTTP server with all endpoints\n"
    "├── camera_index.h             # gzipped HTML pages embedded as byte arrays\n"
    "├── camera_pins.h              # GPIO pin maps for every supported board\n"
    "└── .venv/                     # Python virtual environment\n"
)

H1("Appendix B. Glossary")

BULLET("MQTT — lightweight pub/sub messaging protocol over TCP, designed for IoT.")
BULLET("MJPEG — a video format that is just a sequence of independent JPEG frames.")
BULLET("PSRAM — pseudo-static RAM, an external memory chip on ESP32 modules used for large frame buffers.")
BULLET("FreeRTOS — the real-time OS that runs on the ESP32; httpd_start() spawns FreeRTOS tasks.")
BULLET("SCCB — the I2C-like protocol OmniVision sensors use for register configuration.")
BULLET("YOLO — \"You Only Look Once,\" a family of real-time object detection models.")
BULLET("Ultralytics — the company that maintains the modern PyTorch implementation of YOLO (v5/v8/v11).")
BULLET("Streamlit — a Python framework for building data-app UIs without writing HTML/JS.")

# ---------- save ----------
doc.save(OUT)
print(f"Wrote {OUT}")
