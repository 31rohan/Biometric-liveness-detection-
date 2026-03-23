# 🛡️ Identity Sentinel 2026: User Manual

Welcome to the **Identity Sentinel** Biometric Liveness System! This anti-fraud engine helps ensure that the person sitting in front of the camera is a **Real Human** and not a photo, 3D mask, or AI-generated Deepfake.

This guide will explain how to launch the application and how to use it effectively.

---

## 1. Prerequisites ⚙️
Before using the app, ensure you have:
1. Python installed on your computer. *(Note: Python 3.12 or lower is heavily recommended to support advanced 3D face tracking models. On Python 3.14, the app will safely fall back to basic 2D detection).*
2. A working webcam.
3. Installed all dependencies via the command line:
   ```bash
   pip install -r requirements.txt
   ```

## 2. Launching the Identity Sentinel 🚀
To launch the modern dashboard, open your terminal (Command Prompt/PowerShell) in the project folder and type:

```bash
streamlit run streamlit_app.py
```
This will automatically open the Cyber-Security Web Dashboard in your default web browser!

---

## 3. How to Use the Verification Scanner 👁️

**Step 1: Start the Scanner**
On the left side of the screen, you will see a **Control Panel** sidebar. Click the checkbox labeled **"🚀 Start Scanner Overlay"**. Your webcam light will turn on, and the telemetry feed will appear.

**Step 2: Position Your Face**
Look straight into the camera. You will see a glowing cyan "Bracket Overlay" targeting your face. Ensure you are in a decently lit room.

**Step 3: Follow the Active Challenges**
Beneath the video feed, you will see a blue info-box labeled **ACTIVE CHALLENGE**. To prove you are not a recorded video, the system will randomly ask you to perform simple actions before the timer runs out:
- **BLINK:** Close your eyes fully for a brief second.
- **SMILE:** Show a wide smile.
- **TURN LEFT / RIGHT:** Slowly turn your head in the requested direction.
- **TILT UP:** Look slightly upwards.

If you don't complete the challenge in time or fail, the system drops your Trust Score. 

---

## 4. Understanding the Results Panel 📊

On the right side of your screen is the **System Analysis Panel**, which grades you in real-time based on five separate AI modules:

1. **[ VERIFIED HUMAN ]**: (Green) The system detects a live pulse, micro-eye jitters, natural skin texture, and you successfully completed the behavioral challenges.
2. **[ AI / DEEPFAKE DETECTED ]**: (Red) The Frequency/FFT Analyzer spotted invisible "Checkerboard" digital artifacts hidden within the camera feed. This is a tell-tale signature of an AI-generated face.
3. **[ SPOOF ATTEMPT ]**: (Orange) You failed one of the physical tests. Common reasons include: 
   - *No Pulse Detected* (You are holding up a 3D mask or printed photo).
   - *Active Challenge Failed* (You held up a static photo or playback video that couldn't follow instructions).

---

## 5. Security Audit Logging 📁
For every session, the system silently records the verification attempts into a text file named `audit_log.txt` located in your project folder. 

If you are an administrator and need to review an incident, simply open `audit_log.txt` in Notepad. It acts as a black box flight recorder, logging exact timestamps, Final Confidence Scores, and Threat Profiling data.
