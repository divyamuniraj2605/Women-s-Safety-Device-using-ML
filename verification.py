"""
Visual Verification Module
Handles image capture and LLM-based threat analysis
"""

import cv2
import os
from datetime import datetime
from config import CAMERA_INDEX, IMAGE_SAVE_PATH, IMAGE_FORMAT, LLM_PROMPT, DEBUG_MODE

# Create image directory if it doesn't exist
if not os.path.exists(IMAGE_SAVE_PATH):
    os.makedirs(IMAGE_SAVE_PATH)

# ==================== IMAGE CAPTURE ====================

def capture_image():
    """
    Captures an image from the laptop webcam and saves it to disk.
    
    Returns:
        str: Path to the saved image file, or None if capture failed
        
    HARDWARE INTEGRATION NOTE:
    This function works with laptop webcam in simulation mode.
    
    For embedded systems (e.g., Raspberry Pi):
    - Option 1: Use Raspberry Pi Camera Module (CSI interface)
    - Option 2: Use USB webcam (similar to current code)
    - Option 3: Use ESP32-CAM module (for WiFi-enabled capture)
    
    Example with Raspberry Pi Camera Module:
    ```python
    from picamera import PiCamera
    from time import sleep
    
    camera = PiCamera()
    camera.resolution = (1024, 768)
    
    # Warm up camera
    camera.start_preview()
    sleep(2)
    
    # Capture image
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    image_path = f"{IMAGE_SAVE_PATH}/capture_{timestamp}.jpg"
    camera.capture(image_path)
    camera.stop_preview()
    
    return image_path
    ```
    
    Example with ESP32-CAM (via serial communication):
    ```python
    import serial
    
    esp32 = serial.Serial('/dev/ttyUSB0', 115200)
    esp32.write(b'CAPTURE\\n')
    
    # Read image data from serial
    img_data = esp32.read_until(b'\\xFF\\xD9')  # JPEG end marker
    
    with open(image_path, 'wb') as f:
        f.write(img_data)
    ```
    """
    
    try:
        # Initialize camera
        camera = cv2.VideoCapture(CAMERA_INDEX)
        
        if not camera.isOpened():
            print("[CAMERA] Error: Could not open camera")
            return None
        
        # Set camera properties for better image quality
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        # Allow camera to warm up
        for i in range(5):
            camera.read()
        
        # Capture frame
        ret, frame = camera.read()
        
        if not ret:
            print("[CAMERA] Error: Could not capture frame")
            camera.release()
            return None
        
        # Generate unique filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_filename = f"capture_{timestamp}.{IMAGE_FORMAT}"
        image_path = os.path.join(IMAGE_SAVE_PATH, image_filename)
        
        # Save image
        cv2.imwrite(image_path, frame)
        
        # Release camera
        camera.release()
        
        if DEBUG_MODE:
            print(f"[CAMERA] ✓ Image captured: {image_path}")
        
        return image_path
        
    except Exception as e:
        print(f"[CAMERA] Error during capture: {e}")
        return None


def capture_image_enhanced():
    """
    Enhanced image capture with auto-adjustment and multiple frames.
    Captures multiple frames and selects the best one.
    
    Returns:
        str: Path to the best captured image
        
    This is useful in production for better image quality in varying conditions.
    """
    try:
        camera = cv2.VideoCapture(CAMERA_INDEX)
        
        if not camera.isOpened():
            return None
        
        # Auto-adjust camera settings
        camera.set(cv2.CAP_PROP_AUTO_EXPOSURE, 1)  # Enable auto-exposure
        camera.set(cv2.CAP_PROP_AUTOFOCUS, 1)      # Enable auto-focus
        
        # Warm up
        for i in range(10):
            camera.read()
        
        # Capture multiple frames
        frames = []
        for i in range(5):
            ret, frame = camera.read()
            if ret:
                frames.append(frame)
        
        camera.release()
        
        if not frames:
            return None
        
        # Select the middle frame (usually most stable)
        best_frame = frames[len(frames) // 2]
        
        # Save image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        image_filename = f"capture_{timestamp}.{IMAGE_FORMAT}"
        image_path = os.path.join(IMAGE_SAVE_PATH, image_filename)
        cv2.imwrite(image_path, best_frame)
        
        if DEBUG_MODE:
            print(f"[CAMERA] ✓ Enhanced image captured: {image_path}")
        
        return image_path
        
    except Exception as e:
        print(f"[CAMERA] Error during enhanced capture: {e}")
        return None


# ==================== LLM-BASED THREAT ANALYSIS ====================

def analyze_image_with_llm(image_path):
    """
    Analyzes the captured image using a multimodal LLM to detect threats.
    
    In simulation mode, this prompts the user for input.
    In production, this uses a local LLaVA or similar vision-language model.
    
    Args:
        image_path (str): Path to the image to analyze
        
    Returns:
        bool: True if threat detected, False if safe
        
    HARDWARE INTEGRATION NOTE:
    This is a CRITICAL function for the verification step.
    
    Production Implementation Options:
    
    Option 1: Local LLaVA Model (Recommended for privacy)
    ```python
    from llama_cpp import Llama
    from llama_cpp.llama_chat_format import Llava15ChatHandler
    
    # Initialize LLaVA model
    chat_handler = Llava15ChatHandler(clip_model_path="models/mmproj-model-f16.gguf")
    llm = Llama(
        model_path="models/llava-v1.5-7b-q4.gguf",
        chat_handler=chat_handler,
        n_ctx=2048,
        logits_all=True,
        n_gpu_layers=-1  # Use GPU if available
    )
    
    # Prepare image for LLM
    with open(image_path, "rb") as f:
        image_bytes = f.read()
    
    # Create prompt with image
    messages = [
        {
            "role": "user",
            "content": [
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64.b64encode(image_bytes).decode()}"}},
                {"type": "text", "text": LLM_PROMPT}
            ]
        }
    ]
    
    # Get LLM response
    response = llm.create_chat_completion(messages=messages)
    llm_output = response['choices'][0]['message']['content'].strip().upper()
    
    # Check if threat detected
    is_threat = 'THREAT' in llm_output
    
    return is_threat
    ```
    
    Option 2: Cloud-based API (requires internet, less private)
    ```python
    import base64
    import requests
    
    # Encode image
    with open(image_path, "rb") as f:
        image_b64 = base64.b64encode(f.read()).decode()
    
    # Call vision API (e.g., OpenAI GPT-4 Vision)
    response = requests.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model": "gpt-4-vision-preview",
            "messages": [{
                "role": "user",
                "content": [
                    {"type": "text", "text": LLM_PROMPT},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}}
                ]
            }],
            "max_tokens": 10
        }
    )
    
    llm_output = response.json()['choices'][0]['message']['content'].upper()
    is_threat = 'THREAT' in llm_output
    
    return is_threat
    ```
    
    Option 3: Edge TPU / Coral Device (fastest, offline)
    - Use a pre-trained threat detection model
    - Optimized for embedded systems
    
    Option 4: Custom CNN Model
    - Train your own binary classifier (threat/safe)
    - Use TensorFlow Lite for embedded deployment
    ```python
    import tflite_runtime.interpreter as tflite
    import numpy as np
    
    interpreter = tflite.Interpreter(model_path="models/threat_detector.tflite")
    interpreter.allocate_tensors()
    
    # Preprocess image
    img = cv2.imread(image_path)
    img = cv2.resize(img, (224, 224))
    img = img.astype(np.float32) / 255.0
    
    # Run inference
    input_details = interpreter.get_input_details()
    output_details = interpreter.get_output_details()
    interpreter.set_tensor(input_details[0]['index'], [img])
    interpreter.invoke()
    
    # Get prediction
    output = interpreter.get_tensor(output_details[0]['index'])
    is_threat = output[0][0] > 0.5  # Threshold
    
    return is_threat
    ```
    """
    
    print(f"\n[LLM] Analyzing image: {image_path}")
    print("[LLM] " + "="*60)
    print(f"[LLM] PROMPT: {LLM_PROMPT}")
    print("[LLM] " + "="*60)
    
    # SIMULATION MODE: Ask user for input
    # In production, this would be replaced with actual LLM inference
    
    try:
        # Display the image for user reference (simulation only)
        img = cv2.imread(image_path)
        if img is not None:
            # Resize for display
            display_img = cv2.resize(img, (640, 480))
            cv2.imshow("Captured Image - LLM Analysis", display_img)
            cv2.waitKey(2000)  # Show for 2 seconds
            cv2.destroyAllWindows()
        
        # Simulate LLM response via user input
        print("\n[LLM] 🤖 SIMULATION MODE: Manual Threat Assessment")
        print("[LLM] In production, the LLM would automatically analyze this image.")
        
        response = input("[LLM] Is this image showing a THREAT? (yes/no): ").strip().lower()
        
        if response in ['yes', 'y', 'threat']:
            print("[LLM] ⚠️ LLM Response: THREAT DETECTED")
            return True
        else:
            print("[LLM] ✓ LLM Response: SAFE - No threat detected")
            return False
            
    except Exception as e:
        print(f"[LLM] Error during analysis: {e}")
        # In case of error, default to safe (prevent false alarms)
        return False


def analyze_image_with_llm_auto(image_path):
    """
    Automated version for production - no user input required.
    Uses actual LLM inference.
    
    This is a placeholder that would contain the real LLM code.
    """
    # TODO: Implement actual LLM inference here
    # See detailed examples in the main analyze_image_with_llm function
    
    print(f"[LLM] AUTO-ANALYSIS: {image_path}")
    print("[LLM] ⚠️ This would use real LLM inference in production")
    
    # Placeholder: return False to prevent false alarms during development
    return False


# ==================== UTILITY FUNCTIONS ====================

def verify_threat_with_image():
    """
    Complete verification workflow: capture image and analyze with LLM.
    
    Returns:
        dict: {'threat_detected': bool, 'image_path': str}
    """
    print("\n" + "="*70)
    print("🔍 INITIATING VISUAL THREAT VERIFICATION")
    print("="*70)
    
    # Step 1: Capture image
    image_path = capture_image()
    
    if not image_path:
        print("[VERIFY] ❌ Image capture failed - cannot verify threat")
        return {
            'threat_detected': False,
            'image_path': None
        }
    
    # Step 2: Analyze with LLM
    threat_detected = analyze_image_with_llm(image_path)
    
    print("="*70)
    if threat_detected:
        print("🚨 VERIFICATION RESULT: THREAT CONFIRMED")
    else:
        print("✓ VERIFICATION RESULT: NO THREAT - False Alarm Prevented")
    print("="*70 + "\n")
    
    return {
        'threat_detected': threat_detected,
        'image_path': image_path
    }


def cleanup_old_images(days_old=7):
    """
    Utility function to clean up old captured images to save storage.
    
    Args:
        days_old (int): Delete images older than this many days
        
    HARDWARE NOTE:
    Important for embedded systems with limited storage (e.g., SD cards)
    """
    import time
    
    current_time = time.time()
    deleted_count = 0
    
    for filename in os.listdir(IMAGE_SAVE_PATH):
        file_path = os.path.join(IMAGE_SAVE_PATH, filename)
        if os.path.isfile(file_path):
            file_age_days = (current_time - os.path.getmtime(file_path)) / 86400
            if file_age_days > days_old:
                os.remove(file_path)
                deleted_count += 1
    
    if deleted_count > 0 and DEBUG_MODE:
        print(f"[CLEANUP] Deleted {deleted_count} old images")
