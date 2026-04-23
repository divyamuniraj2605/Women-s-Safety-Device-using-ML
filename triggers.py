"""
Trigger Detection Module
Handles all input triggers: voice commands, sensor data, and manual button
"""

import speech_recognition as sr
import random
import time
from config import TRIGGER_KEYWORDS, DEBUG_MODE

# ==================== VOICE COMMAND DETECTION ====================

def listen_for_voice_command(timeout=5):
    """
    Listens for voice commands through the laptop microphone.
    Returns the detected keyword if found, otherwise None.
    
    Args:
        timeout (int): Maximum time to listen in seconds
        
    Returns:
        str: Detected trigger keyword or None
        
    HARDWARE INTEGRATION NOTE:
    When deploying on embedded hardware (e.g., Raspberry Pi):
    - Replace speech_recognition with a lightweight solution
    - Consider using Pocketsphinx for offline recognition
    - For very low-power devices, use a hardware voice recognition chip like LD3320
    - Optimize for wake word detection instead of continuous listening
    
    Example hardware code:
    ```python
    # Using LD3320 voice recognition chip via UART
    import serial
    uart = serial.Serial('/dev/ttyAMA0', 9600)
    uart.write(b'SET_KEYWORDS:help,danger,emergency\\n')
    response = uart.readline().decode()
    if response in TRIGGER_KEYWORDS:
        return response
    ```
    """
    recognizer = sr.Recognizer()
    
    try:
        with sr.Microphone() as source:
            if DEBUG_MODE:
                print("[VOICE] Listening for emergency keywords...")
            
            # Adjust for ambient noise
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            
            # Listen for audio input
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=3)
            
            try:
                # Convert speech to text using Google Speech Recognition
                text = recognizer.recognize_google(audio).lower()
                
                if DEBUG_MODE:
                    print(f"[VOICE] Detected: '{text}'")
                
                # Check if any trigger keyword is in the detected text
                for keyword in TRIGGER_KEYWORDS:
                    if keyword in text:
                        print(f"[VOICE] ⚠️ TRIGGER KEYWORD DETECTED: '{keyword}'")
                        return keyword
                        
            except sr.UnknownValueError:
                # Speech was unintelligible
                pass
            except sr.RequestError as e:
                print(f"[VOICE] Error with speech recognition service: {e}")
                
    except sr.WaitTimeoutError:
        # No speech detected within timeout
        pass
    except Exception as e:
        print(f"[VOICE] Error: {e}")
    
    return None


def listen_for_voice_command_continuous():
    """
    Non-blocking voice detection for use in main loop.
    Uses shorter timeout for better responsiveness.
    
    Returns:
        str: Detected keyword or None
    """
    return listen_for_voice_command(timeout=2)


# ==================== PULSE SENSOR SIMULATION ====================

def simulate_pulse_sensor():
    """
    Simulates a pulse/heart rate sensor reading.
    Returns 'normal' or 'abnormal' state.
    
    In simulation mode, this randomly generates sensor states.
    In production, this reads from actual pulse sensor hardware.
    
    Returns:
        dict: {'status': str, 'bpm': int, 'spo2': int}
        
    HARDWARE INTEGRATION NOTE:
    Replace this simulation with actual MAX30100 or MAX30102 sensor code.
    
    Required hardware:
    - MAX30100 or MAX30102 pulse oximeter and heart rate sensor
    - I2C connection to microcontroller
    
    Example hardware code:
    ```python
    from max30102 import MAX30102
    import smbus2
    
    # Initialize I2C bus and sensor
    bus = smbus2.SMBus(1)  # I2C bus 1 on Raspberry Pi
    sensor = MAX30102(i2c_bus=bus)
    
    # Read sensor data
    red, ir = sensor.read_fifo()
    heart_rate = sensor.calculate_heart_rate(red, ir)
    spo2 = sensor.calculate_spo2(red, ir)
    
    # Determine if abnormal (threshold-based detection)
    status = 'abnormal' if (heart_rate > 120 or heart_rate < 50 or spo2 < 90) else 'normal'
    
    return {
        'status': status,
        'bpm': heart_rate,
        'spo2': spo2
    }
    ```
    
    Advanced: Implement ML-based anomaly detection for better accuracy
    """
    
    # Simulation: Randomly generate abnormal state (5% chance)
    is_abnormal = random.random() < 0.05
    
    if is_abnormal:
        # Simulate abnormal readings
        bpm = random.choice([random.randint(35, 49), random.randint(121, 160)])
        spo2 = random.randint(75, 89)
        status = 'abnormal'
        print(f"[PULSE] ⚠️ ABNORMAL heart rate detected! BPM: {bpm}, SpO2: {spo2}%")
    else:
        # Simulate normal readings
        bpm = random.randint(60, 100)
        spo2 = random.randint(95, 100)
        status = 'normal'
        if DEBUG_MODE:
            print(f"[PULSE] Normal - BPM: {bpm}, SpO2: {spo2}%")
    
    return {
        'status': status,
        'bpm': bpm,
        'spo2': spo2
    }


# ==================== TILT SENSOR SIMULATION ====================

def simulate_tilt_sensor():
    """
    Simulates a tilt/fall detection sensor.
    Returns 'normal' or 'fall_detected' state.
    
    In simulation mode, this randomly generates fall events.
    In production, this reads from actual accelerometer/gyroscope.
    
    Returns:
        dict: {'status': str, 'angle': float, 'acceleration': dict}
        
    HARDWARE INTEGRATION NOTE:
    Replace with actual accelerometer/gyroscope sensor code.
    
    Recommended sensors:
    - ADXL345 (3-axis accelerometer) - Simple, affordable
    - MPU6050 (6-axis IMU) - Better for fall detection with gyroscope
    - LSM6DS3 (6-axis IMU) - Low power consumption
    
    Example hardware code:
    ```python
    from mpu6050 import MPU6050
    import math
    
    # Initialize MPU6050 on I2C
    sensor = MPU6050(0x68)  # Default I2C address
    
    # Read accelerometer data
    accel_data = sensor.get_accel_data()
    gyro_data = sensor.get_gyro_data()
    
    # Calculate tilt angle
    accel_x = accel_data['x']
    accel_y = accel_data['y']
    accel_z = accel_data['z']
    
    # Calculate pitch and roll
    pitch = math.atan2(accel_y, math.sqrt(accel_x**2 + accel_z**2)) * 180 / math.pi
    roll = math.atan2(accel_x, math.sqrt(accel_y**2 + accel_z**2)) * 180 / math.pi
    
    # Calculate total acceleration (for sudden impact detection)
    total_accel = math.sqrt(accel_x**2 + accel_y**2 + accel_z**2)
    
    # Fall detection algorithm
    # Detect if device is tilted beyond threshold OR sudden deceleration
    fall_detected = (abs(pitch) > 60 or abs(roll) > 60 or 
                     total_accel > 2.5)  # 2.5g threshold for impact
    
    status = 'fall_detected' if fall_detected else 'normal'
    
    return {
        'status': status,
        'angle': max(abs(pitch), abs(roll)),
        'acceleration': {'x': accel_x, 'y': accel_y, 'z': accel_z}
    }
    ```
    
    Advanced: Implement ML-based fall detection using temporal patterns
    """
    
    # Simulation: Randomly generate fall event (3% chance)
    is_fall = random.random() < 0.03
    
    if is_fall:
        # Simulate fall condition
        angle = random.uniform(65, 90)
        accel = {
            'x': random.uniform(-3.0, 3.0),
            'y': random.uniform(-3.0, 3.0),
            'z': random.uniform(-3.0, -1.0)  # Negative Z indicates fall
        }
        status = 'fall_detected'
        print(f"[TILT] ⚠️ FALL DETECTED! Angle: {angle:.1f}°")
    else:
        # Simulate normal orientation
        angle = random.uniform(0, 15)
        accel = {
            'x': random.uniform(-0.2, 0.2),
            'y': random.uniform(-0.2, 0.2),
            'z': random.uniform(0.9, 1.1)  # Normal Z ~1g
        }
        status = 'normal'
        if DEBUG_MODE:
            print(f"[TILT] Normal - Angle: {angle:.1f}°")
    
    return {
        'status': status,
        'angle': angle,
        'acceleration': accel
    }


# ==================== MANUAL BUTTON SIMULATION ====================

def check_manual_button():
    """
    Checks if the manual emergency button has been pressed.
    
    In simulation mode, this checks for keyboard input.
    In production, this reads from a physical button via GPIO.
    
    Returns:
        bool: True if button pressed, False otherwise
        
    HARDWARE INTEGRATION NOTE:
    Replace with actual GPIO button reading code.
    
    Hardware setup:
    - Connect push button between GPIO pin and GND
    - Enable internal pull-up resistor
    - Button press = LOW signal
    
    Example hardware code (Raspberry Pi):
    ```python
    import RPi.GPIO as GPIO
    from config import MANUAL_BUTTON_PIN
    
    # Setup GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(MANUAL_BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    
    # Check button state
    button_pressed = not GPIO.input(MANUAL_BUTTON_PIN)  # Active LOW
    
    if button_pressed:
        # Debounce delay
        time.sleep(0.05)
        if not GPIO.input(MANUAL_BUTTON_PIN):
            return True
    
    return False
    ```
    
    For Arduino-based systems:
    ```cpp
    const int buttonPin = 2;
    pinMode(buttonPin, INPUT_PULLUP);
    bool pressed = (digitalRead(buttonPin) == LOW);
    ```
    """
    
    # In simulation mode, we don't actively check for button presses
    # The main loop will handle keyboard input simulation
    # This function is a placeholder for hardware integration
    
    return False


def simulate_manual_button_press():
    """
    Simulates a manual button press for testing.
    This is called when user presses a key in simulation mode.
    
    Returns:
        bool: Always returns True to indicate button was pressed
    """
    print("[BUTTON] 🔴 MANUAL EMERGENCY BUTTON PRESSED!")
    return True


# ==================== TRIGGER CHECKING UTILITY ====================

def check_all_triggers():
    """
    Checks all trigger sources and returns the first active trigger.
    
    Returns:
        dict: {'type': str, 'data': dict} or None if no trigger
        
    Trigger types:
    - 'voice': Voice command detected
    - 'pulse': Abnormal heart rate detected
    - 'tilt': Fall detected
    - 'manual': Manual button pressed
    """
    
    # Check voice command (non-blocking)
    voice_keyword = listen_for_voice_command_continuous()
    if voice_keyword:
        return {
            'type': 'voice',
            'data': {'keyword': voice_keyword}
        }
    
    # Check pulse sensor
    pulse_data = simulate_pulse_sensor()
    if pulse_data['status'] == 'abnormal':
        return {
            'type': 'pulse',
            'data': pulse_data
        }
    
    # Check tilt sensor
    tilt_data = simulate_tilt_sensor()
    if tilt_data['status'] == 'fall_detected':
        return {
            'type': 'tilt',
            'data': tilt_data
        }
    
    # Check manual button
    if check_manual_button():
        return {
            'type': 'manual',
            'data': {'pressed': True}
        }
    
    return None
