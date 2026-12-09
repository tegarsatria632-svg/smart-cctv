DASHBOARD_CSS = """
:host {
  display: block;
  width: 100%;
  color: #f4f6fa;
  font-family: "Segoe UI Variable Text", "Segoe UI", system-ui, -apple-system, sans-serif;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}

*,
*::before,
*::after {
  box-sizing: border-box;
}

[hidden],
.hidden {
  display: none !important;
}

a[href],
button:not(:disabled),
select:not(:disabled),
label[for],
[role="tab"],
input[type="range"]:not(:disabled) {
  cursor: pointer;
}

button:disabled,
input:disabled,
select:disabled {
  cursor: not-allowed;
}

:focus-visible {
  outline: 2px solid #34d399;
  outline-offset: 2px;
}

.app-shell {
  min-height: 88vh;
  background-color: #0b0d11;
  color: #f4f6fa;
  display: flex;
  flex-direction: column;
  border-radius: 8px;
}

.font-telemetry {
  font-family: "Cascadia Mono", "Consolas", ui-monospace, SFMono-Regular, monospace;
  font-variant-numeric: tabular-nums;
}

.app-header {
  border-bottom: 1px solid #262d3b;
  background-color: #0e1117;
}

.header-inner {
  max-width: 80rem;
  margin: 0 auto;
  padding: 0.75rem 1rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.header-brand-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.brand-wrap {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  min-width: 0;
}

.brand-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 6px;
  border: 1px solid #6e7b8f;
  background-color: #1b212c;
  color: #34d399;
}

.brand-title {
  margin: 0;
  font-size: 1.0625rem;
  font-weight: 600;
  letter-spacing: -0.01em;
  color: #f4f6fa;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.header-nav-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.mode-nav {
  width: 100%;
}

.mode-switcher {
  background-color: #0d1016;
  border: 1px solid #262d3b;
  border-radius: 8px;
  padding: 4px;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px;
}

.mode-tab {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  min-height: 44px;
  padding: 0.5rem 1rem;
  border-radius: 6px;
  border: 1px solid transparent;
  background-color: transparent;
  color: #bcc5d3;
  font-family: inherit;
  font-size: 0.9375rem;
  font-weight: 600;
  transition: background-color 120ms ease, border-color 120ms ease, color 120ms ease;
}

.tab-count-badge {
  border-radius: 4px;
  background-color: #1b212c;
  padding: 0.1rem 0.4rem;
  font-size: 0.7rem;
  color: #34d399;
}

.toggle-switch {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.6rem;
  min-height: 44px;
  padding: 0.375rem 0.625rem;
  border-radius: 6px;
  border: 1px solid #6e7b8f;
  background-color: #1b212c;
  color: #f4f6fa;
  font-family: inherit;
  font-size: 0.8125rem;
  font-weight: 600;
  transition: background-color 120ms ease, border-color 120ms ease;
}

.toggle-switch:hover:not(:disabled) {
  border-color: #9aa5b4;
}

.toggle-switch[aria-checked="true"] {
  border-color: #10b981;
  background-color: #064e3b;
  color: #ecfdf5;
}

.toggle-track {
  position: relative;
  width: 38px;
  height: 22px;
  border-radius: 9999px;
  background-color: #31394a;
  border: 1px solid #6e7b8f;
  flex-shrink: 0;
}

.toggle-switch[aria-checked="true"] .toggle-track {
  background-color: #10b981;
  border-color: #10b981;
}

.toggle-thumb {
  position: absolute;
  top: 2px;
  left: 2px;
  width: 16px;
  height: 16px;
  border-radius: 9999px;
  background-color: #f4f6fa;
  transition: transform 120ms ease;
}

.toggle-switch[aria-checked="true"] .toggle-thumb {
  transform: translateX(16px);
  background-color: #052e16;
}

.unique-faces-well {
  margin-top: 0.75rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.75rem;
}

.unique-faces-val {
  margin: 0.15rem 0 0;
  font-size: 1.35rem;
  font-weight: 700;
  color: #34d399;
}

.toggle-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  border-top: 1px solid #262d3b;
  padding-top: 0.85rem;
}

.gallery-head-left {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
}

.gallery-head-actions {
  display: flex;
  flex-direction: column;
  gap: 0.625rem;
}

.gallery-count-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  border-radius: 6px;
  border: 1px solid #10b981;
  background-color: #064e3b;
  padding: 0.25rem 0.65rem;
  font-size: 0.75rem;
  font-weight: 600;
  color: #ecfdf5;
}

.gallery-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 1rem;
}

.face-card {
  background-color: #0d1016;
  border: 1px solid #262d3b;
  border-radius: 8px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.face-img-wrap {
  aspect-ratio: 1 / 1;
  width: 100%;
  overflow: hidden;
  background-color: #07090d;
}

.face-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}

.face-card-body {
  display: flex;
  flex: 1;
  flex-direction: column;
  gap: 0.75rem;
  padding: 0.75rem;
}

.face-meta-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  font-size: 0.75rem;
}

.face-id-tag {
  border-radius: 4px;
  border: 1px solid #262d3b;
  background-color: #13171f;
  padding: 0.15rem 0.45rem;
  font-weight: 600;
  color: #34d399;
  flex-shrink: 0;
}

.face-time {
  color: #bcc5d3;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.face-card-actions {
  margin-top: auto;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.5rem;
}

.confirm-dialog {
  max-width: 420px;
  width: calc(100% - 2rem);
  padding: 0;
  border: 1px solid #ef4444;
  border-radius: 8px;
  background-color: #13171f;
  color: #f4f6fa;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.7);
}

.confirm-dialog::backdrop {
  background-color: rgba(5, 7, 10, 0.78);
}

.dialog-body {
  padding: 1.25rem;
}

.dialog-actions {
  margin-top: 1.25rem;
  display: flex;
  flex-direction: column-reverse;
  gap: 0.625rem;
}

.mode-tab:hover {
  color: #f4f6fa;
  background-color: #1b212c;
}

.mode-tab[aria-selected="true"] {
  background-color: #065f46;
  color: #ecfdf5;
  border-color: #10b981;
}

.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  border-radius: 4px;
  padding: 0.375rem 0.65rem;
  font-size: 0.75rem;
  font-weight: 600;
  flex-shrink: 0;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 9999px;
}

.status-tag-live {
  background-color: #7f1d1d;
  color: #fecaca;
  border: 1px solid #ef4444;
}

.status-tag-live .status-dot {
  background-color: #ef4444;
}

.status-tag-offline {
  background-color: #1b212c;
  color: #bcc5d3;
  border: 1px solid #6e7b8f;
}

.status-tag-offline .status-dot {
  background-color: #9aa5b4;
}

.desktop-only {
  display: none;
}

.mobile-only {
  display: inline-flex;
}

.main-area {
  width: 100%;
  max-width: 80rem;
  margin: 0 auto;
  padding: 1.25rem 1rem;
  flex: 1;
}

.model-error-banner {
  margin-bottom: 1.25rem;
  border-radius: 8px;
  border: 1px solid #ef4444;
  background-color: #450a0a;
  padding: 0.75rem 1rem;
  font-size: 0.875rem;
  color: #fecaca;
}

.live-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 1.25rem;
  align-items: start;
}

.rack-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 1.25rem;
}

.panel-console {
  background-color: #13171f;
  border: 1px solid #262d3b;
  border-radius: 8px;
  box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.035);
  overflow: hidden;
}

.panel-pad {
  padding: 1.125rem;
}

.panel-head-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  border-bottom: 1px solid #262d3b;
  background-color: #0e1117;
  padding: 0.625rem 1rem;
  font-size: 0.75rem;
}

.source-badge {
  border-radius: 4px;
  border: 1px solid #6e7b8f;
  background-color: #1b212c;
  padding: 0.15rem 0.625rem;
  font-weight: 600;
  color: #f4f6fa;
}

.clock-text {
  color: #bcc5d3;
}

.cctv-frame {
  position: relative;
  margin: 0.875rem;
  aspect-ratio: 16 / 9;
  background-color: #07090d;
  border: 1px solid #262d3b;
  border-radius: 6px;
  overflow: hidden;
}

.cctv-frame.is-live {
  border-color: #059669;
}

.cctv-frame.is-alert {
  border-color: #ef4444;
}

.reticle-corner {
  position: absolute;
  width: 14px;
  height: 14px;
  pointer-events: none;
  z-index: 15;
  border-color: rgba(154, 165, 180, 0.68);
  border-style: solid;
  border-width: 0;
}

.cctv-frame.is-live .reticle-corner {
  border-color: #34d399;
}

.cctv-frame.is-alert .reticle-corner {
  border-color: #f87171;
}

.reticle-tl { top: 10px; left: 10px; border-top-width: 2px; border-left-width: 2px; }
.reticle-tr { top: 10px; right: 10px; border-top-width: 2px; border-right-width: 2px; }
.reticle-bl { bottom: 10px; left: 10px; border-bottom-width: 2px; border-left-width: 2px; }
.reticle-br { bottom: 10px; right: 10px; border-bottom-width: 2px; border-right-width: 2px; }

.crowd-alert-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  z-index: 25;
  background-color: #991b1b;
  color: #ffffff;
  border-bottom: 2px solid #ef4444;
  padding: 0.625rem 0.875rem;
  box-shadow: 0 4px 14px rgba(0, 0, 0, 0.55);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.crowd-alert-left {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.875rem;
  font-weight: 600;
}

.crowd-alert-ratio {
  flex-shrink: 0;
  border-radius: 4px;
  background-color: #7f1d1d;
  padding: 0.15rem 0.5rem;
  font-size: 0.75rem;
  font-weight: 600;
}

.camera-stage-layer {
  position: relative;
  width: 100%;
  height: 100%;
  background-color: #07090d;
}

.camera-video {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.camera-video.is-flipped {
  transform: scaleX(-1);
}

.camera-canvas {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: contain;
  pointer-events: none;
}

.state-center {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.65rem;
  padding: 1.5rem;
  text-align: center;
}

.state-error-bg {
  background-color: #1a0a0c;
}

.state-icon-box {
  width: 48px;
  height: 48px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  border: 1px solid #6e7b8f;
  background-color: #13171f;
  color: #9aa5b4;
}

.state-icon-error {
  border-color: #ef4444;
  background-color: #450a0a;
  color: #fca5a5;
}

.state-title {
  margin: 0;
  font-size: 1rem;
  font-weight: 600;
  color: #f4f6fa;
}

.state-desc {
  margin: 0;
  max-width: 28rem;
  font-size: 0.875rem;
  color: #bcc5d3;
}

.state-desc-err {
  color: #fecaca;
}

.monitor-action-bar {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  border-top: 1px solid #262d3b;
  background-color: #0e1117;
  padding: 0.875rem 1rem;
}

.action-btn-group {
  display: flex;
  flex-direction: column;
  gap: 0.625rem;
}

.btn-base {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.5rem;
  min-height: 44px;
  min-width: 44px;
  padding: 0.625rem 1rem;
  border-radius: 6px;
  font-family: inherit;
  font-size: 0.9375rem;
  font-weight: 600;
  line-height: 1.25;
  text-decoration: none;
  border: 1px solid transparent;
  transition: background-color 120ms ease, border-color 120ms ease, transform 80ms ease;
}

.btn-base:active:not(:disabled) {
  transform: translateY(1px);
}

.btn-primary {
  background-color: #10b981;
  color: #052e16;
  border-color: #10b981;
}

.btn-primary:hover:not(:disabled) {
  background-color: #059669;
  border-color: #059669;
  color: #ffffff;
}

.btn-danger {
  background-color: #b91c1c;
  color: #ffffff;
  border-color: #b91c1c;
}

.btn-danger:hover:not(:disabled) {
  background-color: #dc2626;
  border-color: #dc2626;
}

.btn-secondary {
  background-color: #1b212c;
  color: #f4f6fa;
  border-color: #6e7b8f;
}

.btn-secondary:hover:not(:disabled) {
  background-color: #252d3c;
  border-color: #9aa5b4;
}

.btn-base:disabled {
  background-color: #1a1f29;
  color: #9aa5b4;
  border-color: #31394a;
  opacity: 0.72;
}

.btn-full {
  width: 100%;
}

.btn-compact {
  padding: 0.45rem 0.75rem;
  font-size: 0.75rem;
}

.feedback-line {
  margin: 0;
  font-size: 0.75rem;
  color: #bcc5d3;
}

.section-heading {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 600;
  color: #f4f6fa;
}

.section-head-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.instrument-well {
  background-color: #0d1016;
  border: 1px solid #262d3b;
  border-radius: 6px;
  padding: 1rem;
}

.count-well {
  margin-top: 1rem;
}

.well-top-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.5rem;
}

.label-sm {
  font-size: 0.75rem;
  font-weight: 500;
  color: #bcc5d3;
}

.label-muted {
  font-size: 0.75rem;
  color: #9aa5b4;
}

.count-number-row {
  margin-top: 0.5rem;
  display: flex;
  align-items: baseline;
  gap: 0.625rem;
}

.monitor-count-display {
  font-size: clamp(2.65rem, 5vw, 3.25rem);
  font-weight: 700;
  line-height: 1;
  color: #f4f6fa;
}

.capacity-track {
  margin-top: 0.75rem;
  height: 10px;
  width: 100%;
  overflow: hidden;
  border-radius: 4px;
  background-color: #1b212c;
}

.capacity-fill {
  height: 100%;
  width: 0%;
  background-color: #10b981;
  transition: width 180ms ease;
}

.capacity-fill.is-alert {
  background-color: #ef4444;
}

.mini-stats-grid {
  margin: 1rem 0 0;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0.75rem;
}

.mini-stat-box {
  background-color: #0d1016;
  border: 1px solid #262d3b;
  border-radius: 6px;
  padding: 0.75rem;
}

.mini-stat-box dt {
  font-size: 0.75rem;
  color: #9aa5b4;
}

.mini-stat-val-row {
  margin-top: 0.4rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.mini-stat-box dd {
  margin: 0;
  font-size: 1.5rem;
  font-weight: 600;
  color: #f4f6fa;
}

.settings-stack {
  margin-top: 1rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.field-label {
  display: block;
  margin-bottom: 0.375rem;
  font-size: 0.75rem;
  font-weight: 500;
  color: #bcc5d3;
}

.control-input {
  width: 100%;
  min-height: 44px;
  padding: 0.625rem 0.75rem;
  background-color: #1b212c;
  color: #f4f6fa;
  border: 1px solid #6e7b8f;
  border-radius: 6px;
  font-family: inherit;
  font-size: 0.9375rem;
}

select.control-input {
  padding-right: 2.25rem;
  background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='16' height='16' fill='none' stroke='%23BCC5D3' stroke-width='2' viewBox='0 0 16 16'%3E%3Cpath d='M4 6l4 4 4-4'/%3E%3C/svg%3E");
  background-repeat: no-repeat;
  background-position: right 0.75rem center;
  appearance: none;
}

select.control-input option {
  background-color: #13171f;
  color: #f4f6fa;
}

.stepper-row {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.stepper-input {
  text-align: center;
}

.fixed-conf-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
  border-top: 1px solid #262d3b;
  padding-top: 0.75rem;
}

.conf-pill {
  border-radius: 4px;
  border: 1px solid #6e7b8f;
  background-color: #1b212c;
  padding: 0.2rem 0.6rem;
  font-size: 0.75rem;
  font-weight: 600;
  color: #34d399;
}

/* Upload tab layout */
.upload-header-row {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1.25rem;
}

.upload-page-title {
  margin: 0;
  font-size: 1.125rem;
  font-weight: 600;
  color: #f4f6fa;
}

.upload-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 1.25rem;
  align-items: start;
}

.dropzone-area {
  border: 2px dashed #6e7b8f;
  border-radius: 8px;
  background-color: #0d1016;
  padding: 1.25rem;
  text-align: center;
  transition: border-color 120ms ease, background-color 120ms ease;
}

.dropzone-area.is-dragover {
  border-color: #10b981;
  background-color: #0c1f1a;
}

.thumb-wrap {
  margin-bottom: 0.75rem;
  overflow: hidden;
  border-radius: 6px;
  border: 1px solid #262d3b;
  background-color: #07090d;
}

.thumb-img {
  display: block;
  margin: 0 auto;
  max-height: 160px;
  width: 100%;
  object-fit: contain;
}

.upload-icon-box {
  margin: 0 auto;
  width: 44px;
  height: 44px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  border: 1px solid #6e7b8f;
  background-color: #13171f;
  color: #34d399;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  border: 0;
}

.conf-range {
  -webkit-appearance: none;
  appearance: none;
  width: 100%;
  height: 44px;
  background: transparent;
}

.conf-range::-webkit-slider-runnable-track {
  height: 6px;
  border-radius: 3px;
  background: #262d3b;
  border: 1px solid #6e7b8f;
}

.conf-range::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  margin-top: -8px;
  border-radius: 4px;
  background: #10b981;
  border: 2px solid #052e16;
}

.conf-range::-moz-range-track {
  height: 6px;
  border-radius: 3px;
  background: #262d3b;
  border: 1px solid #6e7b8f;
}

.conf-range::-moz-range-thumb {
  width: 20px;
  height: 20px;
  border-radius: 4px;
  background: #10b981;
  border: 2px solid #052e16;
}

.range-bounds {
  display: flex;
  justify-content: space-between;
  font-size: 0.75rem;
  color: #9aa5b4;
}

.upload-error-box {
  border-radius: 6px;
  border: 1px solid #ef4444;
  background-color: #450a0a;
  padding: 0.625rem 0.875rem;
  font-size: 0.75rem;
  color: #fecaca;
}

.result-metrics-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 0.75rem;
  margin-bottom: 1rem;
}

.result-metric-val {
  margin: 0.25rem 0 0;
  font-size: 1.5rem;
  font-weight: 700;
  color: #f4f6fa;
}

.result-metric-emerald {
  color: #34d399;
}

.result-frame {
  margin: 0 0 1rem;
  aspect-ratio: auto;
  min-height: 320px;
  padding: 0.5rem;
}

.result-img {
  display: block;
  margin: 0 auto;
  max-height: 520px;
  width: 100%;
  object-fit: contain;
  background-color: #07090d;
}

.result-actions-row {
  display: flex;
  flex-direction: column;
  gap: 0.625rem;
}

.loading-spinner {
  width: 28px;
  height: 28px;
  border: 3px solid #262d3b;
  border-top-color: #34d399;
  border-radius: 9999px;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.app-footer {
  margin-top: auto;
  border-top: 1px solid #262d3b;
  background-color: #0e1117;
}

.footer-inner {
  max-width: 80rem;
  margin: 0 auto;
  padding: 0.75rem 1rem;
  font-size: 0.75rem;
  color: #9aa5b4;
}

.status-normal { color: #34d399; }
.status-alert { color: #f87171; }
.status-idle { color: #9aa5b4; }

@media (min-width: 640px) {
  .header-inner {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
    padding: 0.75rem 1.5rem;
  }
  .mode-nav {
    width: auto;
  }
  .mode-switcher {
    display: inline-flex;
  }
  .mode-tab {
    padding: 0.5rem 1rem;
    font-size: 0.9375rem;
  }
  .gallery-head-actions {
    flex-direction: row;
    align-items: center;
  }
  .gallery-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .dialog-actions {
    flex-direction: row;
    justify-content: flex-end;
  }
  .mobile-only {
    display: none;
  }
  .desktop-only {
    display: inline-flex;
  }
  .main-area {
    padding: 1.5rem;
  }
  .cctv-frame {
    margin: 1rem;
  }
  .monitor-action-bar {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }
  .action-btn-group {
    flex-direction: row;
    flex-wrap: wrap;
    align-items: center;
  }
  .rack-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .upload-header-row {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }
  .result-metrics-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  .result-actions-row {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }
  .footer-inner {
    padding: 0.75rem 1.5rem;
  }
}

@media (min-width: 1024px) {
  .live-grid {
    grid-template-columns: minmax(0, 1fr) 356px;
  }
  .rack-grid {
    grid-template-columns: minmax(0, 1fr);
  }
  .upload-grid {
    grid-template-columns: 360px minmax(0, 1fr);
  }
  .gallery-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
"""

DASHBOARD_HTML = """
<div class="app-shell">
  <header class="app-header">
    <div class="header-inner">
      <div class="header-brand-row">
        <div class="brand-wrap">
          <span class="brand-icon" aria-hidden="true">
            <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.75">
              <path d="M2 6V3h3M15 3h3v3M18 14v3h-3M5 17H2v-3" />
              <circle cx="10" cy="8" r="2.25" />
              <path d="M6.2 14.5c.6-2 2.1-3 3.8-3s3.2 1 3.8 3" />
            </svg>
          </span>
          <h1 class="brand-title">SmartCCTV Counter</h1>
        </div>

        <div id="header-status-mobile" class="status-pill font-telemetry status-tag-offline mobile-only" aria-live="polite">
          <span class="status-dot" aria-hidden="true"></span>
          <span id="header-status-text-mobile">OFFLINE</span>
        </div>
      </div>

      <div class="header-nav-row">
        <nav aria-label="Mode Pemantauan" class="mode-nav">
          <div role="tablist" aria-label="Pilihan Mode Pemantauan" class="mode-switcher">
            <button type="button" id="tab-live" role="tab" aria-selected="true" aria-controls="panel-live" tabindex="0" class="mode-tab">
              <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
                <rect x="1.5" y="3.5" width="9.5" height="9" rx="1.5" />
                <path d="M11 6.5l3.5-2v7L11 9.5" />
              </svg>
              <span>Live CCTV</span>
            </button>
            <button type="button" id="tab-upload" role="tab" aria-selected="false" aria-controls="panel-upload" tabindex="-1" class="mode-tab">
              <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
                <path d="M8 10.5V2.5M5 5.5L8 2.5l3 3" />
                <path d="M2.5 11v2a1 1 0 0 0 1 1h9a1 1 0 0 0 1-1v-2" />
              </svg>
              <span>Upload Gambar</span>
            </button>
          </div>
        </nav>

        <div id="header-status-desktop" class="status-pill font-telemetry status-tag-offline desktop-only" aria-live="polite">
          <span class="status-dot" aria-hidden="true"></span>
          <span id="header-status-text-desktop">OFFLINE</span>
        </div>
      </div>
    </div>
  </header>

  <main class="main-area">
    <div id="model-error-banner" role="alert" class="model-error-banner hidden">
      <strong>Deteksi tidak tersedia:</strong>
      <span id="model-error-text"></span>
    </div>

    <section id="panel-live" role="tabpanel" aria-labelledby="tab-live" class="live-grid">
      <div class="panel-console">
        <div class="panel-head-bar">
          <span id="monitor-source-badge" class="source-badge font-telemetry">Kamera Otomatis</span>
          <span id="server-clock" class="clock-text font-telemetry">--:--:--</span>
        </div>

        <div id="monitor-stage" class="cctv-frame">
          <span class="reticle-corner reticle-tl" aria-hidden="true"></span>
          <span class="reticle-corner reticle-tr" aria-hidden="true"></span>
          <span class="reticle-corner reticle-bl" aria-hidden="true"></span>
          <span class="reticle-corner reticle-br" aria-hidden="true"></span>

          <div id="crowd-alert-banner" role="alert" aria-live="assertive" class="crowd-alert-overlay hidden">
            <div class="crowd-alert-left">
              <svg width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">
                <path d="M9 2L1.5 15.5h15L9 2z" />
                <path d="M9 7v3.5M9 13h.01" />
              </svg>
              <span id="crowd-alert-text">Peringatan kerumunan.</span>
            </div>
            <span id="crowd-alert-ratio" class="crowd-alert-ratio font-telemetry">0 / 10</span>
          </div>

          <div id="browser-camera-layer" class="camera-stage-layer hidden">
            <video id="browser-video" width="1280" height="720" autoplay playsinline muted class="camera-video"></video>
            <canvas id="browser-overlay-canvas" width="1280" height="720" class="camera-canvas" aria-hidden="true"></canvas>
          </div>

          <div id="camera-offline-state" class="state-center">
            <div class="state-icon-box" aria-hidden="true">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6">
                <rect x="2" y="5" width="14" height="14" rx="2" />
                <path d="M16 10l6-3.5v11L16 14" />
                <path d="M3 3l18 18" />
              </svg>
            </div>
            <h2 class="state-title">Kamera Belum Aktif</h2>
            <p class="state-desc">Tekan Mulai Kamera untuk memulai pemantauan.</p>
          </div>

          <div id="camera-loading-state" role="status" aria-live="polite" class="state-center hidden">
            <div class="loading-spinner" aria-hidden="true"></div>
            <p class="state-title">Menghubungkan kamera...</p>
          </div>

          <div id="camera-error-state" role="alert" class="state-center state-error-bg hidden">
            <div class="state-icon-box state-icon-error" aria-hidden="true">
              <svg width="22" height="22" viewBox="0 0 22 22" fill="none" stroke="currentColor" stroke-width="1.8">
                <circle cx="11" cy="11" r="9" />
                <path d="M11 7v5M11 15h.01" />
              </svg>
            </div>
            <h2 class="state-title">Gagal Membuka Kamera</h2>
            <p id="camera-error-message" class="state-desc state-desc-err"></p>
            <button type="button" id="retry-camera-btn" class="btn-base btn-secondary">Coba Lagi</button>
          </div>
        </div>

        <div class="monitor-action-bar">
          <div class="action-btn-group">
            <button type="button" id="start-camera-btn" class="btn-base btn-primary">
              <svg width="15" height="15" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
                <path d="M4 2.5l10 5.5-10 5.5V2.5z" />
              </svg>
              <span>Mulai Kamera</span>
            </button>
            <button type="button" id="stop-camera-btn" class="btn-base btn-danger" disabled>
              <svg width="14" height="14" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true">
                <rect x="3" y="3" width="10" height="10" rx="1" />
              </svg>
              <span>Hentikan Kamera</span>
            </button>
            <button type="button" id="flip-camera-btn" class="btn-base btn-secondary">
              <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
                <path d="M13 5.5A5.5 5.5 0 0 0 3.7 4M3 10.5A5.5 5.5 0 0 0 12.3 12" />
                <path d="M3.5 1.8v2.5H6M12.5 14.2v-2.5H10" />
              </svg>
              <span id="flip-camera-label">Putar ke Kamera Belakang</span>
            </button>
          </div>
          <p id="live-action-feedback" class="feedback-line" aria-live="polite"></p>
        </div>
      </div>

      <aside class="rack-grid" aria-label="Statistik dan Pengaturan">
        <div class="panel-console panel-pad">
          <div class="section-head-row">
            <h2 class="section-heading">Statistik Live</h2>
            <span id="stats-status-pill" class="status-pill font-telemetry status-tag-offline">
              <span class="status-dot" aria-hidden="true"></span>
              <span id="stats-status-label">OFFLINE</span>
            </span>
          </div>

          <div class="instrument-well count-well">
            <div class="well-top-row">
              <span class="label-sm">Jumlah Saat Ini</span>
              <span id="capacity-status-text" class="label-sm status-idle">Siaga</span>
            </div>
            <div class="count-number-row">
              <span id="stat-current-count" class="monitor-count-display font-telemetry">0</span>
              <span class="label-muted font-telemetry">/ <span id="stat-capacity-display">10</span></span>
            </div>
            <div id="capacity-progressbar" class="capacity-track" role="progressbar" aria-label="Rasio kapasitas orang" aria-valuemin="0" aria-valuemax="10" aria-valuenow="0">
              <div id="capacity-bar-fill" class="capacity-fill"></div>
            </div>
          </div>

          <dl class="mini-stats-grid">
            <div class="mini-stat-box">
              <dt>Maksimum</dt>
              <div class="mini-stat-val-row">
                <dd id="stat-peak-count" class="font-telemetry">0</dd>
                <button type="button" id="reset-peak-btn" class="btn-base btn-secondary btn-compact">Reset</button>
              </div>
            </div>
            <div class="mini-stat-box">
              <dt>FPS</dt>
              <div class="mini-stat-val-row">
                <dd id="stat-fps" class="font-telemetry">0.0</dd>
              </div>
            </div>
          </dl>

          <div class="instrument-well unique-faces-well">
            <div>
              <span class="label-muted">Wajah Unik Tertangkap</span>
              <p id="stat-unique-faces" class="unique-faces-val font-telemetry">0</p>
            </div>
            <button type="button" id="open-gallery-quick-btn" class="btn-base btn-secondary btn-compact">Lihat Galeri</button>
          </div>
        </div>

        <div class="panel-console panel-pad">
          <h2 class="section-heading">Pengaturan</h2>
          <div class="settings-stack">
            <div>
              <label for="camera-preset-select" class="field-label">Arah Kamera</label>
              <select id="camera-preset-select" class="control-input">
                <option value="auto">Otomatis (Default)</option>
                <option value="environment">Kamera Belakang</option>
                <option value="user">Kamera Depan</option>
              </select>
            </div>

            <div>
              <label for="capacity-limit-input" class="field-label">Batas Kapasitas Orang</label>
              <div class="stepper-row">
                <button type="button" id="capacity-dec-btn" class="btn-base btn-secondary font-telemetry" aria-label="Kurangi batas kapasitas">-</button>
                <input type="number" id="capacity-limit-input" min="1" max="1000" step="1" value="10" class="control-input stepper-input font-telemetry">
                <button type="button" id="capacity-inc-btn" class="btn-base btn-secondary font-telemetry" aria-label="Tambah batas kapasitas">+</button>
              </div>
            </div>

            <div>
              <div class="section-head-row">
                <label for="live-confidence-slider" class="label-sm">Confidence Threshold</label>
                <span id="live-confidence-value" class="conf-pill font-telemetry">0.75</span>
              </div>
              <input type="range" id="live-confidence-slider" min="0.10" max="0.90" step="0.05" value="0.75" class="conf-range">
              <div class="range-bounds font-telemetry">
                <span>0.10</span>
                <span>0.90</span>
              </div>
            </div>

            <div class="toggle-row">
              <div>
                <span id="auto-capture-label" class="label-sm" style="display:block;">Auto-Capture Wajah</span>
                <span class="label-muted">Anti-duplikat lokal</span>
              </div>
              <button type="button" id="auto-capture-switch" role="switch" aria-checked="true" aria-labelledby="auto-capture-label" class="toggle-switch">
                <span class="toggle-track" aria-hidden="true"><span class="toggle-thumb"></span></span>
                <span id="auto-capture-state-text" class="font-telemetry">ON</span>
              </button>
            </div>

            <div class="toggle-row">
              <div>
                <span id="flip-front-label" class="label-sm" style="display:block;">Anti-Mirror Kamera Depan</span>
                <span class="label-muted">Balik horizontal kamera depan</span>
              </div>
              <button type="button" id="flip-front-switch" role="switch" aria-checked="true" aria-labelledby="flip-front-label" class="toggle-switch">
                <span class="toggle-track" aria-hidden="true"><span class="toggle-thumb"></span></span>
                <span id="flip-front-state-text" class="font-telemetry">ON</span>
              </button>
            </div>
          </div>
        </div>
      </aside>
    </section>

    <section id="panel-gallery" aria-label="Galeri Wajah Tertangkap" hidden class="hidden">
      <div class="upload-header-row">
        <div class="gallery-head-left">
          <h2 class="upload-page-title">Galeri Wajah Tertangkap</h2>
          <span class="gallery-count-pill font-telemetry">
            Total Wajah Unik: <span id="gallery-total-badge">0</span>
          </span>
        </div>
        <div class="gallery-head-actions">
          <button type="button" id="gallery-capture-switch" role="switch" aria-checked="true" aria-label="Aktifkan atau nonaktifkan Auto-Capture Wajah" class="toggle-switch">
            <span class="toggle-track" aria-hidden="true"><span class="toggle-thumb"></span></span>
            <span>Auto-Capture: <strong id="gallery-capture-state-text" class="font-telemetry">ON</strong></span>
          </button>
          <button type="button" id="reset-all-faces-btn" class="btn-base btn-danger" disabled>Reset Semua Data</button>
          <button type="button" id="gallery-back-to-live-btn" class="btn-base btn-secondary">Kembali ke Live CCTV</button>
        </div>
      </div>

      <div id="face-model-error-banner" role="alert" class="model-error-banner hidden">
        <strong>Detektor wajah belum siap:</strong>
        <span id="face-model-error-text"></span>
      </div>

      <div class="panel-console panel-pad">
        <div id="gallery-empty-state" class="cctv-frame result-frame">
          <span class="reticle-corner reticle-tl" aria-hidden="true"></span>
          <span class="reticle-corner reticle-tr" aria-hidden="true"></span>
          <span class="reticle-corner reticle-bl" aria-hidden="true"></span>
          <span class="reticle-corner reticle-br" aria-hidden="true"></span>
          <div class="state-center" style="min-height:260px;">
            <p class="state-title">Belum ada wajah tertangkap</p>
            <p class="state-desc">Aktifkan Auto-Capture Wajah pada mode Live CCTV lalu tekan Mulai Kamera.</p>
          </div>
        </div>

        <div id="gallery-grid" class="gallery-grid hidden"></div>
      </div>
    </section>

    <section id="panel-upload" role="tabpanel" aria-labelledby="tab-upload" hidden class="hidden">
      <div class="upload-header-row">
        <h2 class="upload-page-title">Upload Gambar</h2>
        <button type="button" id="back-to-live-btn" class="btn-base btn-secondary">Kembali ke Live CCTV</button>
      </div>

      <div class="upload-grid">
        <div class="panel-console panel-pad">
          <form id="upload-form" class="settings-stack" novalidate>
            <div>
              <label for="image-file-input" class="field-label">File Gambar</label>
              <div id="upload-dropzone" class="dropzone-area">
                <input type="file" id="image-file-input" accept=".jpg,.jpeg,.png,image/jpeg,image/png" class="sr-only">
                <div id="upload-thumb-wrapper" class="thumb-wrap hidden">
                  <img id="upload-thumb-img" width="320" height="180" alt="Pratinjau gambar yang dipilih" class="thumb-img">
                </div>
                <div id="upload-icon-box" class="upload-icon-box" aria-hidden="true">
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6">
                    <path d="M10 13V3.5M6.5 7L10 3.5 13.5 7" />
                    <path d="M3 13.5v2A1.5 1.5 0 0 0 4.5 17h11a1.5 1.5 0 0 0 1.5-1.5v-2" />
                  </svg>
                </div>
                <p class="state-title" style="margin-top:0.75rem;font-size:0.9rem;">Jatuhkan gambar di sini</p>
                <p class="label-muted" style="margin:0.25rem 0 0.85rem;">JPG, JPEG, PNG</p>
                <button type="button" id="browse-file-btn" class="btn-base btn-secondary">Pilih Gambar</button>
                <p id="selected-file-label" class="label-sm font-telemetry" style="margin:0.75rem 0 0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" aria-live="polite">
                  Belum ada file dipilih.
                </p>
              </div>
            </div>

            <div>
              <div class="section-head-row">
                <label for="upload-confidence-slider" class="label-sm">Confidence Threshold</label>
                <span id="upload-confidence-value" class="conf-pill font-telemetry">0.75</span>
              </div>
              <input type="range" id="upload-confidence-slider" min="0.10" max="0.90" step="0.05" value="0.75" class="conf-range">
              <div class="range-bounds font-telemetry">
                <span>0.10</span>
                <span>0.90</span>
              </div>
            </div>

            <div id="upload-error-box" role="alert" class="upload-error-box hidden"></div>

            <button type="submit" id="detect-image-btn" class="btn-base btn-primary btn-full" disabled>
              Deteksi Manusia
            </button>
          </form>
        </div>

        <div class="panel-console">
          <div class="panel-head-bar">
            <h3 class="section-heading">Hasil Deteksi</h3>
            <span id="upload-meta-badge" class="label-muted font-telemetry"></span>
          </div>

          <div class="panel-pad">
            <div id="upload-empty-state" class="cctv-frame result-frame">
              <span class="reticle-corner reticle-tl" aria-hidden="true"></span>
              <span class="reticle-corner reticle-tr" aria-hidden="true"></span>
              <span class="reticle-corner reticle-bl" aria-hidden="true"></span>
              <span class="reticle-corner reticle-br" aria-hidden="true"></span>
              <div class="state-center" style="min-height:300px;">
                <p class="state-title">Belum ada hasil</p>
                <p class="state-desc">Pilih gambar lalu tekan Deteksi Manusia.</p>
              </div>
            </div>

            <div id="upload-loading-state" role="status" aria-live="polite" class="cctv-frame result-frame hidden">
              <div class="state-center" style="min-height:300px;">
                <div class="loading-spinner" aria-hidden="true"></div>
                <p class="state-title">Memproses gambar...</p>
              </div>
            </div>

            <div id="upload-result-state" class="hidden">
              <div class="result-metrics-grid">
                <div class="instrument-well">
                  <p class="label-muted" style="margin:0;">Total Manusia</p>
                  <p id="result-total-count" class="result-metric-val result-metric-emerald font-telemetry">0</p>
                </div>
                <div class="instrument-well">
                  <p class="label-muted" style="margin:0;">Rata-rata Confidence</p>
                  <p id="result-avg-conf" class="result-metric-val font-telemetry">0.0%</p>
                </div>
                <div class="instrument-well">
                  <p class="label-muted" style="margin:0;">Waktu Proses</p>
                  <p id="result-inference-ms" class="result-metric-val font-telemetry">0 ms</p>
                </div>
              </div>

              <div class="cctv-frame result-frame">
                <span class="reticle-corner reticle-tl" aria-hidden="true"></span>
                <span class="reticle-corner reticle-tr" aria-hidden="true"></span>
                <span class="reticle-corner reticle-bl" aria-hidden="true"></span>
                <span class="reticle-corner reticle-br" aria-hidden="true"></span>
                <img id="result-image-preview" width="1280" height="720" alt="Gambar hasil deteksi manusia" class="result-img">
              </div>

              <div class="result-actions-row">
                <a id="download-result-link" href="#" download="hasil_deteksi.jpg" class="btn-base btn-primary">
                  <svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true">
                    <path d="M8 2.5v8M5 7.5l3 3 3-3" />
                    <path d="M2.5 12v1.5a1 1 0 0 0 1 1h9a1 1 0 0 0 1-1V12" />
                  </svg>
                  <span>Unduh Hasil</span>
                </a>
                <button type="button" id="reset-upload-btn" class="btn-base btn-secondary">Gambar Baru</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  </main>

  <dialog id="confirm-reset-dialog" class="confirm-dialog" aria-labelledby="confirm-reset-title">
    <div class="dialog-body">
      <h2 id="confirm-reset-title" class="state-title">Reset Semua Data Wajah?</h2>
      <p class="state-desc" style="margin-top:0.5rem;">
        Tindakan ini menghapus seluruh foto wajah yang tertangkap, mereset ingatan anti-duplikat, dan membersihkan cache browser.
      </p>
      <div class="dialog-actions">
        <button type="button" id="cancel-reset-dialog-btn" class="btn-base btn-secondary">Batal</button>
        <button type="button" id="confirm-reset-dialog-btn" class="btn-base btn-danger">Hapus Semua</button>
      </div>
    </div>
  </dialog>

  <footer class="app-footer">
    <div class="footer-inner">SmartCCTV Counter</div>
  </footer>
</div>
"""

DASHBOARD_JS = """
const INSTANCES = new WeakMap();

export default function (component) {
  const { data, parentElement, setTriggerValue } = component;
  const q = (sel) => parentElement.querySelector(sel);

  let ctx = INSTANCES.get(parentElement);
  if (!ctx) {
    ctx = {
      isLive: false,
      isConnecting: false,
      activeTab: "live",
      modelLoaded: true,
      facing: "auto",
      resolvedTrackFacing: "user",
      flipFrontCamera: true,
      capacityLimit: 10,
      confidence: 0.75,
      autoCaptureEnabled: true,
      capturedFaces: [],
      lastFacesVersion: -1,
      selectedFile: null,
      selectedThumbUrl: null,
      isUploading: false,

      stream: null,
      detections: [],
      detFrameW: 512,
      detFrameH: 288,
      inFlightFrameId: null,
      inFlightSince: 0,
      frameCounter: 0,
      lastHandledFrameId: null,
      lastHandledUploadId: null,
      inFlightUploadId: null,
      frameTimer: null,
      watchdogTimer: null,
      clockTimer: null,
      captureCanvas: document.createElement("canvas"),
      setTrigger: setTriggerValue,
    };
    INSTANCES.set(parentElement, ctx);
    setupOnce(parentElement, ctx, q);
  } else {
    ctx.setTrigger = setTriggerValue;
  }

  applyServerData(ctx, data || {}, q);

  return () => {
    stopStream(ctx, q, false);
    if (ctx.clockTimer) clearInterval(ctx.clockTimer);
    if (ctx.selectedThumbUrl) URL.revokeObjectURL(ctx.selectedThumbUrl);
    INSTANCES.delete(parentElement);
  };
}

function formatNow() {
  const d = new Date();
  const p = (n) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
}

function facingLabel(mode) {
  if (mode === "environment") return "Kamera Belakang";
  if (mode === "user") return "Kamera Depan";
  return "Kamera Otomatis";
}

function setStatusPill(pill, labelEl, isLive) {
  if (!pill || !labelEl) return;
  pill.classList.toggle("status-tag-live", isLive);
  pill.classList.toggle("status-tag-offline", !isLive);
  labelEl.textContent = isLive ? "LIVE" : "OFFLINE";
}

function setMonitorView(q, view, errMsg = "") {
  q("#browser-camera-layer").classList.toggle("hidden", view !== "live");
  q("#camera-offline-state").classList.toggle("hidden", view !== "offline");
  q("#camera-loading-state").classList.toggle("hidden", view !== "loading");
  q("#camera-error-state").classList.toggle("hidden", view !== "error");
  q("#monitor-stage").classList.toggle("is-live", view === "live");
  if (view === "error") {
    q("#camera-error-message").textContent = errMsg;
  }
}

function updateCrowdDisplay(ctx, q, currentCount, peakCount, fps) {
  const safeLimit = Math.max(1, ctx.capacityLimit || 10);
  const ratio = Math.min(100, Math.round((currentCount / safeLimit) * 100));
  const isAlert = ctx.isLive && currentCount > safeLimit;

  q("#stat-current-count").textContent = String(currentCount);
  q("#stat-peak-count").textContent = String(peakCount);
  q("#stat-fps").textContent = Number(fps || 0).toFixed(1);
  q("#stat-capacity-display").textContent = String(safeLimit);

  const bar = q("#capacity-progressbar");
  bar.setAttribute("aria-valuemax", String(safeLimit));
  bar.setAttribute("aria-valuenow", String(currentCount));
  const fill = q("#capacity-bar-fill");
  fill.style.width = `${ratio}%`;
  fill.classList.toggle("is-alert", isAlert);

  const statusText = q("#capacity-status-text");
  if (!ctx.isLive) {
    statusText.textContent = "Siaga";
    statusText.className = "label-sm status-idle";
  } else if (isAlert) {
    statusText.textContent = "Melebihi Batas";
    statusText.className = "label-sm status-alert";
  } else {
    statusText.textContent = "Normal";
    statusText.className = "label-sm status-normal";
  }

  q("#monitor-stage").classList.toggle("is-alert", isAlert);
  const banner = q("#crowd-alert-banner");
  banner.classList.toggle("hidden", !isAlert);
  if (isAlert) {
    q("#crowd-alert-text").textContent =
      `Peringatan kerumunan: ${currentCount} orang terdeteksi (batas ${safeLimit} orang).`;
    q("#crowd-alert-ratio").textContent = `${currentCount} / ${safeLimit}`;
  }
}

function drawOverlayOnce(ctx, q) {
  if (!ctx.isLive || ctx.activeTab !== "live") return;
  const video = q("#browser-video");
  const canvas = q("#browser-overlay-canvas");
  if (!video || !canvas || video.videoWidth <= 0 || video.videoHeight <= 0) return;

  if (canvas.width !== video.videoWidth || canvas.height !== video.videoHeight) {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
  }
  const c = canvas.getContext("2d");
  c.clearRect(0, 0, canvas.width, canvas.height);

  const sx = canvas.width / Math.max(1, ctx.detFrameW);
  const sy = canvas.height / Math.max(1, ctx.detFrameH);
  c.lineWidth = Math.max(2, Math.round(canvas.width / 420));
  const fontSize = Math.max(13, Math.round(canvas.width / 68));
  c.font = `600 ${fontSize}px Consolas, monospace`;

  for (const det of ctx.detections) {
    const x1 = det.x1 * sx;
    const y1 = det.y1 * sy;
    const w = (det.x2 - det.x1) * sx;
    const h = (det.y2 - det.y1) * sy;

    c.strokeStyle = "#10b981";
    c.strokeRect(x1, y1, w, h);

    const label =
      det.track_id !== null && det.track_id !== undefined
        ? `ID:${det.track_id} person ${Number(det.conf).toFixed(2)}`
        : `person ${Number(det.conf).toFixed(2)}`;
    const tw = c.measureText(label).width;
    const bh = fontSize + 8;
    const ly = Math.max(0, y1 - bh);
    c.fillStyle = "rgba(19, 23, 31, 0.88)";
    c.fillRect(x1, ly, tw + 12, bh);
    c.strokeStyle = "#10b981";
    c.strokeRect(x1, ly, tw + 12, bh);
    c.fillStyle = "#f4f6fa";
    c.fillText(label, x1 + 6, ly + fontSize + 1);
  }

  const hudText = `${facingLabel(ctx.facing)}  |  ${formatNow()}`;
  const osdW = c.measureText(hudText).width + 20;
  const osdH = fontSize + 12;
  c.fillStyle = "rgba(11, 13, 17, 0.78)";
  c.fillRect(14, 14, osdW, osdH);
  c.fillStyle = "#f4f6fa";
  c.fillText(hudText, 24, 14 + fontSize + 3);
}

function shouldFlipCurrentCamera(ctx) {
  if (!ctx.flipFrontCamera) return false;
  if (ctx.facing === "environment") return false;
  if (ctx.facing === "user") return true;
  return ctx.resolvedTrackFacing !== "environment";
}

function applyVideoFlipState(ctx, q) {
  const video = q("#browser-video");
  if (video) {
    video.classList.toggle("is-flipped", shouldFlipCurrentCamera(ctx));
  }
}

function sendNextFrame(ctx, q) {
  if (!ctx.isLive || ctx.activeTab !== "live" || ctx.isUploading) return;
  if (ctx.inFlightFrameId !== null) {
    if (Date.now() - ctx.inFlightSince < 6000) return;
    ctx.inFlightFrameId = null;
  }

  const video = q("#browser-video");
  if (!video || video.readyState < 2 || video.videoWidth <= 0) {
    ctx.frameTimer = setTimeout(() => sendNextFrame(ctx, q), 260);
    return;
  }

  const targetW = Math.min(512, video.videoWidth);
  const targetH = Math.max(1, Math.round((video.videoHeight / video.videoWidth) * targetW));
  ctx.captureCanvas.width = targetW;
  ctx.captureCanvas.height = targetH;
  const c = ctx.captureCanvas.getContext("2d");
  c.save();
  if (shouldFlipCurrentCamera(ctx)) {
    c.translate(targetW, 0);
    c.scale(-1, 1);
  }
  c.drawImage(video, 0, 0, targetW, targetH);
  c.restore();

  const dataUrl = ctx.captureCanvas.toDataURL("image/jpeg", 0.68);
  ctx.frameCounter += 1;
  const reqId = `f_${Date.now()}_${ctx.frameCounter}`;
  ctx.inFlightFrameId = reqId;
  ctx.inFlightSince = Date.now();
  ctx.setTrigger("frame_req", {
    id: reqId,
    data_url: dataUrl,
    facing: ctx.facing,
    confidence: ctx.confidence,
    width: targetW,
    height: targetH,
  });

  if (ctx.watchdogTimer) clearTimeout(ctx.watchdogTimer);
  ctx.watchdogTimer = setTimeout(() => {
    if (ctx.inFlightFrameId === reqId && ctx.isLive) {
      ctx.inFlightFrameId = null;
      sendNextFrame(ctx, q);
    }
  }, 6000);
}

function stopStream(ctx, q, notifyPython = true) {
  ctx.isLive = false;
  ctx.inFlightFrameId = null;
  ctx.detections = [];
  if (ctx.frameTimer) {
    clearTimeout(ctx.frameTimer);
    ctx.frameTimer = null;
  }
  if (ctx.watchdogTimer) {
    clearTimeout(ctx.watchdogTimer);
    ctx.watchdogTimer = null;
  }
  if (ctx.stream) {
    ctx.stream.getTracks().forEach((t) => t.stop());
    ctx.stream = null;
  }
  const video = q("#browser-video");
  if (video) video.srcObject = null;
  const canvas = q("#browser-overlay-canvas");
  if (canvas) {
    const c = canvas.getContext("2d");
    c.clearRect(0, 0, canvas.width, canvas.height);
  }

  setStatusPill(q("#header-status-mobile"), q("#header-status-text-mobile"), false);
  setStatusPill(q("#header-status-desktop"), q("#header-status-text-desktop"), false);
  setStatusPill(q("#stats-status-pill"), q("#stats-status-label"), false);
  q("#start-camera-btn").disabled = !ctx.modelLoaded;
  q("#stop-camera-btn").disabled = true;
  q("#flip-camera-btn").disabled = !ctx.modelLoaded;
  setMonitorView(q, "offline");
  updateCrowdDisplay(ctx, q, 0, Number(q("#stat-peak-count").textContent) || 0, 0);

  if (notifyPython) {
    ctx.setTrigger("action_req", { id: `stop_${Date.now()}`, type: "stop" });
  }
}

async function startCamera(ctx, q) {
  if (ctx.isConnecting || !ctx.modelLoaded) return;
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
    setMonitorView(q, "error", "Browser tidak mendukung akses kamera pada halaman ini.");
    return;
  }

  ctx.isConnecting = true;
  q("#start-camera-btn").disabled = true;
  q("#stop-camera-btn").disabled = true;
  q("#flip-camera-btn").disabled = true;
  setMonitorView(q, "loading");

  const videoConstraint =
    ctx.facing === "environment"
      ? { facingMode: { ideal: "environment" } }
      : ctx.facing === "user"
        ? { facingMode: { ideal: "user" } }
        : true;

  try {
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ video: videoConstraint, audio: false });
    } catch (firstErr) {
      if (videoConstraint !== true) {
        stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      } else {
        throw firstErr;
      }
    }

    ctx.stream = stream;
    const vTrack = stream.getVideoTracks()[0];
    const trackSettings = vTrack && typeof vTrack.getSettings === "function" ? vTrack.getSettings() : {};
    ctx.resolvedTrackFacing = trackSettings.facingMode || (ctx.facing === "environment" ? "environment" : "user");
    const video = q("#browser-video");
    video.srcObject = stream;
    applyVideoFlipState(ctx, q);
    await video.play();

    ctx.isLive = true;
    ctx.inFlightFrameId = null;
    q("#monitor-source-badge").textContent = facingLabel(ctx.facing);
    setStatusPill(q("#header-status-mobile"), q("#header-status-text-mobile"), true);
    setStatusPill(q("#header-status-desktop"), q("#header-status-text-desktop"), true);
    setStatusPill(q("#stats-status-pill"), q("#stats-status-label"), true);
    setMonitorView(q, "live");
    q("#live-action-feedback").textContent = "";

    drawOverlayOnce(ctx, q);
    sendNextFrame(ctx, q);
  } catch (err) {
    stopStream(ctx, q, false);
    let msg = "Gagal membuka kamera.";
    if (err && err.name === "NotAllowedError") {
      msg = "Izin kamera ditolak oleh browser. Aktifkan izin kamera pada address bar lalu coba lagi.";
    } else if (err && err.name === "NotReadableError") {
      msg = "Kamera sedang dipakai aplikasi atau tab browser lain. Tutup tab/aplikasi kamera lain lalu coba lagi.";
    } else if (err && err.name === "NotFoundError") {
      msg = "Tidak ada perangkat kamera yang ditemukan.";
    } else if (err && err.message) {
      msg = `Gagal membuka kamera: ${err.message}`;
    }
    setMonitorView(q, "error", msg);
  } finally {
    ctx.isConnecting = false;
    q("#start-camera-btn").disabled = !ctx.modelLoaded || ctx.isLive;
    q("#stop-camera-btn").disabled = !ctx.isLive;
    q("#flip-camera-btn").disabled = !ctx.modelLoaded;
  }
}

function updateFacingLabels(ctx, q) {
  const select = q("#camera-preset-select");
  if (select && select.value !== ctx.facing) select.value = ctx.facing;
  q("#flip-camera-label").textContent =
    ctx.facing === "environment" ? "Putar ke Kamera Depan" : "Putar ke Kamera Belakang";
  q("#monitor-source-badge").textContent = facingLabel(ctx.facing);
}

function activateTab(ctx, q, target) {
  ctx.activeTab = target;
  const isLive = target === "live";
  const isGallery = target === "gallery";
  const isUpload = target === "upload";

  const tabLive = q("#tab-live");
  const tabUpload = q("#tab-upload");
  tabLive.setAttribute("aria-selected", String(isLive || isGallery));
  tabLive.tabIndex = isUpload ? -1 : 0;
  tabUpload.setAttribute("aria-selected", String(isUpload));
  tabUpload.tabIndex = isUpload ? 0 : -1;

  q("#panel-live").hidden = !isLive;
  q("#panel-live").classList.toggle("hidden", !isLive);
  q("#panel-gallery").hidden = !isGallery;
  q("#panel-gallery").classList.toggle("hidden", !isGallery);
  q("#panel-upload").hidden = !isUpload;
  q("#panel-upload").classList.toggle("hidden", !isUpload);

  if (isLive && ctx.isLive) {
    drawOverlayOnce(ctx, q);
    if (ctx.frameTimer) clearTimeout(ctx.frameTimer);
    ctx.frameTimer = setTimeout(() => sendNextFrame(ctx, q), 120);
  } else if (ctx.frameTimer) {
    clearTimeout(ctx.frameTimer);
    ctx.frameTimer = null;
  }
}

function safeReadStorage(key, fallback) {
  try {
    const raw = window.localStorage.getItem(key);
    return raw === null ? fallback : JSON.parse(raw);
  } catch (_err) {
    return fallback;
  }
}

function safeWriteStorage(key, val) {
  try {
    window.localStorage.setItem(key, JSON.stringify(val));
  } catch (_err) {
    // Ignore storage quota or private mode errors.
  }
}

function syncAutoCaptureUI(ctx, q, enabled, persistLocal = true) {
  ctx.autoCaptureEnabled = Boolean(enabled);
  const txt = ctx.autoCaptureEnabled ? "ON" : "OFF";
  q("#auto-capture-switch").setAttribute("aria-checked", String(ctx.autoCaptureEnabled));
  q("#auto-capture-state-text").textContent = txt;
  q("#gallery-capture-switch").setAttribute("aria-checked", String(ctx.autoCaptureEnabled));
  q("#gallery-capture-state-text").textContent = txt;
  if (persistLocal) {
    safeWriteStorage("smartcctv_auto_capture_enabled", ctx.autoCaptureEnabled);
  }
}

function renderGallery(ctx, q, faces) {
  ctx.capturedFaces = Array.isArray(faces) ? faces : [];
  const total = ctx.capturedFaces.length;
  q("#stat-unique-faces").textContent = String(total);
  q("#gallery-total-badge").textContent = String(total);
  q("#reset-all-faces-btn").disabled = total === 0;

  const grid = q("#gallery-grid");
  const empty = q("#gallery-empty-state");
  grid.innerHTML = "";

  if (total === 0) {
    grid.classList.add("hidden");
    empty.classList.remove("hidden");
    return;
  }

  empty.classList.add("hidden");
  grid.classList.remove("hidden");

  const frag = document.createDocumentFragment();
  ctx.capturedFaces.forEach((face) => {
    const card = document.createElement("article");
    card.className = "face-card";

    const imgWrap = document.createElement("div");
    imgWrap.className = "face-img-wrap";
    const img = document.createElement("img");
    img.src = face.image_data_url || "";
    img.width = 240;
    img.height = 240;
    img.loading = "lazy";
    img.alt = `Wajah tertangkap ID ${face.track_id ?? "-"} pada ${face.timestamp || ""}`;
    img.className = "face-img";
    imgWrap.appendChild(img);

    const body = document.createElement("div");
    body.className = "face-card-body";

    const meta = document.createElement("div");
    meta.className = "face-meta-row";
    const idTag = document.createElement("span");
    idTag.className = "face-id-tag font-telemetry";
    idTag.textContent = face.track_id !== null && face.track_id !== undefined ? `ID #${face.track_id}` : "Wajah";
    const timeEl = document.createElement("span");
    timeEl.className = "face-time font-telemetry";
    timeEl.textContent = face.timestamp || "-";
    meta.appendChild(idTag);
    meta.appendChild(timeEl);

    const actions = document.createElement("div");
    actions.className = "face-card-actions";

    const dl = document.createElement("a");
    dl.href = face.image_data_url || "#";
    dl.setAttribute("download", face.filename || "wajah.jpg");
    dl.className = "btn-base btn-secondary btn-compact";
    dl.textContent = "Unduh";

    const del = document.createElement("button");
    del.type = "button";
    del.className = "btn-base btn-danger btn-compact";
    del.textContent = "Hapus";
    del.onclick = () => {
      del.disabled = true;
      const nextFaces = ctx.capturedFaces.filter((item) => item.id !== face.id);
      safeWriteStorage("smartcctv_captured_faces", nextFaces);
      renderGallery(ctx, q, nextFaces);
      ctx.setTrigger("action_req", { id: `del_${Date.now()}`, type: "delete_face", face_id: face.id });
    };

    actions.appendChild(dl);
    actions.appendChild(del);
    body.appendChild(meta);
    body.appendChild(actions);
    card.appendChild(imgWrap);
    card.appendChild(body);
    frag.appendChild(card);
  });

  grid.appendChild(frag);
}

function fileToResizedDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error("Gagal membaca file."));
    reader.onload = () => {
      const img = new Image();
      img.onerror = () => reject(new Error("Format gambar tidak valid."));
      img.onload = () => {
        const maxSide = 1280;
        let w = img.naturalWidth;
        let h = img.naturalHeight;
        if (Math.max(w, h) > maxSide) {
          const scale = maxSide / Math.max(w, h);
          w = Math.max(1, Math.round(w * scale));
          h = Math.max(1, Math.round(h * scale));
        }
        const c = document.createElement("canvas");
        c.width = w;
        c.height = h;
        c.getContext("2d").drawImage(img, 0, 0, w, h);
        resolve(c.toDataURL("image/jpeg", 0.82));
      };
      img.src = reader.result;
    };
    reader.readAsDataURL(file);
  });
}

function setupOnce(parentElement, ctx, q) {
  const updateClock = () => {
    const el = q("#server-clock");
    if (el) el.textContent = formatNow();
    if (ctx.isLive && ctx.activeTab === "live") {
      drawOverlayOnce(ctx, q);
    }
  };
  updateClock();
  ctx.clockTimer = setInterval(updateClock, 1000);

  q("#tab-live").onclick = () => activateTab(ctx, q, "live");
  q("#tab-upload").onclick = () => activateTab(ctx, q, "upload");
  q("#back-to-live-btn").onclick = () => {
    activateTab(ctx, q, "live");
    q("#tab-live").focus();
  };
  q("#gallery-back-to-live-btn").onclick = () => {
    activateTab(ctx, q, "live");
    q("#open-gallery-quick-btn").focus();
  };
  q("#open-gallery-quick-btn").onclick = () => {
    activateTab(ctx, q, "gallery");
    q("#gallery-back-to-live-btn").focus();
    ctx.setTrigger("action_req", { id: `ref_${Date.now()}`, type: "refresh_faces" });
  };

  const tabItems = [
    { key: "live", el: q("#tab-live") },
    { key: "upload", el: q("#tab-upload") },
  ];
  tabItems.forEach(({ el }, idx) => {
    el.onkeydown = (e) => {
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault();
        const next = tabItems[(idx + 1) % tabItems.length];
        next.el.focus();
        activateTab(ctx, q, next.key);
      } else if (e.key === "Home") {
        e.preventDefault();
        tabItems[0].el.focus();
        activateTab(ctx, q, tabItems[0].key);
      } else if (e.key === "End") {
        e.preventDefault();
        tabItems[tabItems.length - 1].el.focus();
        activateTab(ctx, q, tabItems[tabItems.length - 1].key);
      }
    };
  });

  const handleToggleCapture = (explicitVal = null) => {
    const nextVal = explicitVal === null ? !ctx.autoCaptureEnabled : Boolean(explicitVal);
    syncAutoCaptureUI(ctx, q, nextVal, true);
    ctx.setTrigger("action_req", { id: `tog_${Date.now()}`, type: "toggle_capture", enabled: nextVal });
  };
  q("#auto-capture-switch").onclick = () => handleToggleCapture();
  q("#gallery-capture-switch").onclick = () => handleToggleCapture();

  const syncFlipFrontUI = (enabled, persist = true) => {
    ctx.flipFrontCamera = Boolean(enabled);
    q("#flip-front-switch").setAttribute("aria-checked", String(ctx.flipFrontCamera));
    q("#flip-front-state-text").textContent = ctx.flipFrontCamera ? "ON" : "OFF";
    applyVideoFlipState(ctx, q);
    if (persist) safeWriteStorage("smartcctv_flip_front_camera", ctx.flipFrontCamera);
  };
  q("#flip-front-switch").onclick = () => syncFlipFrontUI(!ctx.flipFrontCamera, true);
  const savedFlipFront = safeReadStorage("smartcctv_flip_front_camera", true);
  syncFlipFrontUI(typeof savedFlipFront === "boolean" ? savedFlipFront : true, false);

  const dialog = q("#confirm-reset-dialog");
  const clearAllFaces = () => {
    try { window.localStorage.removeItem("smartcctv_captured_faces"); } catch (_err) {}
    renderGallery(ctx, q, []);
    if (dialog && dialog.open) dialog.close();
    ctx.setTrigger("action_req", { id: `clr_${Date.now()}`, type: "clear_faces" });
  };
  q("#reset-all-faces-btn").onclick = () => {
    if (dialog && typeof dialog.showModal === "function") {
      dialog.showModal();
    } else if (window.confirm("Hapus semua data wajah dan reset anti-duplikat?")) {
      clearAllFaces();
    }
  };
  q("#cancel-reset-dialog-btn").onclick = () => {
    if (dialog && dialog.open) dialog.close();
  };
  q("#confirm-reset-dialog-btn").onclick = clearAllFaces;

  q("#start-camera-btn").onclick = () => startCamera(ctx, q);
  q("#retry-camera-btn").onclick = () => startCamera(ctx, q);
  q("#stop-camera-btn").onclick = () => stopStream(ctx, q, true);

  q("#flip-camera-btn").onclick = async () => {
    if (ctx.isConnecting || !ctx.modelLoaded) return;
    ctx.facing = ctx.facing === "environment" ? "user" : "environment";
    updateFacingLabels(ctx, q);
    if (ctx.isLive) {
      stopStream(ctx, q, false);
      await startCamera(ctx, q);
    }
  };

  q("#camera-preset-select").onchange = async (e) => {
    ctx.facing = e.target.value;
    updateFacingLabels(ctx, q);
    if (ctx.isLive) {
      stopStream(ctx, q, false);
      await startCamera(ctx, q);
    }
  };

  const applyCapacity = (val) => {
    const clamped = Math.max(1, Math.min(1000, parseInt(val, 10) || 10));
    ctx.capacityLimit = clamped;
    q("#capacity-limit-input").value = String(clamped);
    updateCrowdDisplay(
      ctx,
      q,
      Number(q("#stat-current-count").textContent) || 0,
      Number(q("#stat-peak-count").textContent) || 0,
      Number(q("#stat-fps").textContent) || 0
    );
  };

  q("#capacity-dec-btn").onclick = () => applyCapacity(ctx.capacityLimit - 1);
  q("#capacity-inc-btn").onclick = () => applyCapacity(ctx.capacityLimit + 1);
  q("#capacity-limit-input").oninput = (e) => {
    const v = parseInt(e.target.value, 10);
    if (!Number.isNaN(v) && v >= 1) {
      ctx.capacityLimit = Math.min(1000, v);
      q("#stat-capacity-display").textContent = String(ctx.capacityLimit);
    }
  };
  q("#capacity-limit-input").onblur = (e) => applyCapacity(e.target.value);

  q("#reset-peak-btn").onclick = () => {
    const cur = ctx.isLive ? Number(q("#stat-current-count").textContent) || 0 : 0;
    q("#stat-peak-count").textContent = String(cur);
    ctx.setTrigger("action_req", { id: `reset_${Date.now()}`, type: "reset_peak" });
  };

  // Upload tab controls
  const showUploadError = (msg) => {
    const box = q("#upload-error-box");
    box.textContent = msg || "";
    box.classList.toggle("hidden", !msg);
  };

  const setUploadView = (view) => {
    q("#upload-empty-state").classList.toggle("hidden", view !== "empty");
    q("#upload-loading-state").classList.toggle("hidden", view !== "loading");
    q("#upload-result-state").classList.toggle("hidden", view !== "result");
  };

  const updateDetectBtn = () => {
    q("#detect-image-btn").disabled = !ctx.modelLoaded || !ctx.selectedFile || ctx.isUploading;
  };

  const clearThumb = () => {
    if (ctx.selectedThumbUrl) {
      URL.revokeObjectURL(ctx.selectedThumbUrl);
      ctx.selectedThumbUrl = null;
    }
    q("#upload-thumb-img").removeAttribute("src");
    q("#upload-thumb-wrapper").classList.add("hidden");
    q("#upload-icon-box").classList.remove("hidden");
  };

  const selectFile = (file) => {
    showUploadError("");
    clearThumb();
    if (!file) {
      ctx.selectedFile = null;
      q("#selected-file-label").textContent = "Belum ada file dipilih.";
      updateDetectBtn();
      return;
    }
    const lower = file.name.toLowerCase();
    if (![".jpg", ".jpeg", ".png"].some((ext) => lower.endsWith(ext))) {
      ctx.selectedFile = null;
      q("#selected-file-label").textContent = "Format file tidak valid.";
      showUploadError("Format file harus JPG, JPEG, atau PNG.");
      updateDetectBtn();
      return;
    }
    if (file.size > 16 * 1024 * 1024) {
      ctx.selectedFile = null;
      q("#selected-file-label").textContent = "Ukuran file melebihi batas.";
      showUploadError("Ukuran gambar melebihi batas maksimal 16 MB.");
      updateDetectBtn();
      return;
    }
    ctx.selectedFile = file;
    ctx.selectedThumbUrl = URL.createObjectURL(file);
    q("#upload-thumb-img").src = ctx.selectedThumbUrl;
    q("#upload-thumb-wrapper").classList.remove("hidden");
    q("#upload-icon-box").classList.add("hidden");
    const kb = file.size < 1024 * 1024 ? `${(file.size / 1024).toFixed(1)} KB` : `${(file.size / (1024 * 1024)).toFixed(2)} MB`;
    q("#selected-file-label").textContent = `${file.name} (${kb})`;
    updateDetectBtn();
  };

  q("#browse-file-btn").onclick = () => q("#image-file-input").click();
  q("#image-file-input").onchange = (e) => selectFile(e.target.files && e.target.files[0]);

  const dz = q("#upload-dropzone");
  ["dragenter", "dragover"].forEach((ev) => {
    dz.addEventListener(ev, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dz.classList.add("is-dragover");
    });
  });
  ["dragleave", "drop"].forEach((ev) => {
    dz.addEventListener(ev, (e) => {
      e.preventDefault();
      e.stopPropagation();
      dz.classList.remove("is-dragover");
    });
  });
  dz.addEventListener("drop", (e) => {
    const files = e.dataTransfer && e.dataTransfer.files;
    if (files && files.length > 0) selectFile(files[0]);
  });

  const syncConfidence = (val) => {
    const num = Math.max(0.1, Math.min(0.9, parseFloat(val) || 0.75));
    const formatted = num.toFixed(2);
    ctx.confidence = parseFloat(formatted);
    q("#live-confidence-slider").value = formatted;
    q("#live-confidence-value").textContent = formatted;
    q("#upload-confidence-slider").value = formatted;
    q("#upload-confidence-value").textContent = formatted;
  };

  q("#live-confidence-slider").oninput = (e) => syncConfidence(e.target.value);
  q("#upload-confidence-slider").oninput = (e) => syncConfidence(e.target.value);

  q("#upload-form").onsubmit = async (e) => {
    e.preventDefault();
    if (!ctx.selectedFile || ctx.isUploading || !ctx.modelLoaded) return;
    showUploadError("");
    ctx.isUploading = true;
    updateDetectBtn();
    q("#upload-meta-badge").textContent = "Memproses...";
    setUploadView("loading");

    try {
      const dataUrl = await fileToResizedDataUrl(ctx.selectedFile);
      const reqId = `u_${Date.now()}`;
      ctx.inFlightUploadId = reqId;
      ctx.setTrigger("upload_req", {
        id: reqId,
        data_url: dataUrl,
        filename: ctx.selectedFile.name,
        confidence: ctx.confidence,
      });
    } catch (err) {
      ctx.isUploading = false;
      updateDetectBtn();
      q("#upload-meta-badge").textContent = "";
      setUploadView("empty");
      showUploadError(err ? err.message : "Gagal memproses gambar.");
    }
  };

  q("#reset-upload-btn").onclick = () => {
    q("#upload-form").reset();
    ctx.selectedFile = null;
    clearThumb();
    q("#selected-file-label").textContent = "Belum ada file dipilih.";
    q("#result-image-preview").removeAttribute("src");
    q("#upload-meta-badge").textContent = "";
    syncConfidence(ctx.confidence);
    showUploadError("");
    setUploadView("empty");
    updateDetectBtn();
    q("#browse-file-btn").focus();
  };

  updateFacingLabels(ctx, q);
  syncConfidence(0.75);
  const cachedFaces = safeReadStorage("smartcctv_captured_faces", null);
  if (Array.isArray(cachedFaces) && cachedFaces.length > 0) {
    renderGallery(ctx, q, cachedFaces);
  }
  const savedCap = safeReadStorage("smartcctv_auto_capture_enabled", null);
  if (typeof savedCap === "boolean") {
    syncAutoCaptureUI(ctx, q, savedCap, false);
    ctx.setTrigger("action_req", { id: `init_tog_${Date.now()}`, type: "toggle_capture", enabled: savedCap });
  }
  activateTab(ctx, q, "live");
}

function applyServerData(ctx, data, q) {
  ctx.modelLoaded = data.model_loaded !== false;
  const errBanner = q("#model-error-banner");
  if (!ctx.modelLoaded && data.model_error) {
    errBanner.classList.remove("hidden");
    q("#model-error-text").textContent = data.model_error;
  } else {
    errBanner.classList.add("hidden");
  }

  if (!ctx.isConnecting) {
    q("#start-camera-btn").disabled = !ctx.modelLoaded || ctx.isLive;
    q("#flip-camera-btn").disabled = !ctx.modelLoaded;
  }

  const faceErrBanner = q("#face-model-error-banner");
  if (data.face_model_ready === false && data.face_model_error) {
    faceErrBanner.classList.remove("hidden");
    q("#face-model-error-text").textContent = data.face_model_error;
  } else {
    faceErrBanner.classList.add("hidden");
  }

  if (typeof data.auto_capture_enabled === "boolean") {
    syncAutoCaptureUI(ctx, q, data.auto_capture_enabled, false);
  }
  if (typeof data.faces_version === "number" && data.faces_version !== ctx.lastFacesVersion) {
    ctx.lastFacesVersion = data.faces_version;
    const serverFaces = Array.isArray(data.captured_faces) ? data.captured_faces : [];
    safeWriteStorage("smartcctv_captured_faces", serverFaces.slice(0, 30));
    renderGallery(ctx, q, serverFaces);
  }

  const frameRes = data.frame_res;
  if (frameRes && frameRes.id && frameRes.id !== ctx.lastHandledFrameId) {
    ctx.lastHandledFrameId = frameRes.id;
    if (ctx.inFlightFrameId === frameRes.id) {
      ctx.inFlightFrameId = null;
      if (ctx.watchdogTimer) {
        clearTimeout(ctx.watchdogTimer);
        ctx.watchdogTimer = null;
      }
    }
    if (ctx.isLive) {
      ctx.detections = frameRes.detections || [];
      ctx.detFrameW = frameRes.width || 512;
      ctx.detFrameH = frameRes.height || 288;
      updateCrowdDisplay(ctx, q, frameRes.count || 0, frameRes.peak_count || 0, frameRes.fps || 0);
      drawOverlayOnce(ctx, q);
      if (ctx.activeTab === "live") {
        if (ctx.frameTimer) clearTimeout(ctx.frameTimer);
        ctx.frameTimer = setTimeout(() => sendNextFrame(ctx, q), 220);
      }
    }
  }

  const uploadRes = data.upload_res;
  if (uploadRes && uploadRes.id && uploadRes.id !== ctx.lastHandledUploadId) {
    ctx.lastHandledUploadId = uploadRes.id;
    ctx.inFlightUploadId = null;
    ctx.isUploading = false;
    q("#detect-image-btn").disabled = !ctx.modelLoaded || !ctx.selectedFile;

    if (!uploadRes.ok) {
      q("#upload-empty-state").classList.remove("hidden");
      q("#upload-loading-state").classList.add("hidden");
      q("#upload-result-state").classList.add("hidden");
      q("#upload-meta-badge").textContent = "";
      const box = q("#upload-error-box");
      box.textContent = uploadRes.error || "Deteksi gambar gagal.";
      box.classList.remove("hidden");
    } else {
      q("#result-total-count").textContent = String(uploadRes.total_count);
      q("#result-avg-conf").textContent =
        uploadRes.total_count > 0 ? `${Number(uploadRes.avg_confidence).toFixed(1)}%` : "0.0%";
      q("#result-inference-ms").textContent = `${uploadRes.inference_ms} ms`;

      const img = q("#result-image-preview");
      img.width = uploadRes.width || 1280;
      img.height = uploadRes.height || 720;
      img.src = uploadRes.image_data_url;
      img.alt = `Hasil deteksi: ${uploadRes.total_count} manusia terdeteksi`;

      const link = q("#download-result-link");
      link.href = uploadRes.image_data_url;
      link.setAttribute("download", uploadRes.filename || "hasil_deteksi.jpg");
      q("#upload-meta-badge").textContent = `${uploadRes.width}x${uploadRes.height}px`;

      q("#upload-empty-state").classList.add("hidden");
      q("#upload-loading-state").classList.add("hidden");
      q("#upload-result-state").classList.remove("hidden");
    }
  }
}
"""
