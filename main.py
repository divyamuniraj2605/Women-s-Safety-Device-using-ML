"""
IoT-Enabled Wearable Women Safety Device
Main Application Entry Point

This is the main orchestration script that coordinates all subsystems:
- Trigger detection (voice, sensors, manual)
- Visual verification (LLM-based threat analysis)
- Alert system (SMS, GPS, cloud logging)

Author: Safety Device Project Team
Course: University IoT Design Course
"""

import time
import sys
import os
from datetime import datetime

# Import custom modules
import config
from triggers import (
    listen_for_voice_command_continuous,
    simulate_pulse_sensor,
    simulate_tilt_sensor,
    simulate_manual_button_press
)
from verification import verify_threat_with_image
from alerts import send_full_alert, test_connectivity

# ==================== SYSTEM INITIALIZATION ====================

def print_banner():
    """Displays startup banner with system information."""
    print("\n" + "="*80)
    print(" " * 15 + "🛡️  WOMEN'S SAFETY DEVICE - IoT SYSTEM  🛡️")
    print("="*80)
    print(f"  System Mode: {'🖥️  SIMULATION (Laptop)' if config.SIMULATION_MODE else '⚙️  HARDWARE'}")
    print(f"  Debug Mode: {'✓ Enabled' if config.DEBUG_MODE else '✗ Disabled'}")
    print(f"  Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*80 + "\n")


def initialize_system():
    """
    Initializes all system components and performs startup checks.
    
    Returns:
        bool: True if initialization successful
        
    HARDWARE NOTE:
    In production, this would include:
    - GPIO initialization
    - Sensor calibration
    - Camera initialization
    - GSM module initialization
    - GPS warm-up
    
    Example hardware initialization:
    ```python
    import RPi.GPIO as GPIO
    
    # Setup GPIO
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(config.MANUAL_BUTTON_PIN, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.setup(config.LED_STATUS_PIN, GPIO.OUT)
    GPIO.setup(config.LED_ALERT_PIN, GPIO.OUT)
    
    # Initialize I2C for sensors
    from smbus2 import SMBus
    i2c_bus = SMBus(1)
    
    # Initialize pulse sensor
    from max30102 import MAX30102
    pulse_sensor = MAX30102(i2c_bus=i2c_bus)
    pulse_sensor.setup()
    
    # Initialize accelerometer
    from mpu6050 import MPU6050
    accel = MPU6050(0x68)
    
    # Initialize GSM
    import serial
    gsm = serial.Serial('/dev/ttyUSB0', 9600)
    gsm.write(b'AT\\r')  # Test connection
    
    # Initialize GPS
    gps = serial.Serial('/dev/ttyAMA0', 9600)
    ```
    """
    print("🔧 Initializing system components...\n")
    
    # Create necessary directories
    if not os.path.exists(config.IMAGE_SAVE_PATH):
        os.makedirs(config.IMAGE_SAVE_PATH)
        print(f"  ✓ Created image directory: {config.IMAGE_SAVE_PATH}")
    
    # Test connectivity
    print("  🌐 Testing connectivity...")
    connectivity = test_connectivity()
    
    if connectivity['internet']:
        print("    ✓ Internet connection available")
    else:
        print("    ⚠️ No internet connection (some features may not work)")
    
    if connectivity['thingspeak']:
        print("    ✓ ThingSpeak accessible")
    else:
        print("    ⚠️ Cannot reach ThingSpeak")
    
    if connectivity['gps']:
        print("    ✓ GPS/Location service available")
    else:
        print("    ⚠️ GPS service unavailable")
    
    # Verify configuration
    print("\n  📋 Configuration check...")
    if config.THINGSPEAK_API_KEY == "YOUR_THINGSPEAK_API_KEY":
        print("    ⚠️ ThingSpeak API key not configured (using placeholder)")
    else:
        print("    ✓ ThingSpeak API key configured")
    
    print(f"    ✓ Emergency contacts: {len(config.EMERGENCY_CONTACTS)} configured")
    print(f"    ✓ Trigger keywords: {', '.join(config.TRIGGER_KEYWORDS)}")
    
    print("\n✅ System initialization complete!\n")
    return True


def print_instructions():
    """Displays user instructions for simulation mode."""
    print("="*80)
    print("                         📖 SIMULATION MODE INSTRUCTIONS")
    print("="*80)
    print("\nThe system is now in STANDBY mode, monitoring for triggers.\n")
    print("AVAILABLE TRIGGERS:")
    print("  1. 🎤 VOICE: Say one of these keywords near your microphone:")
    print(f"     Keywords: {', '.join(config.TRIGGER_KEYWORDS)}")
    print("     → Will trigger VISUAL VERIFICATION with webcam\n")
    print("  2. ❤️ PULSE: Simulated automatically (random abnormal readings)")
    print("     → Will trigger IMMEDIATE ALERT\n")
    print("  3. 📐 TILT: Simulated automatically (random fall detection)")
    print("     → Will trigger IMMEDIATE ALERT\n")
    print("  4. 🔴 MANUAL: Press 'M' + ENTER in the console")
    print("     → Will trigger IMMEDIATE ALERT\n")
    print("CONTROLS:")
    print("  • Press 'Q' + ENTER to quit the application")
    print("  • Press 'S' + ENTER to view system status")
    print("  • Press 'M' + ENTER to manually trigger emergency alert")
    print("="*80 + "\n")


# ==================== MAIN CONTROL LOOP ====================

def check_manual_input():
    """
    Checks for keyboard input in simulation mode.
    
    Returns:
        str: Command entered by user ('m', 'q', 's', etc.)
    """
    import select
    
    # Non-blocking input check (Unix/Linux/Mac)
    if sys.platform != 'win32':
        if select.select([sys.stdin], [], [], 0)[0]:
            return sys.stdin.readline().strip().lower()
    
    return None


def check_manual_input_blocking():
    """
    Blocking check for manual input (Windows compatible).
    Runs in a separate thread.
    """
    import threading
    
    manual_trigger = {'active': False, 'command': None}
    
    def input_thread():
        while True:
            try:
                cmd = input().strip().lower()
                manual_trigger['command'] = cmd
                if cmd == 'm':
                    manual_trigger['active'] = True
            except:
                break
    
    thread = threading.Thread(target=input_thread, daemon=True)
    thread.start()
    
    return manual_trigger


def main_loop():
    """
    Main application loop - orchestrates the entire safety device workflow.
    
    WORKFLOW:
    1. STANDBY: Monitor all trigger sources
    2. TRIGGER DETECTED: Identify trigger type
    3. DECISION: Voice trigger → Visual verification, Others → Direct alert
    4. VERIFICATION (voice only): Capture image → LLM analysis
    5. ALERT: If confirmed threat, send SMS + GPS + Cloud log
    6. RETURN TO STANDBY
    """
    
    print("🟢 SYSTEM ACTIVE - Monitoring for emergency triggers...\n")
    
    # For manual button simulation
    manual_trigger_state = check_manual_input_blocking()
    
    loop_count = 0
    last_voice_check = time.time()
    last_pulse_check = time.time()
    last_tilt_check = time.time()
    
    try:
        while True:
            loop_count += 1
            current_time = time.time()
            
            # ========== TRIGGER DETECTION ==========
            
            trigger_detected = False
            trigger_type = None
            trigger_data = None
            
            # Check 1: Voice Command (every 2 seconds)
            if current_time - last_voice_check >= 2:
                keyword = listen_for_voice_command_continuous()
                if keyword:
                    trigger_detected = True
                    trigger_type = 'voice'
                    trigger_data = {'keyword': keyword}
                last_voice_check = current_time
            
            # Check 2: Pulse Sensor (every 3 seconds)
            if not trigger_detected and (current_time - last_pulse_check >= config.PULSE_CHECK_INTERVAL):
                pulse_data = simulate_pulse_sensor()
                if pulse_data['status'] == 'abnormal':
                    trigger_detected = True
                    trigger_type = 'pulse'
                    trigger_data = pulse_data
                last_pulse_check = current_time
            
            # Check 3: Tilt Sensor (every 2 seconds)
            if not trigger_detected and (current_time - last_tilt_check >= config.TILT_CHECK_INTERVAL):
                tilt_data = simulate_tilt_sensor()
                if tilt_data['status'] == 'fall_detected':
                    trigger_detected = True
                    trigger_type = 'tilt'
                    trigger_data = tilt_data
                last_tilt_check = current_time
            
            # Check 4: Manual Button
            if not trigger_detected and manual_trigger_state['active']:
                trigger_detected = True
                trigger_type = 'manual'
                trigger_data = {'pressed': True}
                manual_trigger_state['active'] = False  # Reset
                simulate_manual_button_press()
            
            # ========== TRIGGER PROCESSING ==========
            
            if trigger_detected:
                print(f"\n{'='*80}")
                print(f"🚨 TRIGGER DETECTED: {trigger_type.upper()}")
                print(f"{'='*80}\n")
                
                # Decision point: Does this trigger need visual verification?
                if trigger_type == 'voice':
                    print("📋 VOICE TRIGGER → Initiating Visual Verification Protocol\n")
                    
                    # Perform visual verification with LLM
                    verification_result = verify_threat_with_image()
                    
                    if verification_result['threat_detected']:
                        print("✅ Threat confirmed by LLM - Proceeding with alert\n")
                        send_full_alert(trigger_type, verification_result)
                    else:
                        print("❌ No threat detected - False alarm prevented")
                        print("↻ Returning to standby mode\n")
                else:
                    # For pulse, tilt, and manual triggers: immediate alert
                    print(f"📋 {trigger_type.upper()} TRIGGER → Sending immediate alert (no verification needed)\n")
                    send_full_alert(trigger_type)
                
                print(f"\n{'='*80}")
                print("↻ Returning to STANDBY mode...")
                print(f"{'='*80}\n\n")
            
            # Check for manual commands
            if manual_trigger_state['command'] == 'q':
                print("\n🛑 Shutdown command received...")
                break
            elif manual_trigger_state['command'] == 's':
                print_system_status(loop_count)
                manual_trigger_state['command'] = None
            
            # Small delay to prevent CPU overuse
            time.sleep(0.1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Keyboard interrupt detected...")
    
    finally:
        shutdown_system()


def print_system_status(loop_count):
    """Displays current system status."""
    print("\n" + "="*80)
    print("                           📊 SYSTEM STATUS")
    print("="*80)
    print(f"  Uptime: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Loop Count: {loop_count}")
    print(f"  Mode: {'Simulation' if config.SIMULATION_MODE else 'Hardware'}")
    print(f"  Status: 🟢 ACTIVE - Monitoring for triggers")
    print("="*80 + "\n")


def shutdown_system():
    """
    Gracefully shuts down the system.
    
    HARDWARE NOTE:
    In production, this would include:
    - Closing serial connections (GPS, GSM)
    - Releasing GPIO pins
    - Turning off LEDs
    - Closing camera
    - Saving final logs
    
    Example:
    ```python
    import RPi.GPIO as GPIO
    
    # Turn off all LEDs
    GPIO.output(config.LED_STATUS_PIN, GPIO.LOW)
    GPIO.output(config.LED_ALERT_PIN, GPIO.LOW)
    
    # Clean up GPIO
    GPIO.cleanup()
    
    # Close serial connections
    gsm.close()
    gps.close()
    
    # Save final state
    save_system_state()
    ```
    """
    print("\n" + "="*80)
    print("                         🔌 SHUTTING DOWN SYSTEM")
    print("="*80)
    print("  ✓ Closing connections...")
    print("  ✓ Saving logs...")
    print("  ✓ Cleanup complete")
    print("="*80)
    print("\n👋 Thank you for using the Women's Safety Device!")
    print("   Stay safe! 💪\n")


# ==================== MAIN ENTRY POINT ====================

def main():
    """Main entry point of the application."""
    try:
        # Display startup banner
        print_banner()
        
        # Initialize system
        if not initialize_system():
            print("❌ System initialization failed!")
            return
        
        # Display instructions
        print_instructions()
        
        # Start main control loop
        main_loop()
        
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        shutdown_system()


if __name__ == "__main__":
    main()
