from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
import threading
import time

import av
import cv2
import numpy as np
import streamlit as st
from streamlit_webrtc import WebRtcMode, webrtc_streamer
from ultralytics import YOLO

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "best.pt"
LIVE_CONFIDENCE = 0.75
DEFAULT_UPLOAD_CONFIDENCE = 0.75
DEFAULT_CAPACITY_LIMIT = 10

RTC_CONFIG = {
    "iceServers": [
        {"urls": ["stun:stun.l.google.com:19302"]},
        {"urls": ["stun:stun1.l.google.com:19302"]},
    ]
}

st.set_page_config(
    page_title="SmartCCTV Counter",
    page_icon=":material/videocam:",
    layout="wide",
    initial_sidebar_state="collapsed",
)


@dataclass
class LiveTelemetry:
    lock: threading.Lock = field(default_factory=threading.Lock)
    current_count: int = 0
    peak_count: int = 0
    fps: float = 0.0
    capacity_limit: int = DEFAULT_CAPACITY_LIMIT
    source_label: str = "Kamera"
    last_frame_time: float = 0.0
    last_tick: float = 0.0

    def update_frame(self, count: int, now: float) -> None:
        with self.lock:
            elapsed = max(now - self.last_tick, 1e-3) if self.last_tick > 0 else 0.05
            self.last_tick = now
            self.last_frame_time = now
            instant_fps = 1.0 / elapsed
            self.fps = round(
                instant_fps if self.fps <= 0 else (0.75 * self.fps + 0.25 * instant_fps),
                1,
            )
            self.current_count = count
            if count > self.peak_count:
                self.peak_count = count

    def set_config(self, capacity_limit: int, source_label: str) -> None:
        with self.lock:
            self.capacity_limit = max(1, int(capacity_limit))
            self.source_label = source_label

    def reset_peak(self) -> None:
        with self.lock:
            self.peak_count = self.current_count if self.is_live_unlocked() else 0

    def is_live_unlocked(self) -> bool:
        return self.last_frame_time > 0 and (time.perf_counter() - self.last_frame_time) < 3.0

    def snapshot(self) -> dict:
        with self.lock:
            is_live = self.is_live_unlocked()
            current = self.current_count if is_live else 0
            fps = self.fps if is_live else 0.0
            limit = self.capacity_limit
            return {
                "is_live": is_live,
                "status": "LIVE" if is_live else "OFFLINE",
                "current_count": current,
                "peak_count": self.peak_count,
                "fps": fps,
                "capacity_limit": limit,
                "crowd_alert": bool(is_live and current > limit),
                "source_label": self.source_label,
            }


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


def draw_cctv_overlay(
    frame_bgr: np.ndarray,
    boxes: list[list[float]],
    confidences: list[float],
    count: int,
    source_label: str,
    fps: float | None = None,
    capacity_limit: int | None = None,
) -> np.ndarray:
    annotated = frame_bgr.copy()
    height, width = annotated.shape[:2]

    box_color = (129, 185, 16)
    alert_color = (68, 68, 239)
    over_capacity = capacity_limit is not None and count > capacity_limit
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

    # Top scrim keeps timestamp and count legible over bright camera areas.
    timestamp_text = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    hud_left = f"{source_label}  |  {timestamp_text}"
    hud_scale = max(0.5, min(0.68, width / 1500.0))
    (lw, lh), l_base = cv2.getTextSize(hud_left, font, hud_scale, 1)

    overlay = annotated.copy()
    cv2.rectangle(overlay, (12, 12), (min(width - 12, 28 + lw), 26 + lh + l_base), (11, 13, 17), -1)

    hud_right = f"COUNT: {count}" if fps is None else f"COUNT: {count}  |  FPS: {fps:.1f}"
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


def init_session_state() -> None:
    if "telemetry" not in st.session_state:
        st.session_state.telemetry = LiveTelemetry()
    if "upload_result" not in st.session_state:
        st.session_state.upload_result = None


init_session_state()
model, person_ids, model_lock, model_error = load_model_bundle()
telemetry: LiveTelemetry = st.session_state.telemetry

header_left, header_right = st.columns([2, 1.3], vertical_alignment="center")
with header_left:
    st.title(":material/videocam: SmartCCTV Counter")
with header_right:
    active_mode = st.segmented_control(
        "Mode pemantauan",
        options=["Live CCTV", "Upload Gambar"],
        default="Live CCTV",
        label_visibility="collapsed",
        key="active_mode",
        width="stretch",
    )

if active_mode is None:
    active_mode = "Live CCTV"

if model_error:
    st.error(model_error, title="Deteksi tidak tersedia", icon=":material/error:")


@st.fragment(run_every=0.5)
def render_live_telemetry(tel: LiveTelemetry) -> None:
    snap = tel.snapshot()

    if snap["crowd_alert"]:
        st.error(
            f"{snap['current_count']} orang terdeteksi (melebihi batas {snap['capacity_limit']} orang).",
            title="Peringatan kerumunan",
            icon=":material/warning:",
        )

    with st.container(border=True):
        top_a, top_b = st.columns([1.4, 1], vertical_alignment="center")
        with top_a:
            st.subheader("Statistik live")
        with top_b:
            if snap["is_live"]:
                st.badge("LIVE", icon=":material/radio_button_checked:", color="red")
            else:
                st.badge("OFFLINE", icon=":material/videocam_off:", color="gray")

        status_label = (
            "Siaga"
            if not snap["is_live"]
            else ("Melebihi batas" if snap["crowd_alert"] else "Normal")
        )
        st.metric(
            label="Jumlah saat ini",
            value=str(snap["current_count"]),
            delta=f"{status_label} (batas {snap['capacity_limit']})",
            delta_color="inverse" if snap["crowd_alert"] else "off",
        )

        ratio = min(1.0, snap["current_count"] / max(1, snap["capacity_limit"]))
        st.progress(ratio, text=f"Kapasitas: {snap['current_count']} / {snap['capacity_limit']}")

        col_peak, col_fps = st.columns(2)
        with col_peak:
            st.metric(label="Maksimum", value=str(snap["peak_count"]))
        with col_fps:
            st.metric(label="FPS", value=f"{snap['fps']:.1f}")

        if st.button("Reset maksimum", key="reset_peak_btn", width="stretch", icon=":material/restart_alt:"):
            tel.reset_peak()
            st.rerun(scope="fragment")


if active_mode == "Live CCTV":
    col_monitor, col_rack = st.columns([2.1, 1], gap="medium", vertical_alignment="top")

    with col_rack:
        with st.container(border=True):
            st.subheader("Pengaturan")
            camera_direction = st.segmented_control(
                "Arah kamera",
                options=["Otomatis", "Kamera Belakang", "Kamera Depan"],
                default="Otomatis",
                key="camera_direction",
                width="stretch",
            )
            if camera_direction is None:
                camera_direction = "Otomatis"

            capacity_limit = st.number_input(
                "Batas kapasitas orang",
                min_value=1,
                max_value=1000,
                value=DEFAULT_CAPACITY_LIMIT,
                step=1,
                key="capacity_limit",
            )

            conf_left, conf_right = st.columns([1.6, 1], vertical_alignment="center")
            with conf_left:
                st.caption("Confidence threshold")
            with conf_right:
                st.badge(f"{LIVE_CONFIDENCE:.2f}", color="green")

        telemetry.set_config(int(capacity_limit), camera_direction)
        render_live_telemetry(telemetry)

    with col_monitor:
        with st.container(border=True):
            if camera_direction == "Kamera Belakang":
                stream_key = "smart-cctv-rear"
                video_constraints: bool | dict = {"facingMode": "environment"}
            elif camera_direction == "Kamera Depan":
                stream_key = "smart-cctv-front"
                video_constraints = {"facingMode": "user"}
            else:
                stream_key = "smart-cctv-auto"
                video_constraints = True

            def video_frame_callback(frame: av.VideoFrame) -> av.VideoFrame:
                img_bgr = frame.to_ndarray(format="bgr24")
                if model is None:
                    return frame

                # Cap frame width to 720px so CPU inference stays responsive on Streamlit Cloud.
                h, w = img_bgr.shape[:2]
                if w > 720:
                    scale = 720.0 / w
                    img_bgr = cv2.resize(img_bgr, (720, max(1, int(h * scale))), interpolation=cv2.INTER_AREA)

                boxes, confs = detect_persons(img_bgr, model, person_ids, model_lock, LIVE_CONFIDENCE)
                count = len(boxes)
                telemetry.update_frame(count, time.perf_counter())
                snap = telemetry.snapshot()

                annotated = draw_cctv_overlay(
                    frame_bgr=img_bgr,
                    boxes=boxes,
                    confidences=confs,
                    count=count,
                    source_label=snap["source_label"],
                    fps=snap["fps"],
                    capacity_limit=snap["capacity_limit"],
                )
                return av.VideoFrame.from_ndarray(annotated, format="bgr24")

            webrtc_streamer(
                key=stream_key,
                mode=WebRtcMode.SENDRECV,
                rtc_configuration=RTC_CONFIG,
                media_stream_constraints={
                    "video": video_constraints,
                    "audio": False,
                },
                video_html_attrs={
                    "autoPlay": True,
                    "controls": False,
                    "muted": True,
                    "playsInline": True,
                },
                video_frame_callback=video_frame_callback,
                async_processing=True,
                translations={
                    "start": "Mulai Kamera",
                    "stop": "Hentikan Kamera",
                    "select_device": "Pilih Perangkat Kamera",
                },
            )

else:
    col_form, col_result = st.columns([1, 1.8], gap="medium", vertical_alignment="top")

    with col_form:
        with st.container(border=True):
            st.subheader("Upload gambar")
            uploaded_file = st.file_uploader(
                "Pilih file gambar",
                type=["jpg", "jpeg", "png"],
                key="upload_image_file",
            )
            upload_conf = st.slider(
                "Confidence threshold",
                min_value=0.10,
                max_value=0.90,
                value=DEFAULT_UPLOAD_CONFIDENCE,
                step=0.05,
                key="upload_confidence_slider",
            )
            run_detect = st.button(
                "Deteksi manusia",
                type="primary",
                width="stretch",
                disabled=(uploaded_file is None or model is None),
                icon=":material/person_search:",
                key="run_upload_detect",
            )

            if run_detect and uploaded_file is not None and model is not None:
                raw_bytes = uploaded_file.getvalue()
                image_bgr = cv2.imdecode(np.frombuffer(raw_bytes, np.uint8), cv2.IMREAD_COLOR)
                if image_bgr is None:
                    st.error("Gambar tidak dapat dibaca. Pastikan file valid.", icon=":material/error:")
                else:
                    with st.spinner("Memproses gambar..."):
                        t0 = time.perf_counter()
                        boxes, confs = detect_persons(image_bgr, model, person_ids, model_lock, float(upload_conf))
                        elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)

                        total_count = len(boxes)
                        avg_conf = round((sum(confs) / total_count) * 100, 1) if total_count > 0 else 0.0
                        annotated_bgr = draw_cctv_overlay(
                            frame_bgr=image_bgr,
                            boxes=boxes,
                            confidences=confs,
                            count=total_count,
                            source_label="IMG-SCAN",
                        )
                        ok_enc, jpg_buf = cv2.imencode(
                            ".jpg", annotated_bgr, [int(cv2.IMWRITE_JPEG_QUALITY), 92]
                        )
                        if ok_enc:
                            st.session_state.upload_result = {
                                "image_rgb": cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB),
                                "jpg_bytes": jpg_buf.tobytes(),
                                "total_count": total_count,
                                "avg_conf": avg_conf,
                                "elapsed_ms": elapsed_ms,
                                "filename": f"deteksi_{Path(uploaded_file.name).stem}.jpg",
                            }

    with col_result:
        with st.container(border=True):
            st.subheader("Hasil deteksi")
            result = st.session_state.upload_result
            if result is None:
                st.info("Pilih gambar lalu tekan Deteksi manusia.", icon=":material/photo_camera:")
            else:
                m1, m2, m3 = st.columns(3)
                with m1:
                    st.metric("Total manusia", str(result["total_count"]))
                with m2:
                    st.metric("Rata-rata confidence", f"{result['avg_conf']:.1f}%")
                with m3:
                    st.metric("Waktu proses", f"{result['elapsed_ms']} ms")

                st.image(
                    result["image_rgb"],
                    alt=f"Hasil deteksi menunjukkan {result['total_count']} manusia terdeteksi pada gambar",
                    width="stretch",
                )

                act_a, act_b = st.columns([1.4, 1])
                with act_a:
                    st.download_button(
                        label="Unduh hasil",
                        data=result["jpg_bytes"],
                        file_name=result["filename"],
                        mime="image/jpeg",
                        type="primary",
                        icon=":material/download:",
                        width="stretch",
                        key="download_upload_result",
                    )
                with act_b:
                    if st.button("Gambar baru", width="stretch", icon=":material/refresh:", key="clear_upload_result"):
                        st.session_state.upload_result = None
                        st.rerun()
