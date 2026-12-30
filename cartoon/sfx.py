"""Mix small self-made sounds into a finished cartoon video.
    python cartoon/sfx.py in.mp4 out.mp4 drip@0.42 horn@28.9 ...      (sound@seconds; sounds: drip, horn)
"""
import subprocess
import sys
import numpy as np
import soundfile as sf

SR = 48000


def drip():
    t = np.arange(int(0.28 * SR)) / SR
    f = 620 + 900 * np.clip(t / 0.07, 0, 1)
    return 0.55 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 20) * np.clip(t / 0.003, 0, 1)


def horn():
    t = np.arange(int(0.95 * SR)) / SR
    x = sum(np.sin(2 * np.pi * f * t) / (i + 1) for i, f in enumerate([139, 185, 278, 417]))
    return 0.16 * x * np.clip(t / 0.06, 0, 1) * np.clip((t[-1] - t) / 0.25, 0, 1)


src, dst, marks = sys.argv[1], sys.argv[2], sys.argv[3:]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                           capture_output=True, text=True, check=True).stdout)
track = np.zeros(int((dur + 0.1) * SR))
for m in marks:
    name, at = m.split("@")
    x, i = {"drip": drip, "horn": horn}[name](), int(float(at) * SR)
    x = x[: len(track) - i]
    track[i:i + len(x)] += x
sf.write("/tmp/sfx.wav", track.astype(np.float32), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", "/tmp/sfx.wav", "-filter_complex",
                "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]", "-map", "0:v", "-map", "[a]",
                "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", dst], check=True)
