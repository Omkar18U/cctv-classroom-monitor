# 📷 CCTV Classroom Intelligence Monitor

An AI-powered CCTV monitoring system designed for smart classroom surveillance. It uses **YOLOv8** object detection to automatically detect mobile phone usage during class and can be extended for threat detection of illegal substances — helping institutions maintain discipline, safety, and security in real time.

---

## 🚀 Features

- 🔐 **Password-protected login** — Secure access so only authorized personnel can view the feed
- 📤 **Video upload & streaming** — Upload any classroom footage and get a live annotated preview
- 📱 **Mobile phone detection** — Automatically flags any mobile phone usage in the frame
- 🧑 **Student/person count** — Counts the number of people detected in each frame
- ⚠️ **Real-time alerts** — Raises an "ALERT: Mobile Phone Detected!" overlay directly on the video
- 📊 **Live stats panel** — Shows student count, mobile detections, and system status in a live dashboard
- 🧪 **Threat detection (extensible)** — Architecture supports plugging in custom-trained models for detecting illegal substances or weapons

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python, Flask |
| AI / CV | YOLOv8 (Ultralytics), OpenCV |
| Frontend | HTML, Tailwind CSS (CDN), Jinja2 |
| Streaming | Flask `multipart/x-mixed-replace` MJPEG stream |
| Model | `yolov8s.pt` (COCO-pretrained) |

---

## 📂 Project Structure

```
CCTV_Project/
│
├── app.py                  # Main Flask application
├── yolov8n.pt              # YOLOv8 Nano model weights
├── yolov8s.pt              # YOLOv8 Small model weights (used by default)
├── yolov8m.pt              # YOLOv8 Medium model weights
├── yolov8l.pt              # YOLOv8 Large model weights
│
├── templates/
│   └── index.html          # Full-stack UI (login + upload + dashboard)
│
├── uploads/                # Uploaded video files (auto-created)
├── requirements.txt        # Python dependencies
└── README.md
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/Omkar18U/cctv-classroom-monitor.git
cd cctv-classroom-monitor
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```

### 5. Open in browser
```
http://127.0.0.1:5000
```

---

## 🔑 Login

The default password is:
```
admin
```
> You can change it by editing the `ADMIN_PASSWORD` variable in `app.py`.

---

## 🧠 How It Works

1. **Login** — Enter the admin password to access the system.
2. **Upload** — Upload a classroom video (`.mp4`, `.avi`, etc.).
3. **Detection** — YOLOv8 runs inference on every frame:
   - `Class 0` → Person / Student
   - `Class 67` → Mobile phone (cell phone)
4. **Annotation** — Detected objects are drawn on the frame with bounding boxes and labels.
5. **Alert** — If any mobile phone is detected, a red `ALERT` text overlays the frame and the stats panel updates in real time.
6. **Stream** — The annotated video is streamed back to the browser as an MJPEG feed.

---

## 🔮 Future Scope / Planned Features

- [ ] 🧪 **Illegal substance detection** — Integrate a custom YOLOv8 model trained on contraband/drug datasets for threat detection
- [ ] 🔫 **Weapon detection** — Extend to detect knives, guns, or other prohibited objects
- [ ] 📹 **Live webcam / IP camera support** — Replace file-upload with real-time camera stream
- [ ] 🗃️ **Incident logging** — Save alert events to a database with timestamps and frame snapshots
- [ ] 📧 **Email / SMS alerts** — Notify administrators instantly when a threat is detected
- [ ] 👤 **Face recognition** — Identify specific individuals who violate rules repeatedly
- [ ] 📈 **Analytics dashboard** — Historical charts of incidents over time

---

## ⚠️ Disclaimer

This project is intended for **educational and research purposes only**. Any deployment in real environments must comply with applicable privacy laws, data protection regulations, and institutional policies regarding surveillance and monitoring.

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

## 👨‍💻 Author

**Omkar** ([@Omkar18U](https://github.com/Omkar18U))  
Built with ❤️ using Python, Flask, and YOLOv8.
