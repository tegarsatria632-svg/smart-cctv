import atexit
from datetime import datetime
from pathlib import Path
import socket
import threading
import time
import uuid

import cv2
from flask import Flask, Response, jsonify, render_template, request, send_from_directory
import numpy as np
from werkzeug.utils import secure_filename

from face_capture import FaceCaptureManager

try:
    from ultralytics import YOLO
except ImportError as exc:
    YOLO = None
    ULTRALYTICS_IMPORT_ERROR = str(exc)
else:
    ULTRALYTICS_IMPORT_ERROR = None


BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "best.pt"
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_STORED_UPLOADS = 40
DEFAULT_CONFIDENCE = 0.75
DEFAULT_CAPACITY_LIMIT = 10

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
app.config["TEMPLATES_AUTO_RELOAD"] = True
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0


def get_asset_version():
    css_path = BASE_DIR / "static" / "css" / "style.css"
    js_path = BASE_DIR / "static" / "js" / "main.js"
    mtimes = [
        int(p.stat().st_mtime)
        for p in (css_path, js_path)
        if p.exists()
    ]
    return max(mtimes) if mtimes else 1


@app.after_request
def disable_dev_cache(response):
    if request.path == "/" or request.path.startswith("/static/css/") or request.path.startswith("/static/js/"):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
    return response

model = None
model_error = None
person_class_ids = [0]
model_lock = threading.Lock()


def load_yolo_model():
    global model, model_error, person_class_ids

    if ULTRALYTICS_IMPORT_ERROR is not None:
        model_error = f"Paket ultralytics belum terpasang: {ULTRALYTICS_IMPORT_ERROR}"
        return

    if not MODEL_PATH.exists():
        model_error = (
            f"File model '{MODEL_PATH.name}' tidak ditemukan di folder root proyek "
            f"({BASE_DIR}). Letakkan file best.pt lalu jalankan ulang server."
        )
        return

    try:
        loaded = YOLO(str(MODEL_PATH))
        names = getattr(loaded, "names", None) or {}
        if isinstance(names, dict):
            matched = [
                int(cls_id)
                for cls_id, label in names.items()
                if str(label).strip().lower() == "person"
            ]
            if matched:
                person_class_ids = matched
            elif len(names) == 1:
                person_class_ids = [int(next(iter(names.keys())))]
        model = loaded
        model_error = None
    except Exception as exc:
        model = None
        model_error = f"Gagal memuat model '{MODEL_PATH.name}': {exc}"


def clamp_confidence(value, fallback=DEFAULT_CONFIDENCE):
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return fallback
    return round(max(0.10, min(0.90, parsed)), 2)


def clamp_capacity(value, fallback=DEFAULT_CAPACITY_LIMIT):
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        return fallback
    return max(1, min(1000, parsed))


def draw_detections_and_hud(
    frame,
    boxes,
    confidences,
    count,
    fps=None,
    capacity_limit=None,
    source_label=None,
    track_ids=None,
):
    annotated = frame.copy()
    height, width = annotated.shape[:2]

    box_color = (129, 185, 16)
    alert_color = (68, 68, 239)
    over_capacity = capacity_limit is not None and count > capacity_limit
    thickness = max(2, int(round(min(width, height) / 360)))
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = max(0.5, min(0.75, width / 1400.0))

    ids_iter = track_ids if track_ids is not None else [None] * len(boxes)

    for (x1, y1, x2, y2), score, tid in zip(boxes, confidences, ids_iter):
        p1 = (max(0, int(x1)), max(0, int(y1)))
        p2 = (min(width - 1, int(x2)), min(height - 1, int(y2)))
        cv2.rectangle(annotated, p1, p2, box_color, thickness)

        corner_len = max(8, min(18, (p2[0] - p1[0]) // 5, (p2[1] - p1[1]) // 5))
        c_thick = thickness + 1
        cv2.line(annotated, p1, (p1[0] + corner_len, p1[1]), (153, 211, 52), c_thick)
        cv2.line(annotated, p1, (p1[0], p1[1] + corner_len), (153, 211, 52), c_thick)
        cv2.line(annotated, (p2[0], p1[1]), (p2[0] - corner_len, p1[1]), (153, 211, 52), c_thick)
        cv2.line(annotated, (p2[0], p1[1]), (p2[0], p1[1] + corner_len), (153, 211, 52), c_thick)

        label = f"ID:{tid} person {score:.2f}" if tid is not None else f"person {score:.2f}"
        (tw, th), baseline = cv2.getTextSize(label, font, font_scale, 1)
        label_y1 = max(0, p1[1] - th - baseline - 6)
        label_y2 = label_y1 + th + baseline + 6
        label_x2 = min(width - 1, p1[0] + tw + 10)
        cv2.rectangle(annotated, (p1[0], label_y1), (label_x2, label_y2), (19, 23, 31), -1)
        cv2.rectangle(annotated, (p1[0], label_y1), (label_x2, label_y2), box_color, 1)
        cv2.putText(
            annotated,
            label,
            (p1[0] + 5, label_y2 - baseline - 2),
            font,
            font_scale,
            (244, 246, 250),
            1,
            cv2.LINE_AA,
        )

    # Top scrim keeps timestamp and telemetry legible over bright camera scenes.
    timestamp_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    hud_left = f"{source_label or 'CAM-01'}  |  {timestamp_text}"
    hud_scale = max(0.5, min(0.68, width / 1500.0))
    (lw, lh), l_base = cv2.getTextSize(hud_left, font, hud_scale, 1)

    overlay = annotated.copy()
    cv2.rectangle(overlay, (12, 12), (min(width - 12, 28 + lw), 26 + lh + l_base), (11, 13, 17), -1)

    hud_right = f"COUNT: {count}"
    if fps is not None:
        hud_right = f"COUNT: {count}  |  FPS: {fps:.1f}"
    (rw, rh), r_base = cv2.getTextSize(hud_right, font, hud_scale, 1)
    rx1 = max(12, width - rw - 28)
    if rx1 > 34 + lw:
        right_bg = (29, 29, 127) if over_capacity else (11, 13, 17)
        cv2.rectangle(overlay, (rx1, 12), (width - 12, 26 + rh + r_base), right_bg, -1)

    cv2.addWeighted(overlay, 0.74, annotated, 0.26, 0, annotated)

    cv2.putText(
        annotated,
        hud_left,
        (20, 20 + lh),
        font,
        hud_scale,
        (244, 246, 250),
        1,
        cv2.LINE_AA,
    )

    if rx1 > 34 + lw:
        border_col = alert_color if over_capacity else box_color
        cv2.rectangle(annotated, (rx1, 12), (width - 12, 26 + rh + r_base), border_col, 1)
        cv2.putText(
            annotated,
            hud_right,
            (rx1 + 8, 20 + rh),
            font,
            hud_scale,
            (255, 255, 255),
            1,
            cv2.LINE_AA,
        )

    return annotated


def run_person_detection(frame, conf):
    if model is None:
        raise RuntimeError(model_error or "Model YOLOv8 belum tersedia.")

    with model_lock:
        results = model.predict(
            source=frame,
            conf=conf,
            classes=person_class_ids,
            verbose=False,
        )

    boxes_xyxy = []
    confidences = []
    if results and results[0].boxes is not None and len(results[0].boxes) > 0:
        raw_boxes = results[0].boxes.xyxy.cpu().numpy()
        raw_confs = results[0].boxes.conf.cpu().numpy()
        boxes_xyxy = raw_boxes.tolist()
        confidences = [float(c) for c in raw_confs.tolist()]

    return boxes_xyxy, confidences


def reset_yolo_tracker():
    if model is None:
        return
    with model_lock:
        predictor = getattr(model, "predictor", None)
        trackers = getattr(predictor, "trackers", None) if predictor is not None else None
        if trackers:
            for tracker in trackers:
                if hasattr(tracker, "reset"):
                    tracker.reset()


def run_person_tracking(frame, conf):
    if model is None:
        raise RuntimeError(model_error or "Model YOLOv8 belum tersedia.")

    with model_lock:
        results = model.track(
            source=frame,
            conf=conf,
            classes=person_class_ids,
            imgsz=512,
            persist=True,
            tracker="bytetrack.yaml",
            verbose=False,
        )

    boxes_xyxy = []
    confidences = []
    track_ids = []
    if results and results[0].boxes is not None and len(results[0].boxes) > 0:
        boxes_obj = results[0].boxes
        boxes_xyxy = boxes_obj.xyxy.cpu().numpy().tolist()
        confidences = [float(c) for c in boxes_obj.conf.cpu().numpy().tolist()]
        if boxes_obj.id is not None:
            track_ids = [int(i) for i in boxes_obj.id.cpu().numpy().tolist()]
        else:
            track_ids = [None] * len(boxes_xyxy)

    return boxes_xyxy, confidences, track_ids


def cleanup_old_uploads():
    files = sorted(
        (p for p in UPLOAD_DIR.iterdir() if p.is_file()),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for stale in files[MAX_STORED_UPLOADS:]:
        try:
            stale.unlink(missing_ok=True)
        except OSError:
            pass


class CameraManager:
    def __init__(self):
        self._lock = threading.Lock()
        self._frame_cond = threading.Condition(self._lock)
        self._thread = None
        self._stop_event = threading.Event()
        self._capture = None

        self._running = False
        self._browser_mode = False
        self._last_browser_tick = 0.0
        self._source = "0"
        self._source_label = "Kamera Depan"
        self._is_front_camera = True
        self._flip_front = True
        self._confidence = DEFAULT_CONFIDENCE
        self._capacity_limit = DEFAULT_CAPACITY_LIMIT
        self._current_count = 0
        self._peak_count = 0
        self._fps = 0.0
        self._last_error = None
        self._latest_jpeg = None
        self._frame_seq = 0

    def _parse_source(self, raw_source):
        cleaned = (raw_source or "0").strip()
        if not cleaned:
            cleaned = "0"

        if cleaned.isdigit():
            idx = int(cleaned)
            if idx == 0:
                label = "Kamera Depan"
            elif idx == 1:
                label = "Kamera Belakang"
            else:
                label = f"Kamera {idx}"
            return idx, label, "webcam"

        lower = cleaned.lower()
        if lower.startswith(("rtsp://", "http://", "https://")):
            return cleaned, "RTSP-LIVE", "stream"

        video_path = Path(cleaned)
        if not video_path.is_absolute():
            candidate = BASE_DIR / video_path
            if candidate.exists():
                video_path = candidate

        if not video_path.exists():
            raise FileNotFoundError(
                f"File video '{cleaned}' tidak ditemukan. Periksa kembali path file video."
            )
        return str(video_path), video_path.name[:22], "file"

    def _open_capture(self, parsed_source, source_kind):
        # Prefer DirectShow on Windows webcams so stopping releases the device cleanly.
        if source_kind == "webcam" and hasattr(cv2, "CAP_DSHOW"):
            cap = cv2.VideoCapture(parsed_source, cv2.CAP_DSHOW)
            if cap.isOpened():
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
                cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                return cap
            cap.release()

        cap = cv2.VideoCapture(parsed_source)
        if source_kind == "webcam" and cap.isOpened():
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        return cap

    def start(self, raw_source="0", confidence=None, capacity_limit=None):
        if model is None:
            return False, model_error or "Model best.pt belum dimuat."

        self.stop()

        try:
            parsed_source, label, source_kind = self._parse_source(raw_source)
        except FileNotFoundError as exc:
            with self._lock:
                self._last_error = str(exc)
            return False, str(exc)

        cap = self._open_capture(parsed_source, source_kind)
        if not cap or not cap.isOpened():
            if cap:
                cap.release()
            if source_kind == "webcam" and parsed_source == 1:
                err = (
                    "Kamera 1 (belakang/eksternal) tidak ditemukan oleh OpenCV. "
                    "Jika memakai kamera belakang perangkat, pilih 'Kamera Belakang Browser', "
                    "atau pastikan kamera eksternal terhubung."
                )
            elif source_kind == "webcam":
                err = (
                    f"Gagal membuka webcam (indeks {parsed_source}). Pastikan kamera "
                    "terhubung dan tidak sedang digunakan aplikasi lain."
                )
            elif source_kind == "stream":
                err = (
                    "Gagal terhubung ke stream RTSP/HTTP. Periksa URL, kredensial, "
                    "dan koneksi jaringan kamera."
                )
            else:
                err = "Gagal membuka file video. Pastikan format video didukung OpenCV (.mp4, .avi, .mkv)."
            with self._lock:
                self._last_error = err
            return False, err

        ok, first_frame = cap.read()
        if not ok or first_frame is None:
            cap.release()
            err = (
                "Kamera terbuka tetapi tidak mengirimkan frame video. "
                "Periksa izin kamera Windows atau pastikan kamera tidak dipakai aplikasi lain."
            )
            with self._lock:
                self._last_error = err
            return False, err

        with self._lock:
            self._source = str(raw_source or "0").strip() or "0"
            self._source_label = label
            self._is_front_camera = source_kind == "webcam" and parsed_source == 0
            self._browser_mode = False
            if confidence is not None:
                self._confidence = clamp_confidence(confidence, self._confidence)
            if capacity_limit is not None:
                self._capacity_limit = clamp_capacity(capacity_limit, self._capacity_limit)
            self._capture = cap
            self._running = True
            self._current_count = 0
            self._peak_count = 0
            self._fps = 0.0
            self._last_error = None
            self._latest_jpeg = None
            self._stop_event.clear()

        reset_yolo_tracker()
        face_capture_manager.reset_session_tracks()
        self._process_single_frame(first_frame, elapsed_sec=0.05)

        self._thread = threading.Thread(
            target=self._capture_loop,
            args=(source_kind,),
            daemon=True,
        )
        self._thread.start()
        return True, None

    def record_browser_frame(self, count, facing="environment", confidence=None, capacity_limit=None):
        now = time.perf_counter()
        with self._lock:
            if not self._browser_mode:
                self._peak_count = 0
                self._fps = 0.0
                self._last_browser_tick = now - 0.1

            elapsed = max(now - self._last_browser_tick, 1e-3)
            self._last_browser_tick = now
            instant_fps = 1.0 / elapsed
            self._fps = round(
                instant_fps if self._fps <= 0 else (0.7 * self._fps + 0.3 * instant_fps),
                1,
            )

            self._browser_mode = True
            self._running = True
            self._source = f"browser:{facing}"
            self._source_label = "Kamera Belakang" if facing == "environment" else "Kamera Depan"
            if confidence is not None:
                self._confidence = clamp_confidence(confidence, self._confidence)
            if capacity_limit is not None:
                self._capacity_limit = clamp_capacity(capacity_limit, self._capacity_limit)
            self._current_count = int(count)
            if self._current_count > self._peak_count:
                self._peak_count = self._current_count
            self._last_error = None

    def _process_single_frame(self, frame, elapsed_sec):
        fh, fw = frame.shape[:2]
        if fw > 960:
            scale = 960.0 / float(fw)
            frame = cv2.resize(frame, (960, max(1, int(round(fh * scale)))), interpolation=cv2.INTER_AREA)

        with self._lock:
            conf = self._confidence
            cap_limit = self._capacity_limit
            label = self._source_label
            prev_fps = self._fps
            should_flip = self._is_front_camera and self._flip_front

        if should_flip:
            frame = cv2.flip(frame, 1)

        boxes, confs, raw_track_ids = run_person_tracking(frame, conf)
        count = len(boxes)

        display_ids = face_capture_manager.resolve_person_ids(frame.shape[:2], boxes, raw_track_ids)
        tracked_candidates = [
            (tid, box)
            for box, tid, pid in zip(boxes, raw_track_ids, display_ids)
            if tid is not None and pid is None
        ]
        if tracked_candidates:
            face_capture_manager.enqueue_candidates(frame, tracked_candidates)

        instant_fps = 1.0 / max(elapsed_sec, 1e-3)
        smooth_fps = instant_fps if prev_fps <= 0 else (0.75 * prev_fps + 0.25 * instant_fps)

        annotated = draw_detections_and_hud(
            frame=frame,
            boxes=boxes,
            confidences=confs,
            count=count,
            fps=smooth_fps,
            capacity_limit=cap_limit,
            source_label=label,
            track_ids=display_ids,
        )
        encoded_ok, buffer = cv2.imencode(
            ".jpg",
            annotated,
            [int(cv2.IMWRITE_JPEG_QUALITY), 75, int(cv2.IMWRITE_JPEG_OPTIMIZE), 1],
        )
        if not encoded_ok:
            return

        with self._lock:
            self._current_count = count
            if count > self._peak_count:
                self._peak_count = count
            self._fps = round(smooth_fps, 1)
            self._latest_jpeg = buffer.tobytes()
            self._frame_seq += 1
            self._frame_cond.notify_all()

    def _capture_loop(self, source_kind):
        consecutive_failures = 0
        last_tick = time.perf_counter()

        while not self._stop_event.is_set():
            cap = self._capture
            if cap is None:
                break

            ok, frame = cap.read()
            if not ok or frame is None:
                if source_kind == "file":
                    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                    time.sleep(0.02)
                    continue
                consecutive_failures += 1
                if consecutive_failures >= 20:
                    with self._lock:
                        self._last_error = (
                            "Koneksi ke sumber kamera terputus. Tekan Mulai Kamera untuk menghubungkan ulang."
                        )
                    break
                time.sleep(0.05)
                continue

            consecutive_failures = 0
            now = time.perf_counter()
            elapsed = now - last_tick
            last_tick = now

            try:
                self._process_single_frame(frame, elapsed)
            except Exception as exc:
                with self._lock:
                    self._last_error = f"Kesalahan inferensi frame: {exc}"
                break

            # Brief yield keeps Flask API threads responsive under sustained CPU inference.
            time.sleep(0.015 if source_kind == "file" else 0.01)

        self._cleanup_resources()

    def _cleanup_resources(self):
        with self._lock:
            cap = self._capture
            self._capture = None
            self._running = False
            self._browser_mode = False
            self._current_count = 0
            self._fps = 0.0
            self._latest_jpeg = None
            self._frame_cond.notify_all()

        if cap is not None:
            try:
                cap.release()
            except Exception:
                pass

    def stop(self):
        self._stop_event.set()
        worker = self._thread
        if worker is not None and worker.is_alive() and worker is not threading.current_thread():
            worker.join(timeout=3.0)
        self._thread = None
        self._cleanup_resources()
        reset_yolo_tracker()
        face_capture_manager.reset_session_tracks()

    def update_config(self, confidence=None, capacity_limit=None, flip_front=None):
        with self._lock:
            if confidence is not None:
                self._confidence = clamp_confidence(confidence, self._confidence)
            if capacity_limit is not None:
                self._capacity_limit = clamp_capacity(capacity_limit, self._capacity_limit)
            if flip_front is not None:
                self._flip_front = bool(flip_front)

    def reset_peak(self):
        with self._lock:
            self._peak_count = self._current_count if self._running else 0

    def get_confidence(self):
        with self._lock:
            return self._confidence

    def get_stats(self):
        with self._lock:
            # Expire stale browser-camera state if client closed the tab without pressing Stop.
            if self._browser_mode and (time.perf_counter() - self._last_browser_tick) > 4.0:
                self._running = False
                self._browser_mode = False
                self._current_count = 0
                self._fps = 0.0

            is_live = self._running
            current = self._current_count if is_live else 0
            limit = self._capacity_limit
            face_summary = face_capture_manager.get_status_summary()
            return {
                "current_count": current,
                "peak_count": self._peak_count,
                "fps": self._fps if is_live else 0.0,
                "status": "LIVE" if is_live else "OFFLINE",
                "mode": "browser" if (is_live and self._browser_mode) else ("server" if is_live else "offline"),
                "source": self._source,
                "source_label": self._source_label,
                "confidence": self._confidence,
                "capacity_limit": limit,
                "crowd_alert": bool(is_live and current > limit),
                "auto_capture_enabled": face_summary["enabled"],
                "flip_front_camera": self._flip_front,
                "captured_faces_count": face_summary["total_unique"],
                "face_model_ready": face_summary["model_ready"],
                "face_model_error": face_summary["model_error"],
                "model_loaded": model is not None,
                "model_error": model_error,
                "last_error": self._last_error,
                "server_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }

    def generate_mjpeg(self):
        last_seq = -1
        while True:
            with self._lock:
                if not self._running or self._browser_mode:
                    break
                if self._frame_seq == last_seq:
                    self._frame_cond.wait(timeout=1.0)
                if not self._running or self._browser_mode:
                    break
                if self._latest_jpeg is None or self._frame_seq == last_seq:
                    continue
                frame_bytes = self._latest_jpeg
                last_seq = self._frame_seq

            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + frame_bytes + b"\r\n"
            )


face_capture_manager = FaceCaptureManager(BASE_DIR)
camera_manager = CameraManager()
atexit.register(camera_manager.stop)
atexit.register(face_capture_manager.shutdown)


def get_lan_ip():
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.connect(("8.8.8.8", 80))
        ip = sock.getsockname()[0]
        sock.close()
        return ip
    except OSError:
        return None


@app.route("/")
def index():
    return render_template(
        "index.html",
        initial_stats=camera_manager.get_stats(),
        asset_v=get_asset_version(),
    )


@app.route("/video_feed")
def video_feed():
    stats = camera_manager.get_stats()
    if stats["status"] != "LIVE" or stats["mode"] != "server":
        return Response("Kamera server sedang tidak aktif.", status=503, mimetype="text/plain")

    return Response(
        camera_manager.generate_mjpeg(),
        mimetype="multipart/x-mixed-replace; boundary=frame",
        headers={
            "Cache-Control": "no-store, no-cache, must-revalidate, max-age=0",
            "Pragma": "no-cache",
        },
    )


@app.route("/api/stats", methods=["GET"])
def api_stats():
    return jsonify(camera_manager.get_stats())


@app.route("/api/camera/start", methods=["POST"])
def api_camera_start():
    payload = request.get_json(silent=True) or {}
    source = payload.get("source", "0")
    confidence = payload.get("confidence")
    capacity_limit = payload.get("capacity_limit")

    ok, err = camera_manager.start(
        raw_source=source,
        confidence=confidence,
        capacity_limit=capacity_limit,
    )
    if not ok:
        status_code = 500 if model is None else 400
        return jsonify({"ok": False, "error": err, "stats": camera_manager.get_stats()}), status_code

    return jsonify({"ok": True, "stats": camera_manager.get_stats()})


@app.route("/api/camera/stop", methods=["POST"])
def api_camera_stop():
    camera_manager.stop()
    return jsonify({"ok": True, "stats": camera_manager.get_stats()})


@app.route("/api/detect-frame", methods=["POST"])
def api_detect_frame():
    if model is None:
        return jsonify({"ok": False, "error": model_error or "Model best.pt belum dimuat."}), 500

    uploaded = request.files.get("frame")
    if uploaded is None:
        return jsonify({"ok": False, "error": "Frame kamera tidak diterima."}), 400

    raw_bytes = uploaded.read()
    if not raw_bytes:
        return jsonify({"ok": False, "error": "Data frame kosong."}), 400

    frame = cv2.imdecode(np.frombuffer(raw_bytes, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        return jsonify({"ok": False, "error": "Frame tidak dapat didekode."}), 400

    conf = clamp_confidence(
        request.form.get("confidence"),
        fallback=camera_manager.get_confidence(),
    )
    capacity_limit = request.form.get("capacity_limit")
    facing = request.form.get("facing", "environment")
    if facing not in ("environment", "user"):
        facing = "environment"

    try:
        boxes, confs, raw_track_ids = run_person_tracking(frame, conf)
    except Exception as exc:
        return jsonify({"ok": False, "error": f"Gagal mendeteksi frame: {exc}"}), 500

    display_ids = face_capture_manager.resolve_person_ids(frame.shape[:2], boxes, raw_track_ids)
    tracked_candidates = [
        (tid, box)
        for box, tid, pid in zip(boxes, raw_track_ids, display_ids)
        if tid is not None and pid is None
    ]
    if tracked_candidates:
        face_capture_manager.enqueue_candidates(frame, tracked_candidates)

    height, width = frame.shape[:2]
    detections = [
        {
            "x1": round(box[0], 1),
            "y1": round(box[1], 1),
            "x2": round(box[2], 1),
            "y2": round(box[3], 1),
            "conf": round(score, 3),
            "track_id": pid,
        }
        for box, score, pid in zip(boxes, confs, display_ids)
    ]

    camera_manager.record_browser_frame(
        count=len(detections),
        facing=facing,
        confidence=conf,
        capacity_limit=capacity_limit,
    )

    return jsonify(
        {
            "ok": True,
            "width": width,
            "height": height,
            "count": len(detections),
            "detections": detections,
            "stats": camera_manager.get_stats(),
        }
    )


@app.route("/api/config", methods=["POST"])
def api_config():
    payload = request.get_json(silent=True) or {}
    camera_manager.update_config(
        confidence=payload.get("confidence"),
        capacity_limit=payload.get("capacity_limit"),
        flip_front=payload.get("flip_front_camera"),
    )
    return jsonify({"ok": True, "stats": camera_manager.get_stats()})


@app.route("/api/stats/reset-peak", methods=["POST"])
def api_reset_peak():
    camera_manager.reset_peak()
    return jsonify({"ok": True, "stats": camera_manager.get_stats()})


@app.route("/api/captured_faces", methods=["GET"])
def api_get_captured_faces():
    summary = face_capture_manager.get_status_summary()
    return jsonify(
        {
            "ok": True,
            "enabled": summary["enabled"],
            "total_unique": summary["total_unique"],
            "model_ready": summary["model_ready"],
            "model_error": summary["model_error"],
            "faces": face_capture_manager.list_faces(),
        }
    )


@app.route("/api/toggle_capture", methods=["POST"])
def api_toggle_capture():
    payload = request.get_json(silent=True) or {}
    if "enabled" in payload:
        enabled = face_capture_manager.set_enabled(bool(payload["enabled"]))
    else:
        enabled = face_capture_manager.set_enabled(not face_capture_manager.is_enabled())
    summary = face_capture_manager.get_status_summary()
    return jsonify(
        {
            "ok": True,
            "enabled": enabled,
            "total_unique": summary["total_unique"],
            "stats": camera_manager.get_stats(),
        }
    )


@app.route("/api/captured_faces", methods=["DELETE"])
def api_clear_captured_faces():
    face_capture_manager.clear_all()
    return jsonify(
        {
            "ok": True,
            "total_unique": 0,
            "faces": [],
            "stats": camera_manager.get_stats(),
        }
    )


@app.route("/api/captured_faces/<face_id>", methods=["DELETE"])
def api_delete_captured_face(face_id):
    deleted = face_capture_manager.delete_face(face_id)
    if not deleted:
        return jsonify({"ok": False, "error": "Data wajah tidak ditemukan."}), 404
    summary = face_capture_manager.get_status_summary()
    return jsonify(
        {
            "ok": True,
            "deleted_id": face_id,
            "total_unique": summary["total_unique"],
            "stats": camera_manager.get_stats(),
        }
    )


@app.route("/api/captured_faces/<face_id>/download", methods=["GET"])
def api_download_captured_face(face_id):
    target = face_capture_manager.get_face_file(face_id)
    if target is None:
        return jsonify({"ok": False, "error": "File foto wajah tidak ditemukan."}), 404
    return send_from_directory(target.parent, target.name, as_attachment=True)


@app.route("/api/detect-image", methods=["POST"])
def api_detect_image():
    if model is None:
        return jsonify({"ok": False, "error": model_error or "Model best.pt belum dimuat."}), 500

    uploaded = request.files.get("image")
    if uploaded is None or not uploaded.filename:
        return jsonify({"ok": False, "error": "Pilih file gambar (.jpg, .jpeg, atau .png) terlebih dahulu."}), 400

    ext = Path(uploaded.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify(
            {"ok": False, "error": "Format file tidak didukung. Gunakan gambar JPG, JPEG, atau PNG."}
        ), 400

    raw_bytes = uploaded.read()
    if not raw_bytes:
        return jsonify({"ok": False, "error": "File gambar kosong atau rusak."}), 400

    np_buffer = np.frombuffer(raw_bytes, np.uint8)
    image = cv2.imdecode(np_buffer, cv2.IMREAD_COLOR)
    if image is None:
        return jsonify({"ok": False, "error": "Gambar tidak dapat dibaca. Pastikan file valid."}), 400

    conf = clamp_confidence(
        request.form.get("confidence"),
        fallback=camera_manager.get_confidence(),
    )
    camera_manager.update_config(confidence=conf)

    start_time = time.perf_counter()
    try:
        boxes, confs = run_person_detection(image, conf)
    except Exception as exc:
        return jsonify({"ok": False, "error": f"Gagal memproses gambar: {exc}"}), 500
    inference_ms = round((time.perf_counter() - start_time) * 1000, 1)

    total_count = len(boxes)
    avg_confidence = round((sum(confs) / total_count) * 100, 1) if total_count > 0 else 0.0

    annotated = draw_detections_and_hud(
        frame=image,
        boxes=boxes,
        confidences=confs,
        count=total_count,
        fps=None,
        capacity_limit=None,
        source_label="IMG-SCAN",
    )

    ah, aw = annotated.shape[:2]
    if max(ah, aw) > 1280:
        u_scale = 1280.0 / float(max(ah, aw))
        annotated = cv2.resize(
            annotated,
            (max(1, int(round(aw * u_scale))), max(1, int(round(ah * u_scale)))),
            interpolation=cv2.INTER_AREA,
        )

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_filename = f"deteksi_{stamp}_{uuid.uuid4().hex[:8]}.jpg"
    out_path = UPLOAD_DIR / out_filename
    if not cv2.imwrite(
        str(out_path),
        annotated,
        [int(cv2.IMWRITE_JPEG_QUALITY), 82, int(cv2.IMWRITE_JPEG_OPTIMIZE), 1],
    ):
        return jsonify({"ok": False, "error": "Gagal menyimpan gambar hasil deteksi."}), 500

    cleanup_old_uploads()
    height, width = annotated.shape[:2]

    return jsonify(
        {
            "ok": True,
            "total_count": total_count,
            "avg_confidence": avg_confidence,
            "confidence_threshold": conf,
            "inference_ms": inference_ms,
            "width": width,
            "height": height,
            "filename": out_filename,
            "image_url": f"/static/uploads/{out_filename}",
            "download_url": f"/api/download/{out_filename}",
        }
    )


@app.route("/api/download/<path:filename>", methods=["GET"])
def api_download(filename):
    safe_name = secure_filename(filename)
    target = UPLOAD_DIR / safe_name
    if not safe_name or not target.exists():
        return jsonify({"ok": False, "error": "File hasil deteksi tidak ditemukan."}), 404
    return send_from_directory(UPLOAD_DIR, safe_name, as_attachment=True)


@app.errorhandler(413)
def handle_large_upload(_error):
    return jsonify({"ok": False, "error": "Ukuran file terlalu besar. Maksimal 16 MB."}), 413


load_yolo_model()


if __name__ == "__main__":
    print(f"[INFO] Folder upload: {UPLOAD_DIR}")
    if model is not None:
        print(f"[INFO] Model '{MODEL_PATH.name}' berhasil dimuat (kelas person ID: {person_class_ids}).")
    else:
        print(f"[WARNING] {model_error}")
    print("[INFO] Server lokal : http://127.0.0.1:5000")
    lan_ip = get_lan_ip()
    if lan_ip:
        print(f"[INFO] Jaringan LAN : http://{lan_ip}:5000")
    app.run(host="0.0.0.0", port=5000, debug=False, threaded=True)
