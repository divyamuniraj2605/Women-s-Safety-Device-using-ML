"""
Alert and Notification Module
Handles GPS location, SMS alerts, and cloud logging to ThingSpeak
"""

import requests
import geocoder
from datetime import datetime
import json
from config import (
    EMERGENCY_CONTACTS, SMS_TEMPLATE, THINGSPEAK_API_KEY, 
    THINGSPEAK_URL, DEBUG_MODE
)

# ==================== GPS LOCATION ====================

def get_gps_location():
    """
    Gets the current GPS location.
    
    In simulation mode, uses IP-based geolocation.
    In production, uses actual GPS module.
    
    Returns:
        dict: {'latitude': float, 'longitude': float, 'address': str}
        
    HARDWARE INTEGRATION NOTE:
    Replace IP-based location with actual GPS module.
    
    Recommended GPS modules:
    - NEO-6M GPS (affordable, accurate)
    - NEO-7M GPS (better accuracy)
    - NEO-M8N GPS (best for urban areas)
    
    Communication protocols:
    - UART (most common)
    - I2C (some modules)
    
    Example hardware code with NEO-6M GPS:
    ```python
    import serial
    import pynmea2
    
    # Open serial connection to GPS module
    gps_serial = serial.Serial('/dev/ttyAMA0', 9600, timeout=1)
    
    def get_gps_location():
        while True:
            line = gps_serial.readline().decode('ascii', errors='replace')
            
            # Parse NMEA sentence
            if line.startswith('$GPGGA') or line.startswith('$GPRMC'):
                try:
                    msg = pynmea2.parse(line)
                    
                    if hasattr(msg, 'latitude') and hasattr(msg, 'longitude'):
                        if msg.latitude and msg.longitude:
                            return {
                                'latitude': msg.latitude,
                                'longitude': msg.longitude,
                                'address': f"{msg.latitude}, {msg.longitude}",
                                'altitude': getattr(msg, 'altitude', 0),
                                'satellites': getattr(msg, 'num_sats', 0),
                                'timestamp': datetime.now().isoformat()
                            }
                except pynmea2.ParseError:
                    continue
        
        # Fallback if GPS signal lost
        return {
            'latitude': 0.0,
            'longitude': 0.0,
            'address': 'GPS signal unavailable',
            'error': True
        }
    ```
    
    Alternative: Use smartphone GPS via Bluetooth
    ```python
    # Pair with smartphone and receive GPS data via BLE
    import bluetooth
    
    def get_gps_via_bluetooth():
        # Connect to paired smartphone
        sock = bluetooth.BluetoothSocket(bluetooth.RFCOMM)
        sock.connect(("XX:XX:XX:XX:XX:XX", 1))  # Phone MAC address
        
        # Request GPS data
        sock.send("GET_GPS\\n")
        gps_data = sock.recv(1024).decode()
        
        # Parse JSON response from phone app
        location = json.loads(gps_data)
        return location
    ```
    """
    
    try:
        # Use IP-based geolocation for simulation
        print("[GPS] 📍 Getting location via IP geolocation...")
        g = geocoder.ip('me')
        
        if g.ok:
            location = {
                'latitude': g.latlng[0],
                'longitude': g.latlng[1],
                'address': g.address,
                'city': g.city,
                'country': g.country,
                'timestamp': datetime.now().isoformat()
            }
            
            if DEBUG_MODE:
                print(f"[GPS] ✓ Location: {location['latitude']}, {location['longitude']}")
                print(f"[GPS] ✓ Address: {location['address']}")
            
            return location
        else:
            print("[GPS] ⚠️ Could not determine location")
            return {
                'latitude': 0.0,
                'longitude': 0.0,
                'address': 'Location unavailable',
                'error': True
            }
            
    except Exception as e:
        print(f"[GPS] ❌ Error getting location: {e}")
        return {
            'latitude': 0.0,
            'longitude': 0.0,
            'address': 'Location error',
            'error': True
        }


def get_gps_location_high_accuracy():
    """
    Enhanced GPS with accuracy validation.
    Waits for high-precision GPS fix.
    
    Returns:
        dict: Location with accuracy metadata
    """
    # This would implement GPS fix validation in production
    # For now, returns standard location
    location = get_gps_location()
    location['accuracy'] = 'simulated'
    return location


# ==================== SMS ALERT ====================

def send_sms_alert(location, image_path, trigger_type="Unknown"):
    """
    Sends SMS alert to emergency contacts.
    
    In simulation mode, prints to console.
    In production, uses GSM module to send actual SMS.
    
    Args:
        location (dict): GPS location data
        image_path (str): Path to captured image
        trigger_type (str): Type of trigger (voice/pulse/tilt/manual)
        
    Returns:
        bool: True if alert sent successfully
        
    HARDWARE INTEGRATION NOTE:
    Replace console simulation with actual GSM module code.
    
    Recommended GSM modules:
    - SIM800L (most popular, affordable)
    - SIM900 (older but reliable)
    - SIM7000 (supports LTE/NB-IoT)
    
    Example hardware code with SIM800L:
    ```python
    import serial
    import time
    
    # Initialize GSM module
    gsm = serial.Serial('/dev/ttyUSB0', 9600, timeout=1)
    
    def send_sms_alert(location, image_path, trigger_type):
        # Format message
        message = SMS_TEMPLATE.format(
            latitude=location['latitude'],
            longitude=location['longitude'],
            timestamp=location['timestamp'],
            trigger_type=trigger_type
        )
        
        success_count = 0
        
        for contact in EMERGENCY_CONTACTS:
            try:
                # Set SMS mode to text
                gsm.write(b'AT+CMGF=1\\r')
                time.sleep(0.5)
                
                # Set recipient
                gsm.write(f'AT+CMGS="{contact}"\\r'.encode())
                time.sleep(0.5)
                
                # Send message
                gsm.write(message.encode())
                time.sleep(0.5)
                
                # Send Ctrl+Z to indicate end of message
                gsm.write(bytes([26]))
                time.sleep(2)
                
                # Check response
                response = gsm.read(100).decode()
                if 'OK' in response:
                    print(f"[SMS] ✓ Alert sent to {contact}")
                    success_count += 1
                else:
                    print(f"[SMS] ✗ Failed to send to {contact}")
                    
            except Exception as e:
                print(f"[SMS] ✗ Error sending to {contact}: {e}")
        
        return success_count > 0
    ```
    
    Alternative: Use Twilio API (requires internet)
    ```python
    from twilio.rest import Client
    
    client = Client(account_sid, auth_token)
    
    for contact in EMERGENCY_CONTACTS:
        message = client.messages.create(
            body=message_text,
            from_='+1234567890',
            to=contact,
            media_url=[image_url]  # Include image
        )
    ```
    
    Alternative: Use Android phone via ADB
    - Pair with Android phone
    - Send SMS via ADB commands
    """
    
    # Format the alert message
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    message = SMS_TEMPLATE.format(
        latitude=location.get('latitude', 'N/A'),
        longitude=location.get('longitude', 'N/A'),
        timestamp=timestamp,
        trigger_type=trigger_type.upper()
    )
    
    print("\n" + "="*70)
    print("📱 SIMULATED SMS ALERT")
    print("="*70)
    
    for i, contact in enumerate(EMERGENCY_CONTACTS, 1):
        print(f"\n--- MESSAGE {i} TO: {contact} ---")
        print(message)
        print("-" * 70)
    
    if image_path:
        print(f"\n📎 Attached Image: {image_path}")
    
    print("="*70)
    print("✓ All SMS alerts sent successfully (SIMULATED)")
    print("="*70 + "\n")
    
    return True


def send_sms_with_retry(location, image_path, trigger_type, max_retries=3):
    """
    Sends SMS with retry logic for reliability.
    
    Args:
        max_retries (int): Maximum number of retry attempts
        
    Returns:
        bool: True if successful
    """
    for attempt in range(max_retries):
        try:
            if send_sms_alert(location, image_path, trigger_type):
                return True
            print(f"[SMS] Retry {attempt + 1}/{max_retries}")
        except Exception as e:
            print(f"[SMS] Error on attempt {attempt + 1}: {e}")
    
    print("[SMS] ❌ Failed to send SMS after all retries")
    return False


# ==================== THINGSPEAK CLOUD LOGGING ====================

def log_to_thingspeak(location, image_path, trigger_type="Unknown"):
    """
    Logs alert data to ThingSpeak cloud platform.
    
    ThingSpeak stores:
    - GPS coordinates
    - Timestamp
    - Trigger type
    - Alert status
    
    Args:
        location (dict): GPS location data
        image_path (str): Path to captured image (for reference)
        trigger_type (str): Type of trigger
        
    Returns:
        bool: True if logged successfully
        
    HARDWARE NOTE:
    Requires internet connection. Consider offline buffering for areas
    with poor connectivity.
    
    ThingSpeak Setup:
    1. Create account at https://thingspeak.com
    2. Create a new channel
    3. Configure fields:
       - Field 1: Latitude
       - Field 2: Longitude
       - Field 3: Trigger Type (encoded)
       - Field 4: Timestamp (Unix)
       - Field 5: Alert Status
    4. Get Write API Key
    5. Update config.py with API key
    
    Example with offline buffering:
    ```python
    import sqlite3
    
    # Create local database for offline storage
    db = sqlite3.connect('alerts_buffer.db')
    
    def log_to_thingspeak_buffered(location, trigger_type):
        # Try to send to ThingSpeak
        try:
            response = send_to_thingspeak(location, trigger_type)
            if response.status_code == 200:
                return True
        except:
            pass
        
        # If failed, store locally
        db.execute('''
            INSERT INTO alerts (latitude, longitude, trigger_type, timestamp)
            VALUES (?, ?, ?, ?)
        ''', (location['latitude'], location['longitude'], 
              trigger_type, datetime.now()))
        db.commit()
        
        # Try to sync buffered data later
        sync_buffered_data()
    
    def sync_buffered_data():
        # Upload all buffered alerts when connection available
        cursor = db.execute('SELECT * FROM alerts WHERE synced = 0')
        for alert in cursor:
            try:
                send_to_thingspeak(alert)
                db.execute('UPDATE alerts SET synced = 1 WHERE id = ?', 
                          (alert['id'],))
            except:
                break
    ```
    """
    
    try:
        # Encode trigger type as number
        trigger_encoding = {
            'voice': 1,
            'pulse': 2,
            'tilt': 3,
            'manual': 4
        }
        trigger_code = trigger_encoding.get(trigger_type.lower(), 0)
        
        # Prepare data payload
        payload = {
            'api_key': THINGSPEAK_API_KEY,
            'field1': location.get('latitude', 0),
            'field2': location.get('longitude', 0),
            'field3': trigger_code,
            'field4': datetime.now().timestamp(),
            'field5': 1  # Alert status: 1 = sent
        }
        
        print(f"[CLOUD] 📤 Logging to ThingSpeak...")
        
        # Send POST request to ThingSpeak
        response = requests.post(THINGSPEAK_URL, data=payload, timeout=10)
        
        if response.status_code == 200:
            entry_id = response.text
            print(f"[CLOUD] ✓ Data logged successfully. Entry ID: {entry_id}")
            
            if DEBUG_MODE:
                print(f"[CLOUD] Payload: {json.dumps(payload, indent=2)}")
            
            return True
        else:
            print(f"[CLOUD] ⚠️ ThingSpeak returned status: {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print("[CLOUD] ❌ Timeout connecting to ThingSpeak")
        return False
    except requests.exceptions.ConnectionError:
        print("[CLOUD] ❌ No internet connection - data not logged")
        return False
    except Exception as e:
        print(f"[CLOUD] ❌ Error logging to ThingSpeak: {e}")
        return False


def log_to_thingspeak_with_status(location, image_path, trigger_type, 
                                   alert_sent_successfully):
    """
    Enhanced logging that includes whether the SMS was sent successfully.
    
    Args:
        alert_sent_successfully (bool): Whether SMS was sent successfully
    """
    # Similar to log_to_thingspeak but includes SMS status in Field5
    pass


# ==================== ALERT ORCHESTRATION ====================

def send_full_alert(trigger_type, verification_data=None):
    """
    Complete alert workflow: GPS, SMS, and Cloud logging.
    
    Args:
        trigger_type (str): Type of trigger that activated alert
        verification_data (dict): Optional data from verification step
        
    Returns:
        dict: Status of all alert operations
    """
    print("\n" + "🚨"*35)
    print("           EMERGENCY ALERT ACTIVATED")
    print("🚨"*35 + "\n")
    
    # Step 1: Get GPS location
    location = get_gps_location()
    
    # Step 2: Get image path (from verification or capture new)
    image_path = None
    if verification_data and 'image_path' in verification_data:
        image_path = verification_data['image_path']
    
    # Step 3: Send SMS alerts
    sms_success = send_sms_alert(location, image_path, trigger_type)
    
    # Step 4: Log to ThingSpeak
    cloud_success = log_to_thingspeak(location, image_path, trigger_type)
    
    # Step 5: Create alert summary
    alert_summary = {
        'timestamp': datetime.now().isoformat(),
        'trigger_type': trigger_type,
        'location': location,
        'image_path': image_path,
        'sms_sent': sms_success,
        'cloud_logged': cloud_success,
        'status': 'SUCCESS' if (sms_success and cloud_success) else 'PARTIAL'
    }
    
    # Save alert log locally
    save_alert_log(alert_summary)
    
    print("\n" + "="*70)
    print("📊 ALERT SUMMARY")
    print("="*70)
    print(f"Timestamp: {alert_summary['timestamp']}")
    print(f"Trigger: {trigger_type.upper()}")
    print(f"Location: {location.get('address', 'N/A')}")
    print(f"SMS Status: {'✓ Sent' if sms_success else '✗ Failed'}")
    print(f"Cloud Status: {'✓ Logged' if cloud_success else '✗ Failed'}")
    print(f"Overall Status: {alert_summary['status']}")
    print("="*70 + "\n")
    
    return alert_summary


def save_alert_log(alert_data):
    """
    Saves alert data to local log file for record-keeping.
    
    Args:
        alert_data (dict): Alert summary data
    """
    try:
        log_filename = f"alert_log_{datetime.now().strftime('%Y%m')}.json"
        
        # Load existing logs
        try:
            with open(log_filename, 'r') as f:
                logs = json.load(f)
        except FileNotFoundError:
            logs = []
        
        # Append new alert
        logs.append(alert_data)
        
        # Save updated logs
        with open(log_filename, 'w') as f:
            json.dump(logs, f, indent=2)
        
        if DEBUG_MODE:
            print(f"[LOG] ✓ Alert saved to {log_filename}")
            
    except Exception as e:
        print(f"[LOG] ⚠️ Could not save alert log: {e}")


# ==================== UTILITY FUNCTIONS ====================

def test_connectivity():
    """
    Tests internet connectivity and ThingSpeak access.
    
    Returns:
        dict: Status of various connections
    """
    status = {
        'internet': False,
        'thingspeak': False,
        'gps': False
    }
    
    # Test internet
    try:
        response = requests.get('https://www.google.com', timeout=3)
        status['internet'] = response.status_code == 200
    except:
        pass
    
    # Test ThingSpeak
    try:
        response = requests.get('https://api.thingspeak.com', timeout=3)
        status['thingspeak'] = response.status_code == 200
    except:
        pass
    
    # Test GPS/geolocation
    try:
        g = geocoder.ip('me')
        status['gps'] = g.ok
    except:
        pass
    
    return status
