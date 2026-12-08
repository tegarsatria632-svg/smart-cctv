# SmartCCTV Counter

Aplikasi web pemantauan dan penghitung jumlah manusia secara real-time dengan gaya dashboard CCTV menggunakan model lokal `best.pt` (YOLOv8). Proyek ini berjalan di lingkungan lokal Windows (Flask) maupun di cloud melalui Streamlit Community Cloud.

**Demo Live:** https://smart-cctv-counter.streamlit.app  
**Repository:** https://github.com/tegarsatria632-svg/smart-cctv

---

## Fitur Utama

### Mode Live CCTV
- **Deteksi manusia real-time:** setiap frame kamera diproses oleh `best.pt` untuk mendeteksi kelas `person`, menggambar bounding box, label skor confidence, dan stempel waktu CCTV langsung pada tampilan monitor.
- **Dukungan kamera depan dan belakang:** tersedia tombol putar kamera dan pemilih sumber untuk kamera otomatis, kamera belakang (`environment`), kamera depan (`user`), serta URL RTSP atau file video `.mp4` pada mode server lokal Flask.
- **Kontrol resource aman:** tombol **Mulai Kamera** dan **Hentikan Kamera** melepas akses webcam serta menghentikan inferensi saat pemantauan berhenti.
- **Statistik langsung:** menampilkan jumlah manusia saat ini (*Current Count*), jumlah maksimum dalam sesi (*Peak Count*) beserta tombol **Reset**, nilai FPS real-time, dan status kamera (`LIVE` / `OFFLINE`).
- **Peringatan kerumunan (*Crowd Alert*):** input batas kapasitas orang (default `10`, dilengkapi tombol `-` dan `+`). Jika jumlah orang melebihi batas, banner peringatan merah muncul di atas layar monitor.

### Mode Upload Gambar
- **Unggah klik atau drag-and-drop:** mendukung format `.jpg`, `.jpeg`, dan `.png` hingga 16 MB dengan pratinjau gambar sebelum deteksi dijalankan.
- **Ringkasan hasil:** menampilkan preview gambar dengan bounding box, total manusia terdeteksi, rata-rata confidence score, waktu proses inferensi, serta tombol **Unduh Hasil**.

### Kontrol Parameter
- **Slider Confidence Threshold:** rentang `0.10` sampai `0.90` dengan nilai awal `0.75`, tersinkron antara mode **Live CCTV** dan **Upload Gambar**.

---

## Arsitektur Singkat

```mermaid
flowchart LR
    Browser["Browser (Kamera Depan / Belakang / Upload)"]
    Flask["Flask Lokal (app.py)"]
    Streamlit["Streamlit Cloud (streamlit_app.py + CCv2)"]
    YOLO["Model Lokal best.pt (YOLOv8)"]

    Browser -- "MJPEG & REST API" --> Flask
    Browser -- "WebSocket Frame & Upload" --> Streamlit
    Flask --> YOLO
    Streamlit --> YOLO
```

---

## Teknologi yang Digunakan

| Lapisan | Teknologi |
| :--- | :--- |
| Inferensi & Visi Komputer | `ultralytics` (YOLOv8), `opencv-python-headless`, `numpy`, `pillow` |
| Server Lokal | Python, `flask`, `werkzeug` |
| Hosting Cloud | `streamlit` (>= 1.54) dengan Custom Components v2 (`st.components.v2.component`) |
| Antarmuka | HTML5, CSS kustom dark mode, Tailwind CSS CDN (mode Flask), Vanilla JavaScript |

---

## Struktur Proyek

```text
smart-cctv/
├── .streamlit/
│   └── config.toml          # Tema gelap & konfigurasi server Streamlit
├── static/
│   ├── css/style.css        # Gaya dashboard CCTV (mode Flask)
│   ├── js/main.js           # Polling statistik, kontrol kamera, upload (mode Flask)
│   └── uploads/             # Penyimpanan sementara hasil deteksi gambar lokal
├── templates/
│   └── index.html           # Template dashboard CCTV (mode Flask)
├── app.py                   # Entrypoint server Flask lokal (Webcam / RTSP / MP4)
├── streamlit_app.py         # Entrypoint Streamlit Community Cloud
├── streamlit_ui.py          # Antarmuka dashboard CCv2 untuk Streamlit Cloud
├── best.pt                  # Bobot model YOLOv8 deteksi kelas person
├── packages.txt             # Dependensi sistem Linux (OpenCV di Streamlit Cloud)
├── requirements.txt         # Daftar paket Python
└── README.md
```

---

## Menjalankan Secara Lokal (Windows)

### 1. Clone repository dan siapkan virtual environment

```powershell
git clone https://github.com/tegarsatria632-svg/smart-cctv.git
cd smart-cctv
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Jalankan versi Flask (Webcam, RTSP, atau MP4 lokal)

```powershell
python app.py
```

Buka browser di **http://127.0.0.1:5000**

### 3. Atau jalankan versi Streamlit secara lokal

```powershell
streamlit run streamlit_app.py
```

Buka browser di **http://localhost:8501**

---

## Endpoint API (Mode Flask `app.py`)

| Method | Endpoint | Fungsi |
| :--- | :--- | :--- |
| `GET` | `/` | Halaman utama dashboard CCTV |
| `GET` | `/video_feed` | Stream MJPEG kamera server dengan bounding box & timestamp |
| `GET` | `/api/stats` | Statistik real-time (`current_count`, `peak_count`, `fps`, `status`, `crowd_alert`) |
| `POST` | `/api/camera/start` | Menyalakan kamera server (`0`, `1`, URL `rtsp://`, atau path `.mp4`) |
| `POST` | `/api/camera/stop` | Menghentikan kamera dan melepas resource webcam/CPU |
| `POST` | `/api/detect-frame` | Inferensi frame tunggal dari kamera depan/belakang browser |
| `POST` | `/api/config` | Memperbarui `confidence` dan `capacity_limit` saat sesi berjalan |
| `POST` | `/api/stats/reset-peak` | Mengatur ulang nilai maksimum sesi |
| `POST` | `/api/detect-image` | Memproses gambar unggahan dan menyimpan hasil beranotasi |
| `GET` | `/api/download/<filename>` | Mengunduh gambar hasil deteksi |

---

## Deploy ke Streamlit Community Cloud

1. Fork atau hubungkan repository `tegarsatria632-svg/smart-cctv` di [share.streamlit.io](https://share.streamlit.io).
2. Pilih branch `main` dan main file path `streamlit_app.py`.
3. Streamlit Cloud otomatis membaca `packages.txt`, `requirements.txt`, dan `.streamlit/config.toml`.
4. Klik **Deploy** dan tunggu instalasi dependensi selesai.

---

## Catatan Penggunaan Kamera

- Pada Windows, webcam hanya dapat diakses oleh satu aplikasi atau satu tab browser dalam satu waktu. Tutup aplikasi kamera lain sebelum menekan **Mulai Kamera**.
- Akses kamera langsung di browser memerlukan konteks aman (`https://` pada domain hosting atau `http://127.0.0.1` pada mesin lokal).
