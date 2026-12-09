from datetime import datetime
import json
import os
from pathlib import Path
import queue
import threading
import time
import urllib.request
import uuid

import cv2
import numpy as np

YUNET_FILENAME = "face_detection_yunet_2023mar.onnx"
SFACE_FILENAME = "face_recognition_sface_2021dec.onnx"

YUNET_URL = (
    "https://github.com/opencv/opencv_zoo/raw/main/models/"
    "face_detection_yunet/face_detection_yunet_2023mar.onnx"
)
SFACE_URL = (
    "https://github.com/opencv/opencv_zoo/raw/main/models/"
    "face_recognition_sface/face_recognition_sface_2021dec.onnx"
)

MIN_FACE_SIZE_HD = 56
MIN_FACE_SIZE_COMPACT = 40
MIN_FACE_SCORE = 0.62
MIN_SHARPNESS = 12.0
COSINE_SIMILARITY_THRESHOLD = 0.30
BORDERLINE_COSINE_WITH_IOU = 0.23
SPATIAL_DUPLICATE_IOU = 0.45
SPATIAL_DUPLICATE_WINDOW_SEC = 4.5
TRACK_HANDOFF_IOU = 0.55
TRACK_HANDOFF_WINDOW_SEC = 2.0
TRACK_RETRY_INTERVAL_SEC = 0.35
MAX_TRACK_ATTEMPTS = 25
MAX_FACE_PORTRAIT_DIM = 320
FACE_JPEG_QUALITY = 78
MAX_YUNET_ROI_WIDTH = 360


class FaceCaptureManager:
    def __init__(self, base_dir: Path):
        self.base_dir = Path(base_dir)
        self.models_dir = self.base_dir / "models"
        self.faces_dir = self.base_dir / "static" / "captured_faces"
        self.metadata_path = self.faces_dir / "metadata.json"

        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.faces_dir.mkdir(parents=True, exist_ok=True)

        self._lock = threading.Lock()
        self._enabled = True
        self._model_ready = False
        self._model_error = None
        self._yunet = None
        self._sface = None
        self._haar = None

        self._records: list[dict] = []
        self._embeddings: list[np.ndarray] = []
        self._next_person_id: int = 1

        # Maps transient ByteTrack track_id -> persistent sequential person_id (1, 2, 3...).
        self._track_to_person: dict[int, int] = {}
        self._resolved_tracks: set[int] = set()
        self._track_last_attempt: dict[int, float] = {}
        self._track_attempt_count: dict[int, int] = {}
        self._recent_captures: list[tuple[float, tuple[float, float, float, float], int]] = []
        self._last_person_boxes: dict[int, tuple[float, tuple[float, float, float, float]]] = {}

        self._queue: queue.Queue = queue.Queue(maxsize=1)
        self._stop_event = threading.Event()
        self._worker: threading.Thread | None = None

        self._load_metadata()
        self._init_models()
        self._start_worker()

    def _download_if_missing(self, filename: str, url: str) -> Path:
        dst = self.models_dir / filename
        if dst.exists() and dst.stat().st_size > 1024:
            return dst
        tmp = dst.with_suffix(".tmp")
        urllib.request.urlretrieve(url, str(tmp))
        os.replace(tmp, dst)
        return dst

    def _init_models(self) -> None:
        haar_path = Path(cv2.data.haarcascades) / "haarcascade_frontalface_default.xml"
        if haar_path.exists():
            self._haar = cv2.CascadeClassifier(str(haar_path))

        try:
            yunet_path = self._download_if_missing(YUNET_FILENAME, YUNET_URL)
            sface_path = self._download_if_missing(SFACE_FILENAME, SFACE_URL)
            self._yunet = cv2.FaceDetectorYN.create(
                str(yunet_path), "", (320, 320), MIN_FACE_SCORE, 0.3, 5000
            )
            self._sface = cv2.FaceRecognizerSF.create(str(sface_path), "")
            self._model_ready = True
            self._model_error = None
        except Exception as exc:
            self._model_ready = False
            self._model_error = (
                f"Model deteksi wajah (YuNet/SFace) gagal dimuat: {exc}. "
                "Pastikan koneksi internet tersedia pada startup pertama untuk mengunduh model ONNX."
            )

    def _load_metadata(self) -> None:
        if not self.metadata_path.exists():
            self._write_metadata_unlocked()
            return

        try:
            raw = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            items = raw.get("faces", []) if isinstance(raw, dict) else []
            saved_next = raw.get("next_person_id") if isinstance(raw, dict) else None
        except (OSError, json.JSONDecodeError):
            items = []
            saved_next = None

        valid_records: list[dict] = []
        valid_embeddings: list[np.ndarray] = []
        used_ids: set[int] = set()
        next_fallback = 1

        for item in items:
            if not isinstance(item, dict):
                continue
            filename = str(item.get("filename", "")).strip()
            if not filename or not (self.faces_dir / filename).exists():
                continue
            emb_raw = item.get("embedding")
            if not isinstance(emb_raw, list) or len(emb_raw) == 0:
                continue

            vec = np.asarray(emb_raw, dtype=np.float32)
            norm = float(np.linalg.norm(vec))
            if norm <= 1e-8:
                continue
            vec = vec / norm

            raw_pid = item.get("person_id", item.get("track_id"))
            try:
                pid = int(raw_pid) if raw_pid is not None else 0
            except (TypeError, ValueError):
                pid = 0
            if pid <= 0 or pid in used_ids:
                while next_fallback in used_ids:
                    next_fallback += 1
                pid = next_fallback
            used_ids.add(pid)

            valid_records.append(
                {
                    "id": str(item.get("id") or Path(filename).stem),
                    "person_id": pid,
                    "filename": filename,
                    "image_url": f"/static/captured_faces/{filename}",
                    "timestamp": str(item.get("timestamp") or ""),
                    "track_id": pid,
                    "embedding": vec.tolist(),
                }
            )
            valid_embeddings.append(vec)

        max_used = max(used_ids) if used_ids else 0
        try:
            parsed_next = int(saved_next) if saved_next is not None else 1
        except (TypeError, ValueError):
            parsed_next = 1
        computed_next = max(max_used + 1, parsed_next) if valid_records else 1

        with self._lock:
            self._records = valid_records
            self._embeddings = valid_embeddings
            self._next_person_id = computed_next

    def _write_metadata_unlocked(self) -> None:
        payload = {
            "next_person_id": self._next_person_id,
            "faces": self._records,
        }
        tmp_path = self.metadata_path.with_suffix(".tmp")
        tmp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        os.replace(tmp_path, self.metadata_path)

    def _start_worker(self) -> None:
        self._stop_event.clear()
        self._worker = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker.start()

    def shutdown(self) -> None:
        self._stop_event.set()
        try:
            self._queue.put_nowait(None)
        except queue.Full:
            pass
        if self._worker is not None and self._worker.is_alive():
            self._worker.join(timeout=2.0)

    def reset_session_tracks(self) -> None:
        with self._lock:
            self._track_to_person.clear()
            self._resolved_tracks.clear()
            self._track_last_attempt.clear()
            self._track_attempt_count.clear()
            self._recent_captures.clear()
            self._last_person_boxes.clear()

    def set_enabled(self, enabled: bool) -> bool:
        with self._lock:
            self._enabled = bool(enabled)
            return self._enabled

    def is_enabled(self) -> bool:
        with self._lock:
            return self._enabled

    def get_status_summary(self) -> dict:
        with self._lock:
            return {
                "enabled": self._enabled,
                "total_unique": len(self._records),
                "next_person_id": self._next_person_id,
                "model_ready": self._model_ready,
                "model_error": self._model_error,
            }

    def list_faces(self) -> list[dict]:
        with self._lock:
            public = [
                {
                    "id": r["id"],
                    "person_id": r["person_id"],
                    "filename": r["filename"],
                    "image_url": r["image_url"],
                    "download_url": f"/api/captured_faces/{r['id']}/download",
                    "timestamp": r["timestamp"],
                    "track_id": r["person_id"],
                }
                for r in reversed(self._records)
            ]
        return public

    def get_face_file(self, face_id: str) -> Path | None:
        with self._lock:
            for r in self._records:
                if r["id"] == face_id:
                    target = self.faces_dir / r["filename"]
                    return target if target.exists() else None
        return None

    def delete_face(self, face_id: str) -> bool:
        target_file = None
        with self._lock:
            idx = next((i for i, r in enumerate(self._records) if r["id"] == face_id), None)
            if idx is None:
                return False
            removed = self._records.pop(idx)
            self._embeddings.pop(idx)
            removed_pid = removed["person_id"]
            self._track_to_person = {
                tid: pid for tid, pid in self._track_to_person.items() if pid != removed_pid
            }
            self._last_person_boxes.pop(removed_pid, None)
            if not self._records:
                self._next_person_id = 1
            target_file = self.faces_dir / removed["filename"]
            self._write_metadata_unlocked()

        if target_file is not None:
            try:
                target_file.unlink(missing_ok=True)
            except OSError:
                pass
        return True

    def clear_all(self) -> None:
        with self._lock:
            self._records.clear()
            self._embeddings.clear()
            self._next_person_id = 1
            self._track_to_person.clear()
            self._resolved_tracks.clear()
            self._track_last_attempt.clear()
            self._track_attempt_count.clear()
            self._recent_captures.clear()
            self._last_person_boxes.clear()
            self._write_metadata_unlocked()

        for file_path in self.faces_dir.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in {".jpg", ".jpeg", ".png"}:
                try:
                    file_path.unlink(missing_ok=True)
                except OSError:
                    pass

    @staticmethod
    def _box_iou(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> float:
        ix1 = max(a[0], b[0])
        iy1 = max(a[1], b[1])
        ix2 = min(a[2], b[2])
        iy2 = min(a[3], b[3])
        inter = max(0.0, ix2 - ix1) * max(0.0, iy2 - iy1)
        if inter <= 0.0:
            return 0.0
        area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
        area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
        union = area_a + area_b - inter
        return inter / union if union > 1e-8 else 0.0

    def resolve_person_ids(
        self,
        frame_shape: tuple[int, int],
        boxes: list[list[float]],
        raw_track_ids: list[int | None],
    ) -> list[int | None]:
        """Map transient ByteTrack track_ids to persistent sequential person_ids (1, 2, 3...)."""
        img_h, img_w = frame_shape[:2]
        if img_w <= 0 or img_h <= 0:
            return [None] * len(boxes)

        now = time.perf_counter()
        resolved: list[int | None] = [None] * len(boxes)

        with self._lock:
            # First pass: collect person_ids already claimed by active tracks in this frame.
            claimed_in_frame: set[int] = set()
            for idx, tid in enumerate(raw_track_ids):
                if tid is None:
                    continue
                pid = self._track_to_person.get(tid)
                if pid is not None and pid not in claimed_in_frame:
                    resolved[idx] = pid
                    claimed_in_frame.add(pid)
                    b = boxes[idx]
                    self._last_person_boxes[pid] = (
                        now,
                        (b[0] / img_w, b[1] / img_h, b[2] / img_w, b[3] / img_h),
                    )

            # Second pass: hand off persistent person_id across brief ByteTrack ID flickers.
            for idx, tid in enumerate(raw_track_ids):
                if tid is None or resolved[idx] is not None:
                    continue
                b = boxes[idx]
                norm_box = (b[0] / img_w, b[1] / img_h, b[2] / img_w, b[3] / img_h)
                best_pid = None
                best_iou = 0.0
                for pid, (last_ts, prev_box) in list(self._last_person_boxes.items()):
                    if (now - last_ts) > TRACK_HANDOFF_WINDOW_SEC:
                        self._last_person_boxes.pop(pid, None)
                        continue
                    if pid in claimed_in_frame:
                        continue
                    iou = self._box_iou(norm_box, prev_box)
                    if iou >= TRACK_HANDOFF_IOU and iou > best_iou:
                        best_iou = iou
                        best_pid = pid

                if best_pid is not None:
                    self._track_to_person[tid] = best_pid
                    self._resolved_tracks.add(tid)
                    resolved[idx] = best_pid
                    claimed_in_frame.add(best_pid)
                    self._last_person_boxes[best_pid] = (now, norm_box)

        return resolved

    def enqueue_candidates(self, frame_bgr: np.ndarray, tracked_persons: list[tuple[int, list[float]]]) -> None:
        if not tracked_persons or self._queue.full():
            return

        now = time.perf_counter()
        pending: list[tuple[int, list[float]]] = []
        with self._lock:
            if not self._model_ready:
                return
            # Even when Auto-Capture is OFF, still run Re-ID if known embeddings exist.
            if not self._enabled and not self._embeddings:
                return
            for track_id, box in tracked_persons:
                if track_id in self._resolved_tracks or track_id in self._track_to_person:
                    continue
                if self._track_attempt_count.get(track_id, 0) >= MAX_TRACK_ATTEMPTS:
                    self._resolved_tracks.add(track_id)
                    continue
                last_try = self._track_last_attempt.get(track_id, 0.0)
                if (now - last_try) < TRACK_RETRY_INTERVAL_SEC:
                    continue
                self._track_last_attempt[track_id] = now
                self._track_attempt_count[track_id] = self._track_attempt_count.get(track_id, 0) + 1
                pending.append((track_id, box))

        if not pending:
            return

        # Drop silently when the worker is busy so live video and UI never stall.
        try:
            self._queue.put_nowait((frame_bgr.copy(), pending[:2]))
        except queue.Full:
            pass

    def _worker_loop(self) -> None:
        while not self._stop_event.is_set():
            try:
                item = self._queue.get(timeout=0.5)
            except queue.Empty:
                continue

            if item is None:
                break

            frame_bgr, candidates = item
            for track_id, box in candidates:
                if self._stop_event.is_set():
                    break
                try:
                    self._process_candidate(frame_bgr, track_id, box)
                except Exception:
                    pass

    def _detect_best_face(self, roi_bgr: np.ndarray, min_face_size: int):
        rh, rw = roi_bgr.shape[:2]
        if rw < min_face_size or rh < min_face_size:
            return None, None

        if self._yunet is not None:
            scale = 1.0
            det_img = roi_bgr
            if rw > MAX_YUNET_ROI_WIDTH:
                scale = MAX_YUNET_ROI_WIDTH / float(rw)
                det_img = cv2.resize(
                    roi_bgr,
                    (MAX_YUNET_ROI_WIDTH, max(1, int(round(rh * scale)))),
                    interpolation=cv2.INTER_AREA,
                )
            dh, dw = det_img.shape[:2]
            self._yunet.setInputSize((dw, dh))
            _, faces = self._yunet.detect(det_img)
            if faces is not None and len(faces) > 0:
                best = max(faces, key=lambda row: float(row[14]))
                scaled_row = best.copy()
                if scale != 1.0:
                    inv = 1.0 / scale
                    scaled_row[:14] *= inv
                fx, fy, fw, fh = [float(v) for v in scaled_row[:4]]
                score = float(scaled_row[14])
                if score >= MIN_FACE_SCORE and fw >= min_face_size and fh >= min_face_size:
                    return (fx, fy, fw, fh), scaled_row
            return None, None

        if self._haar is not None:
            gray = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2GRAY)
            rects = self._haar.detectMultiScale(
                gray,
                scaleFactor=1.12,
                minNeighbors=4,
                minSize=(min_face_size, min_face_size),
            )
            if len(rects) > 0:
                best_rect = max(rects, key=lambda r: int(r[2]) * int(r[3]))
                fx, fy, fw, fh = [float(v) for v in best_rect]
                return (fx, fy, fw, fh), None
        return None, None

    def _extract_embeddings(
        self, roi_bgr: np.ndarray, face_box: tuple[float, float, float, float], yunet_row
    ) -> tuple[np.ndarray, np.ndarray] | None:
        if self._sface is None:
            return None

        if yunet_row is not None:
            aligned = self._sface.alignCrop(roi_bgr, yunet_row)
        else:
            fx, fy, fw, fh = [int(round(v)) for v in face_box]
            rh, rw = roi_bgr.shape[:2]
            x1 = max(0, fx)
            y1 = max(0, fy)
            x2 = min(rw, fx + fw)
            y2 = min(rh, fy + fh)
            crop = roi_bgr[y1:y2, x1:x2]
            if crop.size == 0:
                return None
            aligned = cv2.resize(crop, (112, 112), interpolation=cv2.INTER_AREA)

        def encode_norm(img_112: np.ndarray) -> np.ndarray | None:
            vec = self._sface.feature(img_112).flatten().astype(np.float32)
            norm = float(np.linalg.norm(vec))
            return (vec / norm) if norm > 1e-8 else None

        emb_normal = encode_norm(aligned)
        if emb_normal is None:
            return None
        # Compute mirrored embedding too so left/right head turns still match the same person.
        emb_flipped = encode_norm(cv2.flip(aligned, 1))
        return emb_normal, (emb_flipped if emb_flipped is not None else emb_normal)

    def _process_candidate(self, frame_bgr: np.ndarray, track_id: int, person_box: list[float]) -> None:
        with self._lock:
            if track_id in self._resolved_tracks or track_id in self._track_to_person:
                return

        img_h, img_w = frame_bgr.shape[:2]
        min_face_size = MIN_FACE_SIZE_COMPACT if img_w <= 640 else MIN_FACE_SIZE_HD

        px1, py1, px2, py2 = [int(round(v)) for v in person_box]
        px1 = max(0, min(img_w - 1, px1))
        py1 = max(0, min(img_h - 1, py1))
        px2 = max(px1 + 1, min(img_w, px2))
        py2 = max(py1 + 1, min(img_h, py2))

        bw = px2 - px1
        bh = py2 - py1
        if bw < min_face_size or bh < min_face_size:
            return

        # Restrict face search to the upper 60% of the person box with small horizontal margin.
        margin_x = int(bw * 0.12)
        roi_x1 = max(0, px1 - margin_x)
        roi_x2 = min(img_w, px2 + margin_x)
        roi_y1 = max(0, py1 - int(bh * 0.06))
        roi_y2 = min(img_h, py1 + int(bh * 0.60))

        roi_bgr = frame_bgr[roi_y1:roi_y2, roi_x1:roi_x2]
        if roi_bgr.size == 0:
            return

        face_box, yunet_row = self._detect_best_face(roi_bgr, min_face_size)
        if face_box is None:
            return

        fx, fy, fw, fh = face_box
        gx1 = int(round(roi_x1 + fx))
        gy1 = int(round(roi_y1 + fy))
        gw = int(round(fw))
        gh = int(round(fh))

        face_inner = frame_bgr[max(0, gy1) : min(img_h, gy1 + gh), max(0, gx1) : min(img_w, gx1 + gw)]
        if face_inner.size == 0:
            return

        sharpness = float(cv2.Laplacian(cv2.cvtColor(face_inner, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var())
        if sharpness < MIN_SHARPNESS:
            return

        emb_pair = self._extract_embeddings(roi_bgr, face_box, yunet_row)
        if emb_pair is None:
            return
        embedding, embedding_flipped = emb_pair

        pad_x = int(gw * 0.35)
        pad_top = int(gh * 0.45)
        pad_bottom = int(gh * 0.30)
        cx1 = max(0, gx1 - pad_x)
        cy1 = max(0, gy1 - pad_top)
        cx2 = min(img_w, gx1 + gw + pad_x)
        cy2 = min(img_h, gy1 + gh + pad_bottom)
        portrait = frame_bgr[cy1:cy2, cx1:cx2]
        if portrait.size == 0:
            return

        ph, pw = portrait.shape[:2]
        max_side = max(ph, pw)
        if max_side > MAX_FACE_PORTRAIT_DIM:
            p_scale = MAX_FACE_PORTRAIT_DIM / float(max_side)
            portrait = cv2.resize(
                portrait,
                (max(1, int(round(pw * p_scale))), max(1, int(round(ph * p_scale)))),
                interpolation=cv2.INTER_AREA,
            )

        norm_person_box = (
            px1 / float(img_w),
            py1 / float(img_h),
            px2 / float(img_w),
            py2 / float(img_h),
        )
        now_perf = time.perf_counter()

        with self._lock:
            if track_id in self._resolved_tracks or track_id in self._track_to_person:
                return

            self._recent_captures = [
                (ts, b, pid)
                for ts, b, pid in self._recent_captures
                if (now_perf - ts) <= SPATIAL_DUPLICATE_WINDOW_SEC
            ]
            overlapping_pid = None
            for _ts, prev_box, prev_pid in self._recent_captures:
                if self._box_iou(norm_person_box, prev_box) >= SPATIAL_DUPLICATE_IOU:
                    overlapping_pid = prev_pid
                    break

            best_sim = -1.0
            matched_pid = None
            for record, existing_vec in zip(self._records, self._embeddings):
                sim = max(
                    float(np.dot(embedding, existing_vec)),
                    float(np.dot(embedding_flipped, existing_vec)),
                )
                if sim > best_sim:
                    best_sim = sim
                    matched_pid = record["person_id"]

            # Reuse existing person_id when face matches or overlaps a recent capture.
            if matched_pid is not None and (
                best_sim >= COSINE_SIMILARITY_THRESHOLD
                or (overlapping_pid is not None and best_sim >= BORDERLINE_COSINE_WITH_IOU)
            ):
                reused_pid = matched_pid if best_sim >= COSINE_SIMILARITY_THRESHOLD else overlapping_pid
                self._track_to_person[track_id] = reused_pid
                self._resolved_tracks.add(track_id)
                self._last_person_boxes[reused_pid] = (now_perf, norm_person_box)
                return

            if not self._enabled:
                return

            assigned_pid = self._next_person_id
            self._next_person_id += 1

            now_dt = datetime.now()
            face_id = f"person_{assigned_pid}_{now_dt.strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
            filename = f"{face_id}.jpg"
            out_path = self.faces_dir / filename
            encode_params = [
                int(cv2.IMWRITE_JPEG_QUALITY),
                FACE_JPEG_QUALITY,
                int(cv2.IMWRITE_JPEG_OPTIMIZE),
                1,
            ]
            if not cv2.imwrite(str(out_path), portrait, encode_params):
                self._next_person_id -= 1
                return

            record = {
                "id": face_id,
                "person_id": assigned_pid,
                "filename": filename,
                "image_url": f"/static/captured_faces/{filename}",
                "timestamp": now_dt.strftime("%Y-%m-%d %H:%M:%S"),
                "track_id": assigned_pid,
                "embedding": embedding.tolist(),
            }
            self._records.append(record)
            self._embeddings.append(embedding)
            self._track_to_person[track_id] = assigned_pid
            self._resolved_tracks.add(track_id)
            self._recent_captures.append((now_perf, norm_person_box, assigned_pid))
            self._last_person_boxes[assigned_pid] = (now_perf, norm_person_box)
            self._write_metadata_unlocked()
