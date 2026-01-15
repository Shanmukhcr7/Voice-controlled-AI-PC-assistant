import whisper
import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import keyboard
import time

# 🔴 CHANGE THIS TO YOUR REAL MIC INDEX
MIC_INDEX = 2   # ← change if needed

SAMPLE_RATE = 16000
model = whisper.load_model("base")

def listen():
    print("🎤 Hold SPACE and speak. Release when done.")

    keyboard.wait("space")
    print("🟢 Recording...")

    frames = []

    def callback(indata, frames_count, time_info, status):
        frames.append(indata[:, 0].copy())

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        device=MIC_INDEX,
        dtype="float32",
        callback=callback,
    ):
        while keyboard.is_pressed("space"):
            time.sleep(0.05)

    print("🔴 Recording stopped")

    if not frames:
        return ""

    audio = np.concatenate(frames)
    print(f"🔊 Max volume: {np.max(np.abs(audio)):.6f}")

    wav.write("input.wav", SAMPLE_RATE, audio)

    print("🧠 Transcribing...")
    result = model.transcribe("input.wav", fp16=False)

    return result["text"].strip()
