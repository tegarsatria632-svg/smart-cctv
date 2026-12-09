(() => {
  const ALLOWED_EXTS = [".jpg", ".jpeg", ".png"];
  const MAX_FILE_BYTES = 16 * 1024 * 1024;
  const POLL_INTERVAL_MS = 500;
  const STORAGE_KEYS = {
    captureEnabled: "smartcctv_auto_capture_enabled",
    capturedFaces: "smartcctv_captured_faces",
    flipFrontCamera: "smartcctv_flip_front_camera",
  };

  const PRESET_LABELS = {
    "server:0": "Kamera Depan",
    "server:1": "Kamera Belakang",
    "browser:environment": "Kamera Belakang",
    "browser:user": "Kamera Depan",
    custom: "Sumber Kustom",
  };

  const state = {
    isCameraLive: false,
    activeMode: "offline",
    isConnecting: false,
    modelLoaded: true,
    confidence: 0.75,
    capacityLimit: 10,
    selectedFile: null,
    selectedThumbUrl: null,
    isUploading: false,
    configDebounceTimer: null,
    pollInFlight: false,

    autoCaptureEnabled: true,
    flipFrontCamera: true,
    capturedFaces: [],
    lastKnownFaceCount: -1,
    galleryFetchInFlight: false,

    browserStream: null,
    browserFacing: "environment",
    browserLoopActive: false,
    browserDetections: [],
    browserFrameWidth: 640,
    browserFrameHeight: 360,
    captureCanvas: document.createElement("canvas"),
  };

  const els = {
    tabLive: document.getElementById("tab-live"),
    tabUpload: document.getElementById("tab-upload"),
    panelLive: document.getElementById("panel-live"),
    panelGallery: document.getElementById("panel-gallery"),
    panelUpload: document.getElementById("panel-upload"),
    backToLiveBtn: document.getElementById("back-to-live-btn"),
    galleryBackToLiveBtn: document.getElementById("gallery-back-to-live-btn"),
    openGalleryQuickBtn: document.getElementById("open-gallery-quick-btn"),

    modelErrorBanner: document.getElementById("model-error-banner"),
    modelErrorText: document.getElementById("model-error-text"),

    headerStatusMobile: document.getElementById("header-status-mobile"),
    headerDotMobile: document.getElementById("header-dot-mobile"),
    headerStatusTextMobile: document.getElementById("header-status-text-mobile"),
    headerStatusDesktop: document.getElementById("header-status-desktop"),
    headerDotDesktop: document.getElementById("header-dot-desktop"),
    headerStatusTextDesktop: document.getElementById("header-status-text-desktop"),

    monitorSourceBadge: document.getElementById("monitor-source-badge"),
    serverClock: document.getElementById("server-clock"),
    monitorStage: document.getElementById("monitor-stage"),
    crowdAlertBanner: document.getElementById("crowd-alert-banner"),
    crowdAlertText: document.getElementById("crowd-alert-text"),
    crowdAlertRatio: document.getElementById("crowd-alert-ratio"),

    liveStreamImg: document.getElementById("live-stream-img"),
    browserCameraLayer: document.getElementById("browser-camera-layer"),
    browserVideo: document.getElementById("browser-video"),
    browserOverlayCanvas: document.getElementById("browser-overlay-canvas"),
    cameraOfflineState: document.getElementById("camera-offline-state"),
    cameraLoadingState: document.getElementById("camera-loading-state"),
    cameraErrorState: document.getElementById("camera-error-state"),
    cameraErrorMessage: document.getElementById("camera-error-message"),
    retryCameraBtn: document.getElementById("retry-camera-btn"),
    fallbackBrowserRearBtn: document.getElementById("fallback-browser-rear-btn"),

    startCameraBtn: document.getElementById("start-camera-btn"),
    stopCameraBtn: document.getElementById("stop-camera-btn"),
    flipCameraBtn: document.getElementById("flip-camera-btn"),
    flipCameraLabel: document.getElementById("flip-camera-label"),
    liveActionFeedback: document.getElementById("live-action-feedback"),

    statsStatusPill: document.getElementById("stats-status-pill"),
    statsStatusDot: document.getElementById("stats-status-dot"),
    statsStatusLabel: document.getElementById("stats-status-label"),
    statCurrentCount: document.getElementById("stat-current-count"),
    statCapacityDisplay: document.getElementById("stat-capacity-display"),
    capacityStatusText: document.getElementById("capacity-status-text"),
    capacityProgressbar: document.getElementById("capacity-progressbar"),
    capacityBarFill: document.getElementById("capacity-bar-fill"),
    statPeakCount: document.getElementById("stat-peak-count"),
    resetPeakBtn: document.getElementById("reset-peak-btn"),
    statFps: document.getElementById("stat-fps"),
    statUniqueFaces: document.getElementById("stat-unique-faces"),

    cameraPresetSelect: document.getElementById("camera-preset-select"),
    customSourceGroup: document.getElementById("custom-source-group"),
    cameraSourceInput: document.getElementById("camera-source-input"),
    capacityDecBtn: document.getElementById("capacity-dec-btn"),
    capacityIncBtn: document.getElementById("capacity-inc-btn"),
    capacityLimitInput: document.getElementById("capacity-limit-input"),
    liveConfidenceSlider: document.getElementById("live-confidence-slider"),
    liveConfidenceValue: document.getElementById("live-confidence-value"),
    autoCaptureSwitch: document.getElementById("auto-capture-switch"),
    autoCaptureStateText: document.getElementById("auto-capture-state-text"),
    flipFrontSwitch: document.getElementById("flip-front-switch"),
    flipFrontStateText: document.getElementById("flip-front-state-text"),

    galleryTotalBadge: document.getElementById("gallery-total-badge"),
    galleryCaptureSwitch: document.getElementById("gallery-capture-switch"),
    galleryCaptureStateText: document.getElementById("gallery-capture-state-text"),
    resetAllFacesBtn: document.getElementById("reset-all-faces-btn"),
    faceModelErrorBanner: document.getElementById("face-model-error-banner"),
    faceModelErrorText: document.getElementById("face-model-error-text"),
    galleryLoadingState: document.getElementById("gallery-loading-state"),
    galleryErrorState: document.getElementById("gallery-error-state"),
    galleryErrorMessage: document.getElementById("gallery-error-message"),
    retryGalleryBtn: document.getElementById("retry-gallery-btn"),
    galleryEmptyState: document.getElementById("gallery-empty-state"),
    galleryGrid: document.getElementById("gallery-grid"),
    confirmResetDialog: document.getElementById("confirm-reset-dialog"),
    cancelResetDialogBtn: document.getElementById("cancel-reset-dialog-btn"),
    confirmResetDialogBtn: document.getElementById("confirm-reset-dialog-btn"),

    uploadForm: document.getElementById("upload-form"),
    uploadDropzone: document.getElementById("upload-dropzone"),
    imageFileInput: document.getElementById("image-file-input"),
    uploadThumbWrapper: document.getElementById("upload-thumb-wrapper"),
    uploadThumbImg: document.getElementById("upload-thumb-img"),
    uploadIconBox: document.getElementById("upload-icon-box"),
    browseFileBtn: document.getElementById("browse-file-btn"),
    selectedFileLabel: document.getElementById("selected-file-label"),
    uploadConfidenceSlider: document.getElementById("upload-confidence-slider"),
    uploadConfidenceValue: document.getElementById("upload-confidence-value"),
    uploadErrorBox: document.getElementById("upload-error-box"),
    detectImageBtn: document.getElementById("detect-image-btn"),

    uploadMetaBadge: document.getElementById("upload-meta-badge"),
    uploadEmptyState: document.getElementById("upload-empty-state"),
    uploadLoadingState: document.getElementById("upload-loading-state"),
    uploadResultState: document.getElementById("upload-result-state"),
    resultTotalCount: document.getElementById("result-total-count"),
    resultAvgConf: document.getElementById("result-avg-conf"),
    resultInferenceMs: document.getElementById("result-inference-ms"),
    resultImagePreview: document.getElementById("result-image-preview"),
    downloadResultLink: document.getElementById("download-result-link"),
    resetUploadBtn: document.getElementById("reset-upload-btn"),
  };

  function bind(el, eventName, handler) {
    if (el) {
      el.addEventListener(eventName, handler);
    }
  }

  function activateTab(target) {
    const isLive = target === "live";
    const isGallery = target === "gallery";
    const isUpload = target === "upload";

    if (els.tabLive) {
      els.tabLive.setAttribute("aria-selected", String(isLive || isGallery));
      els.tabLive.tabIndex = isUpload ? -1 : 0;
    }
    if (els.tabUpload) {
      els.tabUpload.setAttribute("aria-selected", String(isUpload));
      els.tabUpload.tabIndex = isUpload ? 0 : -1;
    }
    if (els.panelLive) {
      els.panelLive.hidden = !isLive;
      els.panelLive.classList.toggle("hidden", !isLive);
    }
    if (els.panelGallery) {
      els.panelGallery.hidden = !isGallery;
      els.panelGallery.classList.toggle("hidden", !isGallery);
    }
    if (els.panelUpload) {
      els.panelUpload.hidden = !isUpload;
      els.panelUpload.classList.toggle("hidden", !isUpload);
    }
    if (isGallery) {
      fetchCapturedFaces(false);
    }
  }

  function setupTabs() {
    const tabOrder = [
      { key: "live", el: els.tabLive },
      { key: "upload", el: els.tabUpload },
    ].filter((item) => Boolean(item.el));

    bind(els.tabLive, "click", () => activateTab("live"));
    bind(els.tabUpload, "click", () => activateTab("upload"));
    bind(els.backToLiveBtn, "click", () => {
      activateTab("live");
      if (els.tabLive) els.tabLive.focus();
    });
    bind(els.galleryBackToLiveBtn, "click", () => {
      activateTab("live");
      if (els.openGalleryQuickBtn) els.openGalleryQuickBtn.focus();
    });
    bind(els.openGalleryQuickBtn, "click", () => {
      activateTab("gallery");
      if (els.galleryBackToLiveBtn) els.galleryBackToLiveBtn.focus();
    });

    tabOrder.forEach(({ el }, index) => {
      el.addEventListener("keydown", (event) => {
        if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
          event.preventDefault();
          const next = tabOrder[(index + 1) % tabOrder.length];
          next.el.focus();
          activateTab(next.key);
        } else if (event.key === "Home") {
          event.preventDefault();
          tabOrder[0].el.focus();
          activateTab(tabOrder[0].key);
        } else if (event.key === "End") {
          event.preventDefault();
          const last = tabOrder[tabOrder.length - 1];
          last.el.focus();
          activateTab(last.key);
        }
      });
    });
  }

  function updatePresetUI() {
    if (!els.cameraPresetSelect) return;
    const preset = els.cameraPresetSelect.value;
    const isCustom = preset === "custom";
    if (els.customSourceGroup) {
      els.customSourceGroup.hidden = !isCustom;
      els.customSourceGroup.classList.toggle("hidden", !isCustom);
    }

    const isRearSelected = preset === "server:1" || preset === "browser:environment";
    if (els.flipCameraLabel) {
      els.flipCameraLabel.textContent = isRearSelected
        ? "Putar ke Kamera Depan"
        : "Putar ke Kamera Belakang";
    }
    if (!state.isCameraLive && els.monitorSourceBadge) {
      els.monitorSourceBadge.textContent = PRESET_LABELS[preset] || "Kamera Depan";
    }
  }

  function setMonitorView(view, errorMsg = "", showBrowserRearFallback = false) {
    els.liveStreamImg.classList.toggle("hidden", view !== "live-server");
    els.browserCameraLayer.classList.toggle("hidden", view !== "live-browser");
    els.cameraOfflineState.classList.toggle("hidden", view !== "offline");
    els.cameraOfflineState.classList.toggle("flex", view === "offline");
    els.cameraLoadingState.classList.toggle("hidden", view !== "loading");
    els.cameraLoadingState.classList.toggle("flex", view === "loading");
    els.cameraErrorState.classList.toggle("hidden", view !== "error");
    els.cameraErrorState.classList.toggle("flex", view === "error");

    const isLiveView = view === "live-server" || view === "live-browser";
    els.monitorStage.classList.toggle("is-live", isLiveView);

    if (els.fallbackBrowserRearBtn) {
      els.fallbackBrowserRearBtn.classList.toggle(
        "hidden",
        !(view === "error" && showBrowserRearFallback)
      );
    }

    if (view === "error") {
      els.cameraErrorMessage.textContent = errorMsg;
    }
  }

  function setStatusPill(pillEl, dotEl, labelEl, isLive) {
    if (!pillEl || !dotEl || !labelEl) return;
    pillEl.classList.toggle("status-tag-live", isLive);
    pillEl.classList.toggle("status-tag-offline", !isLive);
    dotEl.classList.toggle("bg-[#ef4444]", isLive);
    dotEl.classList.toggle("bg-[#9aa5b4]", !isLive);
    labelEl.textContent = isLive ? "LIVE" : "OFFLINE";
  }

  function syncConfidenceUI(val) {
    const formatted = Number(val).toFixed(2);
    state.confidence = parseFloat(formatted);
    if (els.liveConfidenceSlider) els.liveConfidenceSlider.value = formatted;
    if (els.liveConfidenceValue) els.liveConfidenceValue.textContent = formatted;
    if (els.uploadConfidenceSlider) els.uploadConfidenceSlider.value = formatted;
    if (els.uploadConfidenceValue) els.uploadConfidenceValue.textContent = formatted;
  }

  function setCapacityLimit(value, syncServer = true) {
    const clamped = Math.max(1, Math.min(1000, parseInt(value, 10) || 10));
    state.capacityLimit = clamped;
    if (els.capacityLimitInput) els.capacityLimitInput.value = String(clamped);
    if (els.statCapacityDisplay) els.statCapacityDisplay.textContent = String(clamped);
    if (syncServer) {
      scheduleConfigSync({ capacity_limit: clamped });
    }
  }

  function scheduleConfigSync(payload) {
    clearTimeout(state.configDebounceTimer);
    state.configDebounceTimer = setTimeout(async () => {
      try {
        await fetch("/api/config", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
      } catch (_err) {
        // Polling loop surfaces connectivity issues.
      }
    }, 120);
  }

  function updateCrowdUI(currentCount, limit, isLive) {
    const safeLimit = Math.max(1, Number(limit) || 10);
    const ratio = Math.min(100, Math.round((currentCount / safeLimit) * 100));
    const isAlert = isLive && currentCount > safeLimit;

    els.statCapacityDisplay.textContent = String(safeLimit);
    els.capacityProgressbar.setAttribute("aria-valuemax", String(safeLimit));
    els.capacityProgressbar.setAttribute("aria-valuenow", String(currentCount));
    els.capacityBarFill.style.width = `${ratio}%`;
    els.capacityBarFill.classList.toggle("bg-[#ef4444]", isAlert);
    els.capacityBarFill.classList.toggle("bg-[#10b981]", !isAlert);

    if (!isLive) {
      els.capacityStatusText.textContent = "Siaga";
      els.capacityStatusText.className = "text-xs font-semibold text-[#9aa5b4]";
    } else if (isAlert) {
      els.capacityStatusText.textContent = "Melebihi Batas";
      els.capacityStatusText.className = "text-xs font-semibold text-[#f87171]";
    } else {
      els.capacityStatusText.textContent = "Normal";
      els.capacityStatusText.className = "text-xs font-semibold text-[#34d399]";
    }

    els.monitorStage.classList.toggle("is-alert", isAlert);
    els.crowdAlertBanner.classList.toggle("hidden", !isAlert);
    if (isAlert) {
      els.crowdAlertText.textContent =
        `Peringatan kerumunan: ${currentCount} orang terdeteksi (batas ${safeLimit} orang).`;
      els.crowdAlertRatio.textContent = `${currentCount} / ${safeLimit}`;
    }
  }

  function applyStats(stats) {
    state.modelLoaded = Boolean(stats.model_loaded);

    if (!stats.model_loaded && stats.model_error) {
      els.modelErrorBanner.classList.remove("hidden");
      els.modelErrorText.textContent = stats.model_error;
    } else {
      els.modelErrorBanner.classList.add("hidden");
    }

    const serverReportsLive = stats.status === "LIVE";
    const isLive = state.browserLoopActive || serverReportsLive;
    const wasServerLive = state.activeMode === "server";
    state.isCameraLive = isLive;

    setStatusPill(els.headerStatusMobile, els.headerDotMobile, els.headerStatusTextMobile, isLive);
    setStatusPill(els.headerStatusDesktop, els.headerDotDesktop, els.headerStatusTextDesktop, isLive);
    setStatusPill(els.statsStatusPill, els.statsStatusDot, els.statsStatusLabel, isLive);

    els.statCurrentCount.textContent = String(stats.current_count ?? 0);
    els.statPeakCount.textContent = String(stats.peak_count ?? 0);
    els.statFps.textContent = Number(stats.fps ?? 0).toFixed(1);
    els.serverClock.textContent = stats.server_time || "";
    if (isLive && stats.source_label) {
      els.monitorSourceBadge.textContent = stats.source_label;
    }

    if (typeof stats.auto_capture_enabled === "boolean") {
      syncAutoCaptureUI(stats.auto_capture_enabled, false);
    }
    if (typeof stats.captured_faces_count === "number") {
      updateFaceCountDisplays(stats.captured_faces_count);
      if (stats.captured_faces_count !== state.lastKnownFaceCount) {
        state.lastKnownFaceCount = stats.captured_faces_count;
        fetchCapturedFaces(false);
      }
    }
    if (els.faceModelErrorBanner && els.faceModelErrorText) {
      const showFaceErr = stats.face_model_ready === false && Boolean(stats.face_model_error);
      els.faceModelErrorBanner.classList.toggle("hidden", !showFaceErr);
      if (showFaceErr) {
        els.faceModelErrorText.textContent = stats.face_model_error;
      }
    }

    updateCrowdUI(stats.current_count ?? 0, stats.capacity_limit ?? state.capacityLimit, isLive);

    if (!state.isConnecting && !state.browserLoopActive) {
      els.startCameraBtn.disabled = !state.modelLoaded || isLive;
      els.stopCameraBtn.disabled = !isLive;
      els.flipCameraBtn.disabled = !state.modelLoaded;

      if (serverReportsLive && stats.mode === "server") {
        state.activeMode = "server";
        if (!els.liveStreamImg.getAttribute("src")) {
          els.liveStreamImg.src = `/video_feed?t=${Date.now()}`;
        }
        setMonitorView("live-server");
      } else if (wasServerLive && !serverReportsLive) {
        state.activeMode = "offline";
        els.liveStreamImg.removeAttribute("src");
        if (stats.last_error) {
          setMonitorView("error", stats.last_error);
        } else {
          setMonitorView("offline");
        }
      }
    }

    updateDetectButtonState();
  }

  async function pollStats() {
    if (state.pollInFlight) return;
    state.pollInFlight = true;
    try {
      const response = await fetch("/api/stats", { cache: "no-store" });
      if (!response.ok) return;
      const data = await response.json();
      applyStats(data);
    } catch (_err) {
      els.liveActionFeedback.textContent = "Server tidak merespons.";
    } finally {
      state.pollInFlight = false;
    }
  }

  function formatLocalTimestamp() {
    const d = new Date();
    const pad = (n) => String(n).padStart(2, "0");
    return (
      `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ` +
      `${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
    );
  }

  function renderBrowserOverlay() {
    const video = els.browserVideo;
    const canvas = els.browserOverlayCanvas;
    if (!video.videoWidth || !video.videoHeight) return;

    if (canvas.width !== video.videoWidth || canvas.height !== video.videoHeight) {
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
    }

    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const scaleX = canvas.width / Math.max(1, state.browserFrameWidth);
    const scaleY = canvas.height / Math.max(1, state.browserFrameHeight);

    ctx.lineWidth = Math.max(2, Math.round(canvas.width / 420));
    ctx.font = `600 ${Math.max(13, Math.round(canvas.width / 70))}px Consolas, monospace`;

    for (const det of state.browserDetections) {
      const x1 = det.x1 * scaleX;
      const y1 = det.y1 * scaleY;
      const w = (det.x2 - det.x1) * scaleX;
      const h = (det.y2 - det.y1) * scaleY;

      ctx.strokeStyle = "#10b981";
      ctx.strokeRect(x1, y1, w, h);

      const label =
        det.track_id !== null && det.track_id !== undefined
          ? `ID:${det.track_id} person ${Number(det.conf).toFixed(2)}`
          : `person ${Number(det.conf).toFixed(2)}`;
      const textWidth = ctx.measureText(label).width;
      const boxH = 22;
      const ly = Math.max(0, y1 - boxH);

      ctx.fillStyle = "rgba(19, 23, 31, 0.88)";
      ctx.fillRect(x1, ly, textWidth + 12, boxH);
      ctx.strokeStyle = "#10b981";
      ctx.strokeRect(x1, ly, textWidth + 12, boxH);
      ctx.fillStyle = "#f4f6fa";
      ctx.fillText(label, x1 + 6, ly + 15);
    }

    const labelText =
      `${state.browserFacing === "environment" ? "Kamera Belakang" : "Kamera Depan"}  |  ${formatLocalTimestamp()}`;
    const osdW = ctx.measureText(labelText).width + 20;
    ctx.fillStyle = "rgba(11, 13, 17, 0.78)";
    ctx.fillRect(14, 14, osdW, 28);
    ctx.fillStyle = "#f4f6fa";
    ctx.fillText(labelText, 24, 33);
  }

  function stopBrowserTracks() {
    state.browserLoopActive = false;
    state.browserDetections = [];
    if (state.browserStream) {
      state.browserStream.getTracks().forEach((track) => track.stop());
      state.browserStream = null;
    }
    els.browserVideo.srcObject = null;
    const ctx = els.browserOverlayCanvas.getContext("2d");
    ctx.clearRect(0, 0, els.browserOverlayCanvas.width, els.browserOverlayCanvas.height);
  }

  async function runBrowserInferenceLoop() {
    const video = els.browserVideo;
    const capCanvas = state.captureCanvas;
    const capCtx = capCanvas.getContext("2d");

    while (state.browserLoopActive) {
      if (video.readyState >= 2 && video.videoWidth > 0) {
        const targetW = Math.min(480, video.videoWidth);
        const targetH = Math.max(1, Math.round((video.videoHeight / video.videoWidth) * targetW));
        capCanvas.width = targetW;
        capCanvas.height = targetH;
        capCtx.save();
        if (state.browserFacing === "user" && state.flipFrontCamera) {
          capCtx.translate(targetW, 0);
          capCtx.scale(-1, 1);
        }
        capCtx.drawImage(video, 0, 0, targetW, targetH);
        capCtx.restore();

        const blob = await new Promise((resolve) => capCanvas.toBlob(resolve, "image/jpeg", 0.68));
        if (!state.browserLoopActive) break;

        if (blob) {
          const formData = new FormData();
          formData.append("frame", blob, "frame.jpg");
          formData.append("confidence", state.confidence.toFixed(2));
          formData.append("capacity_limit", String(state.capacityLimit));
          formData.append("facing", state.browserFacing);

          try {
            const response = await fetch("/api/detect-frame", {
              method: "POST",
              body: formData,
            });
            if (response.ok && state.browserLoopActive) {
              const data = await response.json();
              if (data.ok) {
                state.browserDetections = data.detections || [];
                state.browserFrameWidth = data.width || targetW;
                state.browserFrameHeight = data.height || targetH;
                renderBrowserOverlay();
                if (data.stats) {
                  applyStats(data.stats);
                }
              }
            }
          } catch (_err) {
            // Skip frame on brief network hiccup.
          }
        }
      }
      await new Promise((resolve) => setTimeout(resolve, 140));
    }
  }

  async function startBrowserCamera(facing) {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      setMonitorView(
        "error",
        "Akses kamera browser tidak tersedia pada alamat ini. Buka melalui http://127.0.0.1:5000 atau pilih Kamera 1 / URL RTSP."
      );
      return;
    }

    stopBrowserTracks();
    state.browserFacing = facing;

    try {
      await fetch("/api/camera/stop", { method: "POST" });
    } catch (_err) {
      // Ignore if already offline.
    }

    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: { ideal: facing },
          width: { ideal: 1280 },
          height: { ideal: 720 },
        },
        audio: false,
      });

      state.browserStream = stream;
      els.browserVideo.srcObject = stream;
      els.browserVideo.classList.toggle(
        "video-flipped",
        facing === "user" && state.flipFrontCamera
      );
      await els.browserVideo.play();

      state.activeMode = "browser";
      state.isCameraLive = true;
      state.browserLoopActive = true;
      els.monitorSourceBadge.textContent = facing === "environment" ? "Kamera Belakang" : "Kamera Depan";
      setMonitorView("live-browser");
      els.liveActionFeedback.textContent = "";

      runBrowserInferenceLoop();
    } catch (err) {
      stopBrowserTracks();
      state.activeMode = "offline";
      state.isCameraLive = false;
      const reason =
        err && err.name === "NotAllowedError"
          ? "Izin kamera ditolak oleh browser. Aktifkan izin kamera lalu coba lagi."
          : err && err.name === "NotFoundError"
            ? "Kamera tidak ditemukan pada perangkat ini."
            : `Gagal membuka kamera browser (${err ? err.message : "kesalahan tidak dikenal"}).`;
      setMonitorView("error", reason);
    }
  }

  async function startServerCamera(source, offerBrowserRearFallback = false) {
    stopBrowserTracks();
    try {
      const response = await fetch("/api/camera/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          source,
          confidence: state.confidence,
          capacity_limit: state.capacityLimit,
        }),
      });
      const data = await response.json();

      if (!response.ok || !data.ok) {
        els.liveStreamImg.removeAttribute("src");
        state.activeMode = "offline";
        state.isCameraLive = false;
        setMonitorView("error", data.error || "Gagal memulai kamera.", offerBrowserRearFallback);
        return;
      }

      state.activeMode = "server";
      state.isCameraLive = true;
      els.liveStreamImg.src = `/video_feed?t=${Date.now()}`;
      setMonitorView("live-server");
      els.liveActionFeedback.textContent = "";
      if (data.stats) {
        state.isConnecting = false;
        applyStats(data.stats);
      }
    } catch (_err) {
      els.liveStreamImg.removeAttribute("src");
      state.activeMode = "offline";
      state.isCameraLive = false;
      setMonitorView("error", "Koneksi ke server terputus. Pastikan server Python sedang berjalan.");
    }
  }

  async function startCamera() {
    if (state.isConnecting || !state.modelLoaded) return;
    state.isConnecting = true;
    els.startCameraBtn.disabled = true;
    els.stopCameraBtn.disabled = true;
    els.flipCameraBtn.disabled = true;
    els.liveActionFeedback.textContent = "";
    setMonitorView("loading");

    setCapacityLimit(els.capacityLimitInput.value, false);
    const preset = els.cameraPresetSelect.value;

    try {
      if (preset === "browser:environment") {
        await startBrowserCamera("environment");
      } else if (preset === "browser:user") {
        await startBrowserCamera("user");
      } else if (preset === "server:0") {
        await startServerCamera("0", false);
      } else if (preset === "server:1") {
        await startServerCamera("1", true);
      } else {
        const customSource = els.cameraSourceInput.value.trim();
        if (!customSource) {
          setMonitorView("error", "Masukkan alamat RTSP atau path file MP4 terlebih dahulu.");
        } else {
          await startServerCamera(customSource, false);
        }
      }
    } finally {
      state.isConnecting = false;
      els.startCameraBtn.disabled = !state.modelLoaded || state.isCameraLive;
      els.stopCameraBtn.disabled = !state.isCameraLive;
      els.flipCameraBtn.disabled = !state.modelLoaded;
    }
  }

  async function stopCamera() {
    els.stopCameraBtn.disabled = true;
    els.liveStreamImg.removeAttribute("src");
    stopBrowserTracks();
    state.activeMode = "offline";
    state.isCameraLive = false;

    try {
      const response = await fetch("/api/camera/stop", { method: "POST" });
      const data = await response.json();
      setMonitorView("offline");
      els.liveActionFeedback.textContent = "";
      if (data.stats) {
        applyStats(data.stats);
      }
    } catch (_err) {
      setMonitorView("offline");
    } finally {
      els.startCameraBtn.disabled = !state.modelLoaded;
      els.stopCameraBtn.disabled = true;
      els.flipCameraBtn.disabled = !state.modelLoaded;
    }
  }

  async function flipCamera() {
    if (state.isConnecting || !state.modelLoaded) return;
    const current = els.cameraPresetSelect.value;
    let nextPreset = "server:1";

    if (current === "server:0") {
      nextPreset = "server:1";
    } else if (current === "server:1") {
      nextPreset = "server:0";
    } else if (current === "browser:environment") {
      nextPreset = "browser:user";
    } else if (current === "browser:user") {
      nextPreset = "browser:environment";
    } else {
      nextPreset = "browser:environment";
    }

    els.cameraPresetSelect.value = nextPreset;
    updatePresetUI();

    if (state.isCameraLive) {
      await stopCamera();
      await startCamera();
    } else {
      els.liveActionFeedback.textContent =
        nextPreset.includes("1") || nextPreset.includes("environment")
          ? "Dipilih: Kamera Belakang"
          : "Dipilih: Kamera Depan";
    }
  }

  async function resetPeakCount() {
    try {
      const response = await fetch("/api/stats/reset-peak", { method: "POST" });
      if (!response.ok) return;
      const data = await response.json();
      if (data.stats) {
        applyStats(data.stats);
      }
    } catch (_err) {
      // Ignore transient error.
    }
  }

  function formatBytes(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function showUploadError(message) {
    if (!message) {
      els.uploadErrorBox.classList.add("hidden");
      els.uploadErrorBox.textContent = "";
      return;
    }
    els.uploadErrorBox.textContent = message;
    els.uploadErrorBox.classList.remove("hidden");
  }

  function setUploadResultView(view) {
    els.uploadEmptyState.classList.toggle("hidden", view !== "empty");
    els.uploadEmptyState.classList.toggle("flex", view === "empty");
    els.uploadLoadingState.classList.toggle("hidden", view !== "loading");
    els.uploadLoadingState.classList.toggle("flex", view === "loading");
    els.uploadResultState.classList.toggle("hidden", view !== "result");
  }

  function updateDetectButtonState() {
    if (!els.detectImageBtn) return;
    els.detectImageBtn.disabled =
      !state.modelLoaded || !state.selectedFile || state.isUploading;
  }

  function clearSelectedThumb() {
    if (state.selectedThumbUrl) {
      URL.revokeObjectURL(state.selectedThumbUrl);
      state.selectedThumbUrl = null;
    }
    els.uploadThumbImg.removeAttribute("src");
    els.uploadThumbWrapper.classList.add("hidden");
    els.uploadIconBox.classList.remove("hidden");
  }

  function validateAndSelectFile(file) {
    showUploadError("");
    clearSelectedThumb();

    if (!file) {
      state.selectedFile = null;
      els.selectedFileLabel.textContent = "Belum ada file dipilih.";
      updateDetectButtonState();
      return;
    }

    const lowerName = file.name.toLowerCase();
    const validExt = ALLOWED_EXTS.some((ext) => lowerName.endsWith(ext));
    if (!validExt) {
      state.selectedFile = null;
      els.selectedFileLabel.textContent = "Format file tidak valid.";
      showUploadError("Format file harus JPG, JPEG, atau PNG.");
      updateDetectButtonState();
      return;
    }

    if (file.size > MAX_FILE_BYTES) {
      state.selectedFile = null;
      els.selectedFileLabel.textContent = "Ukuran file melebihi batas.";
      showUploadError("Ukuran gambar melebihi batas maksimal 16 MB.");
      updateDetectButtonState();
      return;
    }

    state.selectedFile = file;
    state.selectedThumbUrl = URL.createObjectURL(file);
    els.uploadThumbImg.src = state.selectedThumbUrl;
    els.uploadThumbWrapper.classList.remove("hidden");
    els.uploadIconBox.classList.add("hidden");
    els.selectedFileLabel.textContent = `${file.name} (${formatBytes(file.size)})`;
    updateDetectButtonState();
  }

  async function handleImageUpload(event) {
    event.preventDefault();
    if (!state.selectedFile || state.isUploading || !state.modelLoaded) return;

    showUploadError("");
    state.isUploading = true;
    updateDetectButtonState();
    els.uploadMetaBadge.textContent = "Memproses...";
    setUploadResultView("loading");

    const formData = new FormData();
    formData.append("image", state.selectedFile);
    formData.append("confidence", state.confidence.toFixed(2));

    try {
      const response = await fetch("/api/detect-image", {
        method: "POST",
        body: formData,
      });
      const data = await response.json();

      if (!response.ok || !data.ok) {
        setUploadResultView("empty");
        els.uploadMetaBadge.textContent = "";
        showUploadError(data.error || "Terjadi kesalahan saat memproses gambar.");
        return;
      }

      els.resultTotalCount.textContent = String(data.total_count);
      els.resultAvgConf.textContent =
        data.total_count > 0 ? `${Number(data.avg_confidence).toFixed(1)}%` : "0.0%";
      els.resultInferenceMs.textContent = `${data.inference_ms} ms`;

      if (data.width && data.height) {
        els.resultImagePreview.width = data.width;
        els.resultImagePreview.height = data.height;
      }
      els.resultImagePreview.src = `${data.image_url}?t=${Date.now()}`;
      els.resultImagePreview.alt =
        `Hasil deteksi: ${data.total_count} manusia terdeteksi pada ${state.selectedFile.name}`;
      els.downloadResultLink.href = data.download_url;
      els.downloadResultLink.setAttribute("download", data.filename || "hasil_deteksi.jpg");
      els.uploadMetaBadge.textContent = `${data.width}x${data.height}px`;

      setUploadResultView("result");
    } catch (_err) {
      setUploadResultView("empty");
      els.uploadMetaBadge.textContent = "";
      showUploadError("Tidak dapat menghubungi server saat mengunggah gambar.");
    } finally {
      state.isUploading = false;
      updateDetectButtonState();
    }
  }

  function resetUploadPanel() {
    els.uploadForm.reset();
    state.selectedFile = null;
    clearSelectedThumb();
    els.selectedFileLabel.textContent = "Belum ada file dipilih.";
    els.resultImagePreview.removeAttribute("src");
    els.uploadMetaBadge.textContent = "";
    showUploadError("");
    syncConfidenceUI(state.confidence);
    setUploadResultView("empty");
    updateDetectButtonState();
    els.browseFileBtn.focus();
  }

  function safeReadStorage(key, fallback) {
    try {
      const raw = window.localStorage.getItem(key);
      return raw === null ? fallback : JSON.parse(raw);
    } catch (_err) {
      return fallback;
    }
  }

  function safeWriteStorage(key, value) {
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch (_err) {
      // Ignore storage quota or privacy-mode errors.
    }
  }

  function updateFaceCountDisplays(count) {
    const safeCount = Math.max(0, Number(count) || 0);
    if (els.statUniqueFaces) els.statUniqueFaces.textContent = String(safeCount);
    if (els.galleryTotalBadge) els.galleryTotalBadge.textContent = String(safeCount);
    if (els.resetAllFacesBtn) els.resetAllFacesBtn.disabled = safeCount === 0;
  }

  function syncAutoCaptureUI(enabled, persistLocal = true) {
    state.autoCaptureEnabled = Boolean(enabled);
    const label = state.autoCaptureEnabled ? "ON" : "OFF";
    if (els.autoCaptureSwitch) {
      els.autoCaptureSwitch.setAttribute("aria-checked", String(state.autoCaptureEnabled));
    }
    if (els.autoCaptureStateText) {
      els.autoCaptureStateText.textContent = label;
    }
    if (els.galleryCaptureSwitch) {
      els.galleryCaptureSwitch.setAttribute("aria-checked", String(state.autoCaptureEnabled));
    }
    if (els.galleryCaptureStateText) {
      els.galleryCaptureStateText.textContent = label;
    }
    if (persistLocal) {
      safeWriteStorage(STORAGE_KEYS.captureEnabled, state.autoCaptureEnabled);
    }
  }

  async function toggleAutoCapture(explicitValue = null) {
    const nextValue = explicitValue === null ? !state.autoCaptureEnabled : Boolean(explicitValue);
    syncAutoCaptureUI(nextValue, true);
    try {
      const response = await fetch("/api/toggle_capture", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ enabled: nextValue }),
      });
      if (!response.ok) return;
      const data = await response.json();
      if (typeof data.enabled === "boolean") {
        syncAutoCaptureUI(data.enabled, true);
      }
    } catch (_err) {
      // Keep local preference; polling will reconcile.
    }
  }

  function setGalleryView(view, errorMsg = "") {
    if (els.galleryLoadingState) {
      els.galleryLoadingState.classList.toggle("hidden", view !== "loading");
      els.galleryLoadingState.classList.toggle("flex", view === "loading");
    }
    if (els.galleryErrorState) {
      els.galleryErrorState.classList.toggle("hidden", view !== "error");
      els.galleryErrorState.classList.toggle("flex", view === "error");
      if (view === "error" && els.galleryErrorMessage) {
        els.galleryErrorMessage.textContent = errorMsg || "Gagal memuat daftar wajah.";
      }
    }
    if (els.galleryEmptyState) {
      els.galleryEmptyState.classList.toggle("hidden", view !== "empty");
      els.galleryEmptyState.classList.toggle("flex", view === "empty");
    }
    if (els.galleryGrid) {
      els.galleryGrid.classList.toggle("hidden", view !== "grid");
    }
  }

  function renderGalleryFaces(faces) {
    state.capturedFaces = Array.isArray(faces) ? faces : [];
    updateFaceCountDisplays(state.capturedFaces.length);

    if (!els.galleryGrid) return;
    els.galleryGrid.innerHTML = "";

    if (state.capturedFaces.length === 0) {
      setGalleryView("empty");
      return;
    }

    const fragment = document.createDocumentFragment();
    state.capturedFaces.forEach((face) => {
      const card = document.createElement("article");
      card.className = "face-card";

      const imgWrap = document.createElement("div");
      imgWrap.className = "aspect-square w-full overflow-hidden bg-[#07090d]";

      const img = document.createElement("img");
      img.src = face.image_url;
      img.width = 240;
      img.height = 240;
      img.loading = "lazy";
      img.alt = `Wajah tertangkap ID ${face.track_id ?? "-"} pada ${face.timestamp || ""}`;
      img.className = "h-full w-full object-cover";
      imgWrap.appendChild(img);

      const body = document.createElement("div");
      body.className = "flex flex-1 flex-col gap-3 p-3";

      const meta = document.createElement("div");
      meta.className = "flex items-center justify-between gap-2 text-xs";

      const idTag = document.createElement("span");
      idTag.className = "rounded border border-[#262d3b] bg-[#13171f] px-2 py-0.5 font-telemetry font-semibold text-[#34d399]";
      idTag.textContent = face.track_id !== null && face.track_id !== undefined ? `ID #${face.track_id}` : "Wajah";

      const timeEl = document.createElement("span");
      timeEl.className = "truncate font-telemetry text-[#bcc5d3]";
      timeEl.textContent = face.timestamp || "-";

      meta.appendChild(idTag);
      meta.appendChild(timeEl);

      const actions = document.createElement("div");
      actions.className = "mt-auto grid grid-cols-2 gap-2";

      const downloadLink = document.createElement("a");
      downloadLink.href = face.download_url || face.image_url;
      downloadLink.setAttribute("download", face.filename || "wajah.jpg");
      downloadLink.className = "btn-base btn-secondary px-2 text-xs";
      downloadLink.textContent = "Unduh";

      const deleteBtn = document.createElement("button");
      deleteBtn.type = "button";
      deleteBtn.className = "btn-base btn-danger px-2 text-xs";
      deleteBtn.textContent = "Hapus";
      deleteBtn.addEventListener("click", () => deleteSingleFace(face.id, deleteBtn));

      actions.appendChild(downloadLink);
      actions.appendChild(deleteBtn);

      body.appendChild(meta);
      body.appendChild(actions);

      card.appendChild(imgWrap);
      card.appendChild(body);
      fragment.appendChild(card);
    });

    els.galleryGrid.appendChild(fragment);
    setGalleryView("grid");
  }

  async function fetchCapturedFaces(showLoading = false) {
    if (state.galleryFetchInFlight) return;
    state.galleryFetchInFlight = true;
    if (showLoading && state.capturedFaces.length === 0) {
      setGalleryView("loading");
    }

    try {
      const response = await fetch("/api/captured_faces", { cache: "no-store" });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const data = await response.json();
      if (!data.ok) {
        throw new Error(data.error || "Gagal memuat galeri wajah.");
      }
      state.lastKnownFaceCount = data.total_unique ?? (data.faces ? data.faces.length : 0);
      safeWriteStorage(STORAGE_KEYS.capturedFaces, data.faces || []);
      renderGalleryFaces(data.faces || []);
      if (typeof data.enabled === "boolean") {
        syncAutoCaptureUI(data.enabled, true);
      }
    } catch (err) {
      if (state.capturedFaces.length === 0) {
        setGalleryView("error", err ? err.message : "Gagal memuat daftar wajah.");
      }
    } finally {
      state.galleryFetchInFlight = false;
    }
  }

  async function deleteSingleFace(faceId, btnEl) {
    if (btnEl) btnEl.disabled = true;
    try {
      const response = await fetch(`/api/captured_faces/${encodeURIComponent(faceId)}`, {
        method: "DELETE",
      });
      if (!response.ok) {
        if (btnEl) btnEl.disabled = false;
        return;
      }
      const nextFaces = state.capturedFaces.filter((f) => f.id !== faceId);
      state.lastKnownFaceCount = nextFaces.length;
      safeWriteStorage(STORAGE_KEYS.capturedFaces, nextFaces);
      renderGalleryFaces(nextFaces);
    } catch (_err) {
      if (btnEl) btnEl.disabled = false;
    }
  }

  async function clearAllCapturedFaces() {
    if (els.confirmResetDialogBtn) els.confirmResetDialogBtn.disabled = true;
    try {
      const response = await fetch("/api/captured_faces", { method: "DELETE" });
      if (!response.ok) return;
      state.lastKnownFaceCount = 0;
      try {
        window.localStorage.removeItem(STORAGE_KEYS.capturedFaces);
      } catch (_err) {
        // Ignore storage errors.
      }
      renderGalleryFaces([]);
      if (els.confirmResetDialog && els.confirmResetDialog.open) {
        els.confirmResetDialog.close();
      }
    } finally {
      if (els.confirmResetDialogBtn) els.confirmResetDialogBtn.disabled = false;
    }
  }

  function syncFlipFrontUI(enabled, syncServer = true) {
    state.flipFrontCamera = Boolean(enabled);
    if (els.flipFrontSwitch) {
      els.flipFrontSwitch.setAttribute("aria-checked", String(state.flipFrontCamera));
    }
    if (els.flipFrontStateText) {
      els.flipFrontStateText.textContent = state.flipFrontCamera ? "ON" : "OFF";
    }
    if (els.browserVideo) {
      els.browserVideo.classList.toggle(
        "video-flipped",
        state.activeMode === "browser" && state.browserFacing === "user" && state.flipFrontCamera
      );
    }
    safeWriteStorage(STORAGE_KEYS.flipFrontCamera, state.flipFrontCamera);
    if (syncServer) {
      scheduleConfigSync({ flip_front_camera: state.flipFrontCamera });
    }
  }

  function setupControls() {
    bind(els.startCameraBtn, "click", startCamera);
    bind(els.retryCameraBtn, "click", startCamera);
    bind(els.stopCameraBtn, "click", stopCamera);
    bind(els.flipCameraBtn, "click", flipCamera);
    bind(els.resetPeakBtn, "click", resetPeakCount);
    bind(els.autoCaptureSwitch, "click", () => toggleAutoCapture());
    bind(els.galleryCaptureSwitch, "click", () => toggleAutoCapture());
    bind(els.flipFrontSwitch, "click", () => syncFlipFrontUI(!state.flipFrontCamera, true));
    bind(els.retryGalleryBtn, "click", () => fetchCapturedFaces(true));

    bind(els.resetAllFacesBtn, "click", () => {
      if (els.confirmResetDialog && typeof els.confirmResetDialog.showModal === "function") {
        els.confirmResetDialog.showModal();
      } else if (window.confirm("Hapus semua foto wajah dan reset data anti-duplikat?")) {
        clearAllCapturedFaces();
      }
    });
    bind(els.cancelResetDialogBtn, "click", () => {
      if (els.confirmResetDialog && els.confirmResetDialog.open) {
        els.confirmResetDialog.close();
      }
    });
    bind(els.confirmResetDialogBtn, "click", clearAllCapturedFaces);

    bind(els.fallbackBrowserRearBtn, "click", async () => {
      if (els.cameraPresetSelect) {
        els.cameraPresetSelect.value = "browser:environment";
        updatePresetUI();
      }
      await startCamera();
    });

    bind(els.cameraPresetSelect, "change", () => {
      updatePresetUI();
      if (els.cameraPresetSelect.value === "custom" && els.cameraSourceInput) {
        els.cameraSourceInput.focus();
      }
    });

    const onConfidenceInput = (event) => {
      syncConfidenceUI(parseFloat(event.target.value));
      scheduleConfigSync({ confidence: state.confidence });
    };
    bind(els.liveConfidenceSlider, "input", onConfidenceInput);
    bind(els.uploadConfidenceSlider, "input", onConfidenceInput);

    bind(els.capacityDecBtn, "click", () => setCapacityLimit(state.capacityLimit - 1, true));
    bind(els.capacityIncBtn, "click", () => setCapacityLimit(state.capacityLimit + 1, true));

    bind(els.capacityLimitInput, "input", () => {
      const parsed = parseInt(els.capacityLimitInput.value, 10);
      if (Number.isNaN(parsed) || parsed < 1) return;
      state.capacityLimit = Math.min(1000, parsed);
      els.statCapacityDisplay.textContent = String(state.capacityLimit);
      scheduleConfigSync({ capacity_limit: state.capacityLimit });
    });

    bind(els.capacityLimitInput, "blur", () => {
      setCapacityLimit(els.capacityLimitInput.value, true);
    });

    bind(els.browseFileBtn, "click", () => {
      if (els.imageFileInput) els.imageFileInput.click();
    });

    bind(els.imageFileInput, "change", (event) => {
      const file = event.target.files && event.target.files[0];
      validateAndSelectFile(file || null);
    });

    if (els.uploadDropzone) {
      ["dragenter", "dragover"].forEach((evtName) => {
        els.uploadDropzone.addEventListener(evtName, (event) => {
          event.preventDefault();
          event.stopPropagation();
          els.uploadDropzone.classList.add("is-dragover");
        });
      });

      ["dragleave", "drop"].forEach((evtName) => {
        els.uploadDropzone.addEventListener(evtName, (event) => {
          event.preventDefault();
          event.stopPropagation();
          els.uploadDropzone.classList.remove("is-dragover");
        });
      });

      els.uploadDropzone.addEventListener("drop", (event) => {
        const files = event.dataTransfer && event.dataTransfer.files;
        if (files && files.length > 0) {
          validateAndSelectFile(files[0]);
        }
      });
    }

    bind(els.uploadForm, "submit", handleImageUpload);
    bind(els.resetUploadBtn, "click", resetUploadPanel);
  }

  function init() {
    setupTabs();
    setupControls();
    activateTab("live");
    updatePresetUI();
    syncConfidenceUI(parseFloat(els.liveConfidenceSlider?.value) || 0.75);
    setCapacityLimit(els.capacityLimitInput?.value || 10, false);

    // Hydrate gallery and toggle immediately from localStorage before server sync.
    const cachedFaces = safeReadStorage(STORAGE_KEYS.capturedFaces, null);
    if (Array.isArray(cachedFaces) && cachedFaces.length > 0) {
      renderGalleryFaces(cachedFaces);
    }
    const savedCapturePref = safeReadStorage(STORAGE_KEYS.captureEnabled, null);
    if (typeof savedCapturePref === "boolean") {
      toggleAutoCapture(savedCapturePref);
    }
    const savedFlipFront = safeReadStorage(STORAGE_KEYS.flipFrontCamera, true);
    syncFlipFrontUI(typeof savedFlipFront === "boolean" ? savedFlipFront : true, true);

    fetchCapturedFaces(true);
    pollStats();
    setInterval(pollStats, POLL_INTERVAL_MS);
  }

  init();
})();
