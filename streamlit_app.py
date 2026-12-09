import base64
from datetime import datetime
import importlib
from pathlib import Path
import threading
import time

import cv2
import numpy as np
import streamlit as st
from ultralytics import YOLO

import face_capture
import streamlit_ui

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "best.pt"
DEFAULT_CONFIDENCE = 0.75
COMPONENT_KEY = "smart_cctv_ui"

_ui_mtime = (BASE_DIR / "streamlit_ui.py").stat().st_mtime_ns
if getattr(streamlit_ui, "_LOADED_MTIME", None) != _ui_mtime:
    streamlit_ui = importlib.reload(streamlit_ui)
    streamlit_ui._LOADED_MTIME = _ui_mtime

st.set_page_config(
    page_title="SmartCCTV Counter",
    page_icon=":material/videocam:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

_SMART_CCTV_UI = st.components.v2.component(
    "smart_cctv_counter_ui",
    html=streamlit_ui.DASHBOARD_HTML,
    css=streamlit_ui.DASHBOARD_CSS,
    js=streamlit_ui.DASHBOARD_JS,
    isolate_styles=True,
)


@st.cache_resource(max_entries=1)
def load_model_bundle() -> tuple[YOLO | None, list[int], threading.Lock, str | None]:
    lock = threading.Lock()
    if not MODEL_PATH.exists():
        return None, [0], lock, "File model deteksi tidak ditemukan di folder root proyek."

    try:
        loaded = YOLO(str(MODEL_PATH))
        person_ids = [0]
        names = getattr(loaded, "names", None) or {}
        if isinstance(names, dict):
            matched = [
                int(cls_id)
                for cls_id, label in names.items()
                if str(label).strip().lower() == "person"
            ]
            if matched:
                person_ids = matched
            elif len(names) == 1:
                person_ids = [int(next(iter(names.keys())))]
        return loaded, person_ids, lock, None
    except Exception as exc:
        return None, [0], lock, f"Gagal memuat model deteksi: {exc}"


@st.cache_resource(max_entries=1)
def load_face_manager(module_mtime: int):
    reloaded_mod = importlib.reload(face_capture)
    return reloaded_mod.FaceCaptureManager(BASE_DIR)


def clamp_confidence(value, fallback: float = DEFAULT_CONFIDENCE) -> float:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return fallback
    return round(max(0.10, min(0.90, parsed)), 2)


def decode_data_url(data_url: str) -> np.ndarray | None:
    if not isinstance(data_url, str) or "," not in data_url:
        return None
    try:
        b64_part = data_url.split(",", 1)[1]
        raw = base64.b64decode(b64_part)
        return cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    except Exception:
        return None


def detect_persons(
    frame_bgr: np.ndarray,
    model: YOLO,
    person_ids: list[int],
    model_lock: threading.Lock,
    conf: float,
) -> tuple[list[list[float]], list[float]]:
    with model_lock:
        results = model.predict(
            source=frame_bgr,
            conf=conf,
            classes=person_ids,
            verbose=False,
        )

    boxes_xyxy: list[list[float]] = []
    confidences: list[float] = []
    if results and results[0].boxes is not None and len(results[0].boxes) > 0:
        boxes_xyxy = results[0].boxes.xyxy.cpu().numpy().tolist()
        confidences = [float(c) for c in results[0].boxes.conf.cpu().numpy().tolist()]
    return boxes_xyxy, confidences


def reset_yolo_tracker(model: YOLO | None, model_lock: threading.Lock) -> None:
    if model is None:
        return
    with model_lock:
        predictor = getattr(model, "predictor", None)
        trackers = getattr(predictor, "trackers", None) if predictor is not None else None
        if trackers:
            for tracker in trackers:
                if hasattr(tracker, "reset"):
                    tracker.reset()


def track_persons(
    frame_bgr: np.ndarray,
    model: YOLO,
    person_ids: list[int],
    model_lock: threading.Lock,
    conf: float,
) -> tuple[list[list[float]], list[float], list[int | None]]:
    with model_lock:
        results = model.track(
            source=frame_bgr,
            conf=conf,
            classes=person_ids,
            imgsz=480,
            persist=True,
            tracker="bytetrack.yaml",
            verbose=False,
        )

    boxes_xyxy: list[list[float]] = []
    confidences: list[float] = []
    track_ids: list[int | None] = []
    if results and results[0].boxes is not None and len(results[0].boxes) > 0:
        boxes_obj = results[0].boxes
        boxes_xyxy = boxes_obj.xyxy.cpu().numpy().tolist()
        confidences = [float(c) for c in boxes_obj.conf.cpu().numpy().tolist()]
        if boxes_obj.id is not None:
            track_ids = [int(i) for i in boxes_obj.id.cpu().numpy().tolist()]
        else:
            track_ids = [None] * len(boxes_xyxy)
    return boxes_xyxy, confidences, track_ids


def serialize_captured_faces(manager) -> list[dict]:
    items = manager.list_faces()
    b64_cache: dict[str, str] = st.session_state.setdefault("face_b64_cache", {})
    active_ids = {item["id"] for item in items}
    for stale_id in list(b64_cache.keys()):
        if stale_id not in active_ids:
            b64_cache.pop(stale_id, None)

    payload: list[dict] = []
    for item in items:
        fid = item["id"]
        data_url = b64_cache.get(fid)
        if data_url is None:
            file_path = manager.get_face_file(fid)
            if file_path is None:
                continue
            try:
                encoded = base64.b64encode(file_path.read_bytes()).decode("ascii")
            except OSError:
                continue
            data_url = f"data:image/jpeg;base64,{encoded}"
            b64_cache[fid] = data_url

        payload.append(
            {
                "id": fid,
                "filename": item["filename"],
                "timestamp": item["timestamp"],
                "track_id": item["track_id"],
                "image_data_url": data_url,
            }
        )
    return payload


def draw_upload_overlay(
    frame_bgr: np.ndarray,
    boxes: list[list[float]],
    confidences: list[float],
    count: int,
) -> np.ndarray:
    annotated = frame_bgr.copy()
    height, width = annotated.shape[:2]

    box_color = (129, 185, 16)
    thickness = max(2, int(round(min(width, height) / 360)))
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = max(0.5, min(0.75, width / 1400.0))

    for (x1, y1, x2, y2), score in zip(boxes, confidences):
        p1 = (max(0, int(x1)), max(0, int(y1)))
        p2 = (min(width - 1, int(x2)), min(height - 1, int(y2)))
        cv2.rectangle(annotated, p1, p2, box_color, thickness)

        corner_len = max(8, min(18, (p2[0] - p1[0]) // 5, (p2[1] - p1[1]) // 5))
        c_thick = thickness + 1
        cv2.line(annotated, p1, (p1[0] + corner_len, p1[1]), (153, 211, 52), c_thick)
        cv2.line(annotated, p1, (p1[0], p1[1] + corner_len), (153, 211, 52), c_thick)
        cv2.line(annotated, (p2[0], p1[1]), (p2[0] - corner_len, p1[1]), (153, 211, 52), c_thick)
        cv2.line(annotated, (p2[0], p1[1]), (p2[0], p1[1] + corner_len), (153, 211, 52), c_thick)

        label = f"person {score:.2f}"
        (tw, th), baseline = cv2.getTextSize(label, font, font_scale, 1)
        ly1 = max(0, p1[1] - th - baseline - 6)
        ly2 = ly1 + th + baseline + 6
        lx2 = min(width - 1, p1[0] + tw + 10)
        cv2.rectangle(annotated, (p1[0], ly1), (lx2, ly2), (19, 23, 31), -1)
        cv2.rectangle(annotated, (p1[0], ly1), (lx2, ly2), box_color, 1)
        cv2.putText(
            annotated,
            label,
            (p1[0] + 5, ly2 - baseline - 2),
            font,
            font_scale,
            (244, 246, 250),
            1,
            cv2.LINE_AA,
        )

    timestamp_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    hud_left = f"IMG-SCAN  |  {timestamp_text}"
    hud_right = f"COUNT: {count}"
    hud_scale = max(0.5, min(0.68, width / 1500.0))
    (lw, lh), l_base = cv2.getTextSize(hud_left, font, hud_scale, 1)
    (rw, rh), r_base = cv2.getTextSize(hud_right, font, hud_scale, 1)

    overlay = annotated.copy()
    cv2.rectangle(overlay, (12, 12), (min(width - 12, 28 + lw), 26 + lh + l_base), (11, 13, 17), -1)
    rx1 = max(12, width - rw - 28)
    if rx1 > 34 + lw:
        cv2.rectangle(overlay, (rx1, 12), (width - 12, 26 + rh + r_base), (11, 13, 17), -1)
    cv2.addWeighted(overlay, 0.74, annotated, 0.26, 0, annotated)

    cv2.putText(annotated, hud_left, (20, 20 + lh), font, hud_scale, (244, 246, 250), 1, cv2.LINE_AA)
    if rx1 > 34 + lw:
        cv2.rectangle(annotated, (rx1, 12), (width - 12, 26 + rh + r_base), box_color, 1)
        cv2.putText(annotated, hud_right, (rx1 + 8, 20 + rh), font, hud_scale, (255, 255, 255), 1, cv2.LINE_AA)

    return annotated


def init_state() -> None:
    st.session_state.setdefault("peak_count", 0)
    st.session_state.setdefault("fps", 0.0)
    st.session_state.setdefault("last_tick", 0.0)
    st.session_state.setdefault("last_frame_res", None)
    st.session_state.setdefault("last_upload_res", None)
    st.session_state.setdefault("sent_faces_sig", None)
    st.session_state.setdefault("faces_version", 0)


init_state()
model, person_ids, model_lock, model_error = load_model_bundle()
_fc_mtime = (BASE_DIR / "face_capture.py").stat().st_mtime_ns
face_manager = load_face_manager(_fc_mtime)
if not hasattr(face_manager, "resolve_person_ids"):
    load_face_manager.clear()
    face_manager = load_face_manager(_fc_mtime + 1)


def handle_frame_req() -> None:
    comp = st.session_state.get(COMPONENT_KEY)
    req = getattr(comp, "frame_req", None) if comp is not None else None
    if not isinstance(req, dict):
        return

    req_id = req.get("id")
    if model is None:
        st.session_state["last_frame_res"] = {
            "id": req_id,
            "ok": False,
            "count": 0,
            "peak_count": st.session_state["peak_count"],
            "fps": 0.0,
            "detections": [],
        }
        return

    frame_bgr = decode_data_url(req.get("data_url", ""))
    if frame_bgr is None:
        st.session_state["last_frame_res"] = {
            "id": req_id,
            "ok": False,
            "count": 0,
            "peak_count": st.session_state["peak_count"],
            "fps": st.session_state["fps"],
            "detections": [],
        }
        return

    conf = clamp_confidence(req.get("confidence"), DEFAULT_CONFIDENCE)
    boxes, confs, raw_track_ids = track_persons(frame_bgr, model, person_ids, model_lock, conf)
    count = len(boxes)

    display_ids = face_manager.resolve_person_ids(frame_bgr.shape[:2], boxes, raw_track_ids)
    tracked_candidates = [
        (tid, box)
        for box, tid, pid in zip(boxes, raw_track_ids, display_ids)
        if tid is not None and pid is None
    ]
    if tracked_candidates:
        face_manager.enqueue_candidates(frame_bgr, tracked_candidates)

    now = time.perf_counter()
    prev_tick = st.session_state["last_tick"]
    elapsed = max(now - prev_tick, 1e-3) if prev_tick > 0 else 0.15
    st.session_state["last_tick"] = now
    instant_fps = 1.0 / elapsed
    prev_fps = st.session_state["fps"]
    smooth_fps = round(instant_fps if prev_fps <= 0 else (0.7 * prev_fps + 0.3 * instant_fps), 1)
    st.session_state["fps"] = smooth_fps

    if count > st.session_state["peak_count"]:
        st.session_state["peak_count"] = count

    height, width = frame_bgr.shape[:2]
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

    st.session_state["last_frame_res"] = {
        "id": req_id,
        "ok": True,
        "width": width,
        "height": height,
        "count": count,
        "peak_count": st.session_state["peak_count"],
        "fps": smooth_fps,
        "detections": detections,
    }


def handle_upload_req() -> None:
    comp = st.session_state.get(COMPONENT_KEY)
    req = getattr(comp, "upload_req", None) if comp is not None else None
    if not isinstance(req, dict):
        return

    req_id = req.get("id")
    if model is None:
        st.session_state["last_upload_res"] = {
            "id": req_id,
            "ok": False,
            "error": model_error or "Model deteksi belum siap.",
        }
        return

    image_bgr = decode_data_url(req.get("data_url", ""))
    if image_bgr is None:
        st.session_state["last_upload_res"] = {
            "id": req_id,
            "ok": False,
            "error": "Gambar tidak dapat dibaca. Pastikan file valid.",
        }
        return

    conf = clamp_confidence(req.get("confidence"), DEFAULT_CONFIDENCE)
    t0 = time.perf_counter()
    boxes, confs = detect_persons(image_bgr, model, person_ids, model_lock, conf)
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

    total_count = len(boxes)
    avg_conf = round((sum(confs) / total_count) * 100, 1) if total_count > 0 else 0.0
    annotated = draw_upload_overlay(image_bgr, boxes, confs, total_count)

    # Compress annotated upload neatly while preserving sharp boxes and text.
    ah, aw = annotated.shape[:2]
    if max(ah, aw) > 1280:
        u_scale = 1280.0 / float(max(ah, aw))
        annotated = cv2.resize(
            annotated,
            (max(1, int(round(aw * u_scale))), max(1, int(round(ah * u_scale)))),
            interpolation=cv2.INTER_AREA,
        )

    ok_enc, buf = cv2.imencode(
        ".jpg",
        annotated,
        [int(cv2.IMWRITE_JPEG_QUALITY), 82, int(cv2.IMWRITE_JPEG_OPTIMIZE), 1],
    )
    if not ok_enc:
        st.session_state["last_upload_res"] = {
            "id": req_id,
            "ok": False,
            "error": "Gagal membuat gambar hasil deteksi.",
        }
        return

    encoded = base64.b64encode(buf.tobytes()).decode("ascii")
    height, width = annotated.shape[:2]
    stem = Path(str(req.get("filename") or "gambar")).stem

    st.session_state["last_upload_res"] = {
        "id": req_id,
        "ok": True,
        "total_count": total_count,
        "avg_confidence": avg_conf,
        "inference_ms": elapsed_ms,
        "width": width,
        "height": height,
        "filename": f"deteksi_{stem}.jpg",
        "image_data_url": f"data:image/jpeg;base64,{encoded}",
    }


def handle_action_req() -> None:
    comp = st.session_state.get(COMPONENT_KEY)
    req = getattr(comp, "action_req", None) if comp is not None else None
    if not isinstance(req, dict):
        return

    action_type = req.get("type")
    if action_type == "stop":
        st.session_state["fps"] = 0.0
        st.session_state["last_tick"] = 0.0
        reset_yolo_tracker(model, model_lock)
        face_manager.reset_session_tracks()
    elif action_type == "reset_peak":
        st.session_state["peak_count"] = 0
    elif action_type == "toggle_capture":
        if "enabled" in req:
            face_manager.set_enabled(bool(req["enabled"]))
        else:
            face_manager.set_enabled(not face_manager.is_enabled())
    elif action_type == "delete_face":
        face_id = str(req.get("face_id") or "")
        if face_id:
            face_manager.delete_face(face_id)
            st.session_state["sent_faces_sig"] = None
    elif action_type == "clear_faces":
        face_manager.clear_all()
        st.session_state["sent_faces_sig"] = None
    elif action_type == "refresh_faces":
        st.session_state["sent_faces_sig"] = None


face_summary = face_manager.get_status_summary()
current_sig = tuple(item["id"] for item in face_manager.list_faces())
if st.session_state["sent_faces_sig"] != current_sig:
    st.session_state["sent_faces_sig"] = current_sig
    st.session_state["faces_version"] += 1
    captured_faces_payload = serialize_captured_faces(face_manager)
else:
    captured_faces_payload = None

_SMART_CCTV_UI(
    key=COMPONENT_KEY,
    width="stretch",
    data={
        "model_loaded": model is not None,
        "model_error": model_error,
        "auto_capture_enabled": face_summary["enabled"],
        "face_model_ready": face_summary["model_ready"],
        "face_model_error": face_summary["model_error"],
        "faces_version": st.session_state["faces_version"],
        "captured_faces": captured_faces_payload,
        "frame_res": st.session_state["last_frame_res"],
        "upload_res": st.session_state["last_upload_res"],
    },
    on_frame_req_change=handle_frame_req,
    on_upload_req_change=handle_upload_req,
    on_action_req_change=handle_action_req,
)
