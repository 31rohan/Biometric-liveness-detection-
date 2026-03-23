import streamlit as st
import cv2
import time
import datetime
from PIL import Image

import sys
try:
    import mediapipe.python.solutions as mp_solutions
    HAS_MP = True
except ImportError:
    HAS_MP = False

from core.gaze_tracking import GazeTracker
from core.rppg import RPPGTracker
from core.fft_analysis import FFTAnalyzer
from core.texture_analysis import TextureAnalyzer
from core.active_liveness import ActiveLivenessChecker
from core.zero_trust import ZeroTrustDecider

st.set_page_config(page_title="Identity Sentinel 2026", layout="wide", initial_sidebar_state="expanded")

# --- Custom CSS for Cyber-Security Theme (Dark & Cyan) ---
st.markdown("""
    <style>
    .reportview-container {
        background: #0D1117;
    }
    .main {
        background-color: #0D1117;
    }
    h1, h2, h3, h4, h5, h6, p, div, span {
        color: #E6EDF3;
        font-family: 'Courier New', Courier, monospace;
    }
    .verified-human {
        color: #39D353 !important;
        font-size: 28px;
        font-weight: 900;
        text-shadow: 0 0 10px #39D353;
        text-align: center;
        padding: 20px;
        border: 2px solid #39D353;
        border-radius: 10px;
        background-color: rgba(57, 211, 83, 0.1);
    }
    .spoof-attempt {
        color: #FFA500 !important;
        font-size: 28px;
        font-weight: 900;
        text-shadow: 0 0 10px #FFA500;
        text-align: center;
        padding: 20px;
        border: 2px solid #FFA500;
        border-radius: 10px;
        background-color: rgba(255, 165, 0, 0.1);
    }
    .ai-deepfake {
        color: #FF0000 !important;
        font-size: 28px;
        font-weight: 900;
        text-shadow: 0 0 10px #FF0000;
        text-align: center;
        padding: 20px;
        border: 2px solid #FF0000;
        border-radius: 10px;
        background-color: rgba(255, 0, 0, 0.1);
    }
    .trust-score-label {
        font-size: 20px;
        color: #58A6FF;
    }
    .highlight {
        color: #00FFFF;
    }
    .stProgress > div > div > div > div {
        background-color: #00FFFF;
    }
    </style>
""", unsafe_allow_html=True)


st.title("🛡️ Identity Sentinel 2026")
st.markdown("### Advanced Multi-Modal Biometric Liveness & Deepfake Forensic Engine")

# --- Initialize Modules ---
@st.cache_resource
def load_modules():
    return {
        "gaze": GazeTracker(),
        "rppg": RPPGTracker(),
        "fft": FFTAnalyzer(),
        "texture": TextureAnalyzer(),
        "active": ActiveLivenessChecker(),
        "zero_trust": ZeroTrustDecider()
    }

modules = load_modules()

if "face_detection" not in st.session_state:
    if HAS_MP:
        st.session_state.face_detection = mp_solutions.face_detection.FaceDetection(min_detection_confidence=0.5)
    else:
        st.session_state.face_detection = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# --- Security Logging ---
def log_attempt(score, is_verified, threat_type, details):
    with open("audit_log.txt", "a") as f:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = "PASSED" if is_verified else "FAILED"
        log_line = f"[{timestamp}] STATUS:{status} | SCORE:{score:.1f}% | THREAT:{threat_type} | DETAILS:{details}\n"
        f.write(log_line)

st.sidebar.header("Control Panel")
st.sidebar.markdown("Use the controls below to start the webcam scanner.")
run_scanner = st.sidebar.checkbox("🚀 Start Scanner Overlay")

col_vid, col_sys = st.columns([1.5, 1])

with col_vid:
    st.markdown("<h4 class='highlight'>Live Telemetry Feed</h4>", unsafe_allow_html=True)
    video_placeholder = st.empty()
    challenge_placeholder = st.empty()
    
with col_sys:
    st.markdown("<h4 class='highlight'>System Analysis Panel</h4>", unsafe_allow_html=True)
    status_placeholder = st.empty()
    score_placeholder = st.empty()
    st.markdown("---")
    st.markdown("#### Logic Telemetry")
    gaze_ph = st.empty()
    rppg_ph = st.empty()
    fft_ph = st.empty()
    text_ph = st.empty()
    act_ph = st.empty()

if run_scanner:
    cap = cv2.VideoCapture(0)
    modules["active"].start_new_challenge()
    last_log_time = time.time()
    
    while run_scanner:
        ret, frame = cap.read()
        if not ret:
            st.error("Failed to read from webcam.")
            break
            
        frame = cv2.flip(frame, 1)
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 1. Face Detection
        face_bbox = None
        if HAS_MP:
            results = st.session_state.face_detection.process(rgb_frame)
            if results.detections:
                detection = results.detections[0]
                bboxC = detection.location_data.relative_bounding_box
                ih, iw, _ = frame.shape
                x, y, w, h = int(bboxC.xmin * iw), int(bboxC.ymin * ih), int(bboxC.width * iw), int(bboxC.height * ih)
                face_bbox = (x, y, w, h)
        else:
            gray_frame = cv2.cvtColor(rgb_frame, cv2.COLOR_RGB2GRAY)
            faces = st.session_state.face_detection.detectMultiScale(gray_frame, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100))
            if len(faces) > 0:
                x, y, w, h = faces[0]
                face_bbox = (x, y, w, h)
                
        # Pulsing Bracket Overlay
        overlay = frame.copy()
        if face_bbox is not None:
            x, y, w, h = face_bbox
            # Draw corner brackets instead of standard rectangle for "Cyber" look
            thickness = 2
            length = 20
            color = (0, 255, 255) # Cyan in BGR
            # Top-left
            cv2.line(overlay, (x, y), (x+length, y), color, thickness)
            cv2.line(overlay, (x, y), (x, y+length), color, thickness)
            # Top-right
            cv2.line(overlay, (x+w, y), (x+w-length, y), color, thickness)
            cv2.line(overlay, (x+w, y), (x+w, y+length), color, thickness)
            # Bottom-left
            cv2.line(overlay, (x, y+h), (x+length, y+h), color, thickness)
            cv2.line(overlay, (x, y+h), (x, y+h-length), color, thickness)
            # Bottom-right
            cv2.line(overlay, (x+w, y+h), (x+w-length, y+h), color, thickness)
            cv2.line(overlay, (x+w, y+h), (x+w, y+h-length), color, thickness)
        
        # Calculate Metrics
        gaze_metrics = modules["gaze"].process_frame(frame)
        landmarks = gaze_metrics.get("landmarks", None)
        rppg_metrics = modules["rppg"].process_frame(frame, face_bbox)
        fft_metrics = modules["fft"].process_frame(frame, face_bbox) if hasattr(modules["fft"],"process_frame") else modules["fft"].analyze_frame(frame, face_bbox)
        texture_metrics = modules["texture"].analyze_frame(frame, face_bbox)
        active_metrics = modules["active"].process_frame(frame, landmarks)
        
        if active_metrics["current_challenge"] == "TIMEOUT":
             modules["active"].start_new_challenge()

        current_metrics = {
            "gaze_is_live": gaze_metrics["is_live"],
            "rppg_is_live": rppg_metrics["is_live"],
            "fft_is_live": fft_metrics.get("is_live", False),
            "texture_is_live": texture_metrics["is_live"],
            "challenge_completed": active_metrics["challenge_completed"]
        }
        
        score, threat, is_verified = modules["zero_trust"].calculate_trust_score(current_metrics)
        
        # Periodically log (every 5 seconds) to avoid spamming
        if time.time() - last_log_time > 5.0 and face_bbox is not None:
             log_attempt(score, is_verified, threat, f"Challenge: {active_metrics['current_challenge']}, BPM: {rppg_metrics.get('hr_bpm', 0.0):.1f}")
             last_log_time = time.time()

        # Render Video
        rgb_overlay = cv2.cvtColor(overlay, cv2.COLOR_BGR2RGB)
        video_placeholder.image(rgb_overlay, channels="RGB", use_container_width=True)
        
        # Render Challenge
        ch_text = f"**ACTIVE CHALLENGE:** {active_metrics['current_challenge']} "
        if active_metrics["challenge_completed"]:
            ch_text += "✅ (VERIFIED)"
        else:
            ch_text += f"(Time: {active_metrics['time_remaining']:.1f}s)"
        challenge_placeholder.info(ch_text)
        
        # Render Final Status
        if is_verified:
            status_html = "<div class='verified-human'>[ VERIFIED HUMAN ]</div>"
        elif "Deepfake" in threat or "AI" in threat:
            status_html = "<div class='ai-deepfake'>[ AI / DEEPFAKE DETECTED ]<br><span style='font-size:16px'>Reason: Frequency Checkerboarding Found</span></div>"
        elif "Pulse" in threat or "Replay" in threat or "Mask" in threat:
            status_html = f"<div class='spoof-attempt'>[ SPOOF ATTEMPT ]<br><span style='font-size:16px'>Reason: {threat}</span></div>"
        else:
            status_html = "<div class='spoof-attempt'>[ SCANNING OR UNVERIFIED ]</div>"
            
        status_placeholder.markdown(status_html, unsafe_allow_html=True)
        
        # Render Trust Score Gauge (Simulated with progress bar)
        score_placeholder.markdown(f"<p class='trust-score-label'>Zero-Trust Confidence: {score:.1f}%</p>", unsafe_allow_html=True)
        score_placeholder.progress(int(score))
        
        # Render Logic Telemetry
        gaze_ph.markdown(f"- Ocular Jitter (Micro-saccades): **{'PASS' if current_metrics['gaze_is_live'] else 'FAIL'}**")
        rppg_ph.markdown(f"- Hemoglobin Pulse (rPPG): **{'PASS' if current_metrics['rppg_is_live'] else 'FAIL'}**")
        fft_ph.markdown(f"- Digital/GAN Artifacts (FFT): **{'PASS' if current_metrics['fft_is_live'] else 'FAIL'}**")
        text_ph.markdown(f"- Blur/3D Variance (Laplacian): **{'PASS' if current_metrics['texture_is_live'] else 'FAIL'}**")
        act_ph.markdown(f"- Volumetric 3D Interactive: **{'PASS' if current_metrics['challenge_completed'] else 'FAIL'}**")
        
        # Don't hog CPU massively
        time.sleep(0.05)
        
    cap.release()
    video_placeholder.empty()
    status_placeholder.empty()
    challenge_placeholder.empty()
