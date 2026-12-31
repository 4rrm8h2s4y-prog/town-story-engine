"""Mix small self-made sounds into a finished cartoon video.
    python cartoon/sfx.py in.mp4 out.mp4 drip@0.42 horn@28.9 ...      (sound@seconds; sounds: drip, horn, bang, click, crash, ding, pop, power)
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



def noise(n, smooth):
    x = np.random.default_rng(7).standard_normal(n)
    return np.convolve(x, np.ones(smooth) / smooth, "same") * smooth ** 0.5


def bang():
    t = np.arange(int(0.6 * SR)) / SR
    return 0.3 * noise(len(t), 14) * np.exp(-t * 11) + 0.4 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14)


def click():
    t = np.arange(int(0.16 * SR)) / SR
    return 0.4 * noise(len(t), 2) * (np.exp(-t * 180) + 0.7 * np.exp(-np.abs(t - 0.08) * 220))


def crash():
    t = np.arange(int(0.7 * SR)) / SR
    return sum(0.16 * noise(len(t), 5 + 3 * k) * np.exp(-np.clip(t - d, 0, 9) * 26) * (t > d) for k, d in enumerate([0, 0.07, 0.16, 0.3]))



def ding():
    t = np.arange(int(1.1 * SR)) / SR
    a = np.sin(2 * np.pi * 988 * t) * np.exp(-t * 5)
    b = np.where(t > 0.28, np.sin(2 * np.pi * 784 * (t - 0.28)) * np.exp(-(t - 0.28) * 5), 0)
    return 0.22 * (a + b) * np.clip(t / 0.003, 0, 1)


def pop():
    t = np.arange(int(0.14 * SR)) / SR
    return 0.5 * np.sin(2 * np.pi * np.cumsum(300 + 900 * t / 0.14) / SR) * np.exp(-t * 28) * np.clip(t / 0.002, 0, 1)


def power():
    t = np.arange(int(0.9 * SR)) / SR
    x = sum(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.9 * np.clip(t / 0.5, 0, 1))) / SR) for f in (220, 277, 330))
    return 0.09 * x * np.clip(t / 0.35, 0, 1) * np.clip((0.9 - t) / 0.4, 0, 1)


src, dst, marks = sys.argv[1], sys.argv[2], sys.argv[3:]
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                           capture_output=True, text=True, check=True).stdout)
track = np.zeros(int((dur + 0.1) * SR))
for m in marks:
    name, at = m.split("@")
    x, i = {"drip": drip, "horn": horn, "bang": bang, "click": click, "crash": crash, "ding": ding, "pop": pop, "power": power}[name](), int(float(at) * SR)
    x = x[: len(track) - i]
    track[i:i + len(x)] += x
sf.write("/tmp/sfx.wav", track.astype(np.float32), SR)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", "/tmp/sfx.wav", "-filter_complex",
                "[0:a][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.9[a]", "-map", "0:v", "-map", "[a]",
                "-c:v", "libx264", "-preset", "fast", "-crf", "23", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", dst], check=True)
