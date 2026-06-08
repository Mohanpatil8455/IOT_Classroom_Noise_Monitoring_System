# 🎓 Smart Classroom Noise Monitoring and Voice Alert System

An IoT-based real-time noise monitoring system for classrooms using NodeMCU ESP8266, Flask, and SQLite.

---

## 📌 Project Overview

This system continuously monitors classroom noise levels and provides:
- Real-time dB readings on LCD display
- LED indicators (Green / Yellow / Red) based on noise level
- Buzzer alert for high noise
- Live web dashboard with graphs
- Email alerts when noise stays high
- Historical hourly and daily data analysis

---

## 👨‍💻 Team Members

| Name | USN |
|------|-----|
| Mohan Bhimarao Patil | 1DS25CS409 |
| Ningappa Shivabasu Padatari | 1DS25CS411 |
| Balaram | 1DS22CS057 |

**Guide:** Prof. Punith  
**Department:** Computer Science and Engineering  
**College:** Dayananda Sagar College of Engineering, Bangalore  
**Academic Year:** 2025-26 | 4th Semester

---

## 🛠️ Hardware Components

| Component | Purpose |
|-----------|---------|
| NodeMCU ESP8266 | Main controller + WiFi |
| MAX4466 Microphone | Sound detection |
| LCD 16x2 (I2C) | Local display |
| Green LED | QUIET indicator |
| Yellow LED | MODERATE indicator |
| Red LED | NOISY indicator |
| Active Buzzer | Audio alert |
| 220Ω Resistors (x3) | LED current limiting |

---

## ⚙️ Pin Configuration

| Component | Pin | NodeMCU Pin |
|-----------|-----|-------------|
| MAX4466 OUT | Analog | A0 |
| MAX4466 VCC | Power | 3.3V |
| LCD SDA | I2C Data | D2 |
| LCD SCL | I2C Clock | D1 |
| Green LED | Digital | D5 |
| Yellow LED | Digital | D6 |
| Red LED | Digital | D7 |
| Buzzer I/O | Digital | D4 |

---

## 💻 Software Requirements

- Arduino IDE 2.x
- Python 3.x
- Flask 3.x
- SQLite (built-in)
- Libraries: `LiquidCrystal_I2C`, `ESP8266WiFi`, `ESP8266HTTPClient`

---

## 🚀 How to Run

### 1. Flash Arduino Code
- Open `arduino_code/noise_monitor.ino` in Arduino IDE
- Update WiFi credentials and Flask server IP:
```cpp
const char* ssid     = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";
const char* serverIP = "YOUR_LAPTOP_IP";
```
- Upload to NodeMCU

### 2. Run Flask Server
```bash
cd flask_app
pip install flask
python app.py
```

### 3. Open Dashboard
- Find your laptop IP using `ipconfig`
- Open browser and go to:
```
http://YOUR_LAPTOP_IP:5000
```

---

## 📊 Noise Classification

| Status | dB Range | LED | Buzzer |
|--------|----------|-----|--------|
| QUIET | 0 - 44 dB | Green ON | OFF |
| MODERATE | 45 - 69 dB | Yellow ON | OFF |
| NOISY | 70+ dB | Red ON | ON |

---

## 📐 Harmful Noise Percentage Formula

```
Percentage = ((dB - 35) / 35) × 100
```

| dB | Percentage |
|----|------------|
| 35 dB | 0% |
| 52.5 dB | 50% |
| 70 dB | 100% |
| 87.5 dB | 150% |

---

## 📁 Project Structure

```
IOT_Classroom_Noise_Monitoring_System/
│
├── arduino_code/
│   └── noise_monitor.ino       ← NodeMCU firmware
│
├── flask_app/
│   ├── app.py                  ← Flask backend
│   ├── noise_data.db           ← SQLite database (auto created)
│   ├── templates/
│   │   ├── index.html          ← Live dashboard
│   │   └── history.html        ← History page
│   └── static/
│       ├── style.css           ← Stylesheet
│       └── script.js           ← Dashboard JavaScript
│
└── README.md
```

---

## 🔔 Email Alert Setup

1. Enable 2-Step Verification on Gmail
2. Generate App Password from Google Account settings
3. Update in `app.py`:
```python
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"
RECEIVER_EMAIL = "receiver_email@gmail.com"
```

Email is sent when noise stays above 75 dB for 10 seconds.  
Cooldown: 5 minutes between alerts.

---

## 📚 Reference

Rafiq, A. A., Riyanto, S. D., & Susanti, H. (2023). *Noise Detection System in The Classroom Using Sound Sensors and NodeMCU ESP8266*. Journal of Electronics Technology Exploration, 1(1), 1–14.

---

## 📄 License

This project is developed for academic purposes at Dayananda Sagar College of Engineering.
