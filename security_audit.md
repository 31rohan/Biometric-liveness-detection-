# Security Audit - Biometric Liveness & Anti-Fraud Detection System

This document outlines the security mechanisms implemented in the biometric system and explains how each feature mitigates specific types of presentation attacks (spoofing).

## 1. Ocular Micro-movement & Gaze Tracking
- **What it does:** Uses MediaPipe Face Mesh to precisely track iris centers. It analyzes micro-saccades (1-2 pixel involuntary eye movements).
- **Fraud Mitigated:** **Static Photos and High-Resolution Prints.** Static images lack any true physiological movement. Even if an attacker perfectly crops and angles a photo, the eyes will not exhibit micro-saccades.

## 2. Remote Photoplethysmography (rPPG) Heartbeat Detection
- **What it does:** Analyzes skin color fluctuations, specifically in the Green channel, over a 5-second window to extract a heart rate (pulse) signal.
- **Fraud Mitigated:** **3D Masks, Silicone Replicas, and High-Res Photos.** Masks and photos do not have blood flow. Even highly realistic silicone masks fail this test because they do not exhibit the micro-vascular color changes correlated with a human heartbeat.

## 3. Frequency Domain Anti-Spoofing (FFT Analysis)
- **What it does:** Applies Fast Fourier Transform (FFT) to convert image sections into the frequency domain. It detects periodic structures like Moiré patterns and high-frequency noise.
- **Fraud Mitigated:** **Replay Attacks (Screens) and GAN-Generated Deepfakes.** Filming a digital screen (laptop, iPad, phone) introduces Moiré patterns (interference patterns from screen pixels). Deepfakes and GANs often leave high-frequency "checkerboard" artifacts invisible to the naked eye but obvious in the frequency domain.

## 4. Behavioral "Active" Liveness
- **What it does:** Issues randomized challenge-response tasks (e.g., "Blink 3 times", "Turn head left") and measures expected state changes using Eye Aspect Ratio (EAR) and Head Pose Estimation (Pitch, Yaw, Roll).
- **Fraud Mitigated:** **Static Photos and Pre-recorded Videos.** A printed photo cannot blink or turn its head. A pre-recorded video replay is unlikely to match a randomly generated challenge pattern in real-time. Head pose tracking also verifies the subject is a 3D volume, as panning a 2D photo creates unnatural geometric distortions.

## 5. Texture & Sharpness Analysis
- **What it does:** Calculates the Laplacian variance of the image to measure focus and texture details.
- **Fraud Mitigated:** **Printed Photos and Low-Quality Replays.** Paper prints or screen replays are often slightly out-of-focus or possess an unnatural sharpness (due to printing artifacts or screen glare) compared to a live human face captured directly by a webcam.

## 6. Zero-Trust Logic & Weighted Trust Score
- **What it does:** No single check grants access. A weighted trust score must exceed a strict threshold (e.g., 95%). The system also supports a placeholder for camera metadata attestation.
- **Fraud Mitigated:** **Sophisticated/Hybrid Attacks and Virtual Cameras (OBS).** An attacker might bypass one layer (e.g., a deepfake might pass the blink test and rPPG), but it will fail the FFT check for GAN artifacts. The camera attestation placeholder signifies intent to block virtual camera software (like OBS Studio) that injects pre-rendered videos into the application stream.
