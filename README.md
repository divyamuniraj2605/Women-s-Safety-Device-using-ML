# 🛡️ IoT-Enabled Wearable Women's Safety Device

A comprehensive IoT safety device with multi-sensor alerts, voice recognition, and AI-powered visual threat verification.

## 📋 Project Overview

This project implements a wearable safety device designed to automatically detect emergency situations and alert designated contacts. The system uses multiple trigger mechanisms and incorporates innovative AI-based visual verification to minimize false alarms.

### Key Features

- **Multi-Modal Trigger Detection**
  - 🎤 Voice command recognition (keywords: "help", "danger", "emergency", "alert")
  - ❤️ Abnormal heart rate/pulse detection
  - 📐 Fall detection via tilt/accelerometer sensors
  - 🔴 Manual emergency button

- **AI-Powered Verification**
  - Visual threat assessment using multimodal LLM
  - Prevents false alarms from voice triggers
  - Real-time image capture and analysis

- **Comprehensive Alert System**
  - 📱 SMS alerts to multiple emergency contacts
  - 📍 GPS location tracking
  - 🖼️ Live camera image capture
  - ☁️ Cloud logging to ThingSpeak platform

### Current Status

✅ **Simulation Mode**: Fully functional on laptop (Windows/macOS/Linux)
⏳ **Hardware Mode**: Ready for integration (detailed comments provided)

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         MAIN CONTROL LOOP                       │
│                         (main.py)                               │
└───────────────┬─────────────────────────────┬───────────────────┘
                │                             │
                ▼                             ▼
    ┌───────────────────────┐    ┌───────────────────────┐
    │  TRIGGER DETECTION    │    │  VISUAL VERIFICATION  │
    │  (triggers.py)        │    │  (verification.py)    │
    ├───────────────────────┤    ├───────────────────────┤
    │ • Voice Recognition   │    │ • Webcam Capture      │
    │ • Pulse Sensor        │    │ • LLM Analysis        │
    │ • Tilt Sensor         │    │ • Threat Assessment   │
    │ • Manual Button       │    └───────────────────────┘
    └───────────────────────┘
                │
                ▼
    ┌───────────────────────────────────────────┐
    │  ALERT SYSTEM (alerts.py)                 │
    ├───────────────────────────────────────────┤
    │ • GPS Location                            │
    │ • SMS Notifications                       │
    │ • ThingSpeak Cloud Logging                │
    └───────────────────────────────────────────┘
                │
                ▼
    ┌───────────────────────────────────────────┐
    │  CONFIGURATION (config.py)                │
    ├───────────────────────────────────────────┤
    │ • Emergency Contacts                      │
    │ • Trigger Keywords                        │
    │ • API Keys & Settings                     │
    └───────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
Safety device_ECE/
│
├── main.py                    # Main application entry point
├── triggers.py                # Trigger detection module
├── verification.py            # Visual verification module
├── alerts.py                  # Alert and notification module
├── config.py                  # Configuration settings
├── requirements.txt           # Python dependencies
├── README.md                  # This file
│
├── captured_images/           # Stored webcam captures (auto-created)
│   └── capture_YYYYMMDD_HHMMSS.jpg
│
├── alert_log_YYYYMM.json     # Monthly alert logs (auto-created)
│
└── models/                    # LLM models (future use)
    └── llava-v1.5-7b/         # Local multimodal LLM
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Webcam (built-in or USB)
- Microphone
- Internet connection (for GPS and ThingSpeak)

### Installation

1. **Clone or download the project**
   ```bash
   cd "C:\project\Safety device_ECE"
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

   **Note for PyAudio**: If you encounter issues installing PyAudio:
   - **Windows**: Download the appropriate wheel from [here](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio)
   - **macOS**: `brew install portaudio && pip install pyaudio`
   - **Linux**: `sudo apt-get install portaudio19-dev && pip install pyaudio`

3. **Configure the system**
   - Open `config.py`
   - Update emergency contact numbers in `EMERGENCY_CONTACTS`
   - (Optional) Add your ThingSpeak API key for cloud logging

4. **Run the application**
   ```bash
   python main.py
   ```

---

## 📖 How to Use

### Simulation Mode (Current)

1. **Start the application**
   ```bash
   python main.py
   ```

2. **Trigger an emergency alert**

   **Option A: Voice Command**
   - Say "help", "danger", "emergency", or "alert" near your microphone
   - System will capture image from webcam
   - You'll be prompted to verify if the image shows a threat
   - Alert sent only if threat confirmed

   **Option B: Manual Button**
   - Press `M` + Enter in the console
   - Immediate alert (no verification)

   **Option C: Simulated Sensors**
   - Pulse and tilt sensors randomly generate abnormal readings
   - Immediate alert (no verification)

3. **View system status**
   - Press `S` + Enter

4. **Quit application**
   - Press `Q` + Enter or `Ctrl+C`

### Alert Flow

#### Voice Trigger (with Verification)
```
Voice Keyword Detected
    ↓
Capture Webcam Image
    ↓
Analyze with LLM
    ↓
Threat Detected? ─── No → Return to Standby
    ↓ Yes
Send Alert (SMS + GPS + Cloud)
```

#### Other Triggers (Immediate Alert)
```
Sensor/Manual Trigger
    ↓
Send Alert (SMS + GPS + Cloud)
```

---

## ⚙️ Configuration

### config.py Settings

```python
# Emergency Contacts
EMERGENCY_CONTACTS = [
    "+1234567890",  # Replace with actual numbers
    "+0987654321",
    "+1122334455"
]

# Voice Trigger Keywords
TRIGGER_KEYWORDS = ["help", "danger", "emergency", "alert"]

# ThingSpeak Configuration
THINGSPEAK_API_KEY = "YOUR_API_KEY"  # Get from thingspeak.com
THINGSPEAK_CHANNEL_ID = "YOUR_CHANNEL_ID"

# Sensor Check Intervals (seconds)
PULSE_CHECK_INTERVAL = 3
TILT_CHECK_INTERVAL = 2
VOICE_CHECK_INTERVAL = 1
```

### ThingSpeak Setup

1. Create account at [thingspeak.com](https://thingspeak.com)
2. Create a new channel with fields:
   - Field 1: Latitude
   - Field 2: Longitude
   - Field 3: Trigger Type
   - Field 4: Timestamp
   - Field 5: Alert Status
3. Copy your Write API Key
4. Update `THINGSPEAK_API_KEY` in `config.py`

---

## 🔧 Hardware Integration

### Ready for Real Hardware!

The code includes detailed comments for hardware integration. Here's what you need:

#### Required Components

1. **Microcontroller**: Raspberry Pi 4 or similar
2. **Sensors**:
   - MAX30100/MAX30102 (Pulse/SpO2 sensor)
   - MPU6050 or ADXL345 (Accelerometer/Gyroscope)
3. **Camera**: Raspberry Pi Camera Module or USB webcam
4. **Communication**:
   - SIM800L/SIM900 GSM module (for SMS)
   - NEO-6M GPS module
5. **Input**: Push button
6. **Power**: Rechargeable battery pack (5V, 2A minimum)

#### Hardware Integration Steps

1. **GPIO Pin Mapping**: See `config.py` for pin assignments
2. **I2C Sensors**: Connect to I2C bus (SDA/SCL)
3. **UART Devices**: Connect GSM and GPS to UART pins
4. **Camera**: Use CSI connector or USB
5. **Button**: Connect with pull-up resistor

Each function in the code has detailed hardware integration comments. Search for:
```python
# HARDWARE INTEGRATION NOTE:
# Example hardware code:
```

---

## 🧪 Testing

### Test Individual Modules

```bash
# Test triggers only
python -c "from triggers import *; print(listen_for_voice_command_continuous())"

# Test image capture
python -c "from verification import *; print(capture_image())"

# Test GPS location
python -c "from alerts import *; print(get_gps_location())"

# Test connectivity
python -c "from alerts import *; print(test_connectivity())"
```

---

## 📊 System Logs

### Alert Logs
- Location: `alert_log_YYYYMM.json`
- Format: JSON
- Contains: Timestamp, trigger type, location, status

### Captured Images
- Location: `captured_images/`
- Format: JPEG
- Naming: `capture_YYYYMMDD_HHMMSS.jpg`

---

## 🔒 Security & Privacy

- All processing happens locally (simulation mode)
- Images are stored locally only
- GPS data from IP geolocation (approximate)
- ThingSpeak data is encrypted in transit (HTTPS)
- For production: Use local LLM for privacy

---

## 🐛 Troubleshooting

### Common Issues

**1. Microphone not working**
```bash
# Check microphone access
python -c "import speech_recognition as sr; print(sr.Microphone.list_microphone_names())"
```

**2. Webcam not detected**
```bash
# Test webcam
python -c "import cv2; print(cv2.VideoCapture(0).isOpened())"
```

**3. No GPS location**
- Check internet connection
- IP-based geolocation is approximate
- For accurate location, use real GPS module

**4. ThingSpeak errors**
- Verify API key in `config.py`
- Check internet connection
- ThingSpeak has rate limits (15 sec minimum between updates)

---

## 🚀 Future Enhancements

### Planned Features

- [ ] Mobile app for real-time monitoring
- [ ] Integration with local emergency services
- [ ] Battery life optimization
- [ ] Encrypted communication
- [ ] Machine learning model training for threat detection
- [ ] Multi-language support
- [ ] Geofencing alerts
- [ ] Historical data analytics dashboard

### LLM Integration

To use a real local LLM:

1. Download LLaVA model:
   ```bash
   # Download from Hugging Face
   git lfs install
   git clone https://huggingface.co/liuhaotian/llava-v1.5-7b
   ```

2. Install llama-cpp-python:
   ```bash
   pip install llama-cpp-python
   ```

3. Uncomment LLM code in `verification.py`

---

## 👥 Contributing

This is a university project, but suggestions are welcome!

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📄 License

This project is developed for educational purposes as part of a university IoT design course.

---

## 📞 Support

For questions or issues:
- Check the troubleshooting section above
- Review hardware integration comments in code
- Consult your course instructor

---

## 🙏 Acknowledgments

- Speech Recognition: Google Speech API
- Computer Vision: OpenCV
- Location Services: Geocoder library
- Cloud Platform: ThingSpeak by MathWorks
- LLM Framework: llama.cpp, LLaVA

---

## ⚠️ Disclaimer

This device is designed as a safety aid and should not be considered a replacement for proper safety precautions or emergency services. Always contact local emergency services (911, 112, etc.) in case of actual emergencies.

---

**Stay Safe! 💪🛡️**
