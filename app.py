import tkinter as tk
from tkinter import ttk
import cv2
import numpy as np
import time
from PIL import Image, ImageTk
try:
    import mediapipe.python.solutions as mp_solutions
    HAS_MP = True
except ImportError:
    HAS_MP = False
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from core.gaze_tracking import GazeTracker
from core.rppg import RPPGTracker
from core.fft_analysis import FFTAnalyzer
from core.texture_analysis import TextureAnalyzer
from core.active_liveness import ActiveLivenessChecker
from core.zero_trust import ZeroTrustDecider

class BiometricApp:
    def __init__(self, window, window_title):
        self.window = window
        self.window.title(window_title)
        self.window.geometry("1000x800")
        
        # Core modules
        self.gaze_tracker = GazeTracker()
        self.rppg_tracker = RPPGTracker()
        self.fft_analyzer = FFTAnalyzer()
        self.texture_analyzer = TextureAnalyzer()
        self.active_liveness = ActiveLivenessChecker()
        self.zero_trust = ZeroTrustDecider()
        
        self.has_mp = HAS_MP
        if self.has_mp:
            self.mp_face_detection = mp_solutions.face_detection
            self.face_detection = self.mp_face_detection.FaceDetection(min_detection_confidence=0.5)
        else:
            self.face_detection = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

        self.cap = cv2.VideoCapture(0)
        self.is_running = False

        self._setup_ui()
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

    def _setup_ui(self):
        # Left Frame (Video)
        self.left_frame = ttk.Frame(self.window)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.video_label = tk.Label(self.left_frame)
        self.video_label.pack()
        
        # Right Frame (Metrics & Controls)
        self.right_frame = ttk.Frame(self.window, width=400)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)
        self.right_frame.pack_propagate(False) # Prevent frame from shrinking
        
        # Global Trust Score
        self.score_label = tk.Label(self.right_frame, text="Trust Score: 0.0%", font=("Helvetica", 20, "bold"))
        self.score_label.pack(pady=10)
        
        self.threat_label = tk.Label(self.right_frame, text="Status: Waiting to start...", font=("Helvetica", 14), fg="gray")
        self.threat_label.pack(pady=5)
        
        # Challenge Info
        self.challenge_label = tk.Label(self.right_frame, text="Challenge: None", font=("Helvetica", 12))
        self.challenge_label.pack(pady=10)
        
        # Heartbeat Plot
        self.fig, self.ax = plt.subplots(figsize=(4, 2))
        self.ax.set_axis_off()
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.right_frame)
        self.canvas.get_tk_widget().pack(pady=10)
        
        # Module text statuses
        self.status_frame = ttk.LabelFrame(self.right_frame, text="Module Status")
        self.status_frame.pack(fill=tk.X, pady=10)
        
        self.gaze_lbl = tk.Label(self.status_frame, text="Gaze/Micro-saccades: Waiting")
        self.gaze_lbl.pack(anchor="w", padx=5, pady=2)
        
        self.rppg_lbl = tk.Label(self.status_frame, text="rPPG (Pulse): Waiting")
        self.rppg_lbl.pack(anchor="w", padx=5, pady=2)
        
        self.fft_lbl = tk.Label(self.status_frame, text="FFT Artifacts: Waiting")
        self.fft_lbl.pack(anchor="w", padx=5, pady=2)
        
        self.texture_lbl = tk.Label(self.status_frame, text="Texture/Blur: Waiting")
        self.texture_lbl.pack(anchor="w", padx=5, pady=2)
        
        self.active_lbl = tk.Label(self.status_frame, text="Active Challenge: Waiting")
        self.active_lbl.pack(anchor="w", padx=5, pady=2)
        
        # Controls
        self.btn_frame = ttk.Frame(self.right_frame)
        self.btn_frame.pack(side=tk.BOTTOM, pady=20)
        
        self.btn_start = ttk.Button(self.btn_frame, text="Start Verification", command=self.start_verification)
        self.btn_start.pack(side=tk.LEFT, padx=5)
        
        self.btn_stop = ttk.Button(self.btn_frame, text="Stop Verification", command=self.stop_verification)
        self.btn_stop.pack(side=tk.LEFT, padx=5)

    def start_verification(self):
        if not self.is_running:
            self.is_running = True
            self.active_liveness.start_new_challenge()
            self.update_frame()

    def stop_verification(self):
        self.is_running = False
        self.threat_label.config(text="Status: Stopped", fg="gray")

    def update_frame(self):
        if not self.is_running:
            return
            
        ret, frame = self.cap.read()
        if ret:
            frame = cv2.flip(frame, 1)
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 1. Face Detection
            face_bbox = None
            if self.has_mp:
                results = self.face_detection.process(rgb_frame)
                if results.detections:
                    detection = results.detections[0]
                    bboxC = detection.location_data.relative_bounding_box
                    ih, iw, _ = frame.shape
                    x, y, w, h = int(bboxC.xmin * iw), int(bboxC.ymin * ih), int(bboxC.width * iw), int(bboxC.height * ih)
                    face_bbox = (x, y, w, h)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            else:
                gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = self.face_detection.detectMultiScale(gray_frame, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100))
                if len(faces) > 0:
                    x, y, w, h = faces[0]
                    face_bbox = (x, y, w, h)
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (255, 0, 0), 2)
            
            # Call Modules
            gaze_metrics = self.gaze_tracker.process_frame(frame)
            landmarks = gaze_metrics.get("landmarks", None)
            rppg_metrics = self.rppg_tracker.process_frame(frame, face_bbox)
            fft_metrics = self.fft_analyzer.analyze_frame(frame, face_bbox)
            texture_metrics = self.texture_analyzer.analyze_frame(frame, face_bbox)
            active_metrics = self.active_liveness.process_frame(frame, landmarks)
            
            if active_metrics["current_challenge"] == "TIMEOUT":
                 self.active_liveness.start_new_challenge()

            current_metrics = {
                "gaze_is_live": gaze_metrics["is_live"],
                "rppg_is_live": rppg_metrics["is_live"],
                "fft_is_live": fft_metrics["is_live"],
                "texture_is_live": texture_metrics["is_live"],
                "challenge_completed": active_metrics["challenge_completed"]
            }
            
            score, threat, is_verified = self.zero_trust.calculate_trust_score(current_metrics)
            
            # Update Video Frame
            cv2.putText(frame, f"Trust Score: {score:.1f}%", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0) if is_verified else (0, 0, 255), 2)
            
            # Convert frame to PhotoImage
            cv_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv_image)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
            
            # Update UI Labels
            self.score_label.config(text=f"Trust Score: {score:.1f}%", fg="green" if is_verified else "red")
            
            if is_verified:
                self.threat_label.config(text="Identity Verified", fg="green")
            else:
                self.threat_label.config(text=f"Threat: {threat}", fg="red")
                
            ch_text = f"Challenge: {active_metrics['current_challenge']}"
            if active_metrics["challenge_completed"]:
                ch_text += " (Done)"
            else:
                ch_text += f" ({active_metrics['time_remaining']:.1f}s)"
            self.challenge_label.config(text=ch_text)
            
            # Update Module Tags
            self.gaze_lbl.config(text=f"Gaze/Saccade: {'Pass' if current_metrics['gaze_is_live'] else 'Fail'} ({gaze_metrics.get('micro_saccade_score',0):.6f})")
            self.rppg_lbl.config(text=f"rPPG Pulse: {'Pass' if current_metrics['rppg_is_live'] else 'Fail'} ({rppg_metrics.get('hr_bpm',0):.1f} BPM)")
            self.fft_lbl.config(text=f"FFT Artifacts: {'Pass' if current_metrics['fft_is_live'] else 'Fail'} ({fft_metrics.get('fft_score',0):.1f})")
            self.texture_lbl.config(text=f"Texture/Blur: {'Pass' if current_metrics['texture_is_live'] else 'Fail'} ({texture_metrics.get('laplacian_variance',0):.1f})")
            self.active_lbl.config(text=f"Active Challenge: {'Pass' if current_metrics['challenge_completed'] else 'Fail'}")
            
            # Update Cardiac Graph
            if len(rppg_metrics["filtered_signal"]) > 0:
                self.ax.clear()
                self.ax.plot(rppg_metrics["filtered_signal"], color='red')
                self.ax.set_axis_off()
                self.canvas.draw()
                
        # Schedule next frame
        if self.is_running:
            self.window.after(30, self.update_frame)

    def on_closing(self):
        self.is_running = False
        if self.cap.isOpened():
            self.cap.release()
        self.window.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = BiometricApp(root, "Enterprise Biometric Liveness System")
    root.mainloop()
