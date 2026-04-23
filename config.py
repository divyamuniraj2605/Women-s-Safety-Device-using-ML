"""
Configuration file for Women's Safety Device
Contains all configurable parameters and constants
"""

# ==================== TRIGGER SETTINGS ====================
# Voice command keywords that will trigger the system
TRIGGER_KEYWORDS = ["help", "danger", "emergency", "alert"]

# Sensor simulation settings
PULSE_CHECK_INTERVAL = 3  # Seconds between pulse checks
TILT_CHECK_INTERVAL = 2   # Seconds between tilt checks
VOICE_CHECK_INTERVAL = 1  # Seconds between voice checks

# Pulse sensor thresholds (for future hardware integration)
PULSE_MIN_NORMAL = 60  # BPM
PULSE_MAX_NORMAL = 100  # BPM

# ==================== CAMERA SETTINGS ====================
CAMERA_INDEX = 0  # Default webcam (0 for built-in, 1 for external)
IMAGE_SAVE_PATH = "captured_images"
IMAGE_FORMAT = "jpg"

# ==================== ALERT SETTINGS ====================
# Emergency contact numbers (to be used with real GSM module)
EMERGENCY_CONTACTS = [
    "+1234567890",
    "+0987654321",
    "+1122334455"
]

# SMS message template
SMS_TEMPLATE = """
🚨 EMERGENCY ALERT 🚨
Location: {latitude}, {longitude}
Time: {timestamp}
Trigger: {trigger_type}
Google Maps: https://maps.google.com/?q={latitude},{longitude}

This is an automated alert from the Women's Safety Device.
"""

# ==================== THINGSPEAK SETTINGS ====================
# ThingSpeak Cloud Configuration
# Register at https://thingspeak.com/ to get your API key
THINGSPEAK_API_KEY = "YOUR_THINGSPEAK_API_KEY"  # TODO: Replace with actual API key
THINGSPEAK_CHANNEL_ID = "YOUR_CHANNEL_ID"       # TODO: Replace with actual channel ID
THINGSPEAK_URL = f"https://api.thingspeak.com/update"

# ThingSpeak field mapping
# Field1: Latitude
# Field2: Longitude
# Field3: Trigger Type (encoded: 1=Voice, 2=Pulse, 3=Tilt, 4=Manual)
# Field4: Timestamp
# Field5: Alert Status (1=Sent, 0=Failed)

# ==================== LLM SETTINGS ====================
# Settings for multimodal LLM verification
LLM_MODEL_PATH = "models/llava-v1.5-7b"  # TODO: Path to local LLaVA model
LLM_PROMPT = """Analyze this image carefully for signs of human distress, danger, or threatening situations. 
Look for:
- Signs of physical struggle or violence
- Expressions of fear or distress
- Threatening individuals or weapons
- Dangerous environments or situations

Respond with ONLY one word: 'THREAT' if you detect danger, or 'SAFE' if the situation appears normal.

Response:"""

# LLM confidence threshold (for future ML integration)
LLM_CONFIDENCE_THRESHOLD = 0.75

# ==================== SYSTEM SETTINGS ====================
# General system configuration
DEBUG_MODE = True  # Set to False in production
LOG_FILE = "safety_device.log"
AUTO_RESTART_ON_ERROR = True

# Verification bypass (for testing)
SKIP_LLM_VERIFICATION = False  # Set to True to skip LLM verification during testing

# ==================== HARDWARE PIN MAPPINGS ====================
# These will be used when integrating with actual hardware
# Using GPIO pin numbering for Raspberry Pi or similar

# Button Configuration
MANUAL_BUTTON_PIN = 17  # GPIO pin for manual trigger button

# Sensor Pins
PULSE_SENSOR_SDA = 2    # I2C SDA pin for MAX30100/MAX30102
PULSE_SENSOR_SCL = 3    # I2C SCL pin for MAX30100/MAX30102

TILT_SENSOR_PIN = 27    # GPIO pin for SW-520D tilt sensor or ADXL345

# GSM Module (SIM800L)
GSM_TX_PIN = 14  # UART TX
GSM_RX_PIN = 15  # UART RX

# Camera Module (for embedded systems)
CAMERA_CSI_ENABLED = True  # True for Raspberry Pi Camera Module

# Status LED Pins
LED_STATUS_PIN = 22      # Green LED for normal operation
LED_ALERT_PIN = 23       # Red LED for alert status

# ==================== SIMULATION MODE FLAGS ====================
SIMULATION_MODE = True  # Currently running in simulation mode on laptop
