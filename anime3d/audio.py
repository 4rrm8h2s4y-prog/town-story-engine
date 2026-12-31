"""Voice + music + self-made fight sounds under a silent 3D piece.
    python anime3d/audio.py <piece> silent.mp4 out.mp4 impact@0.0 whoosh@3.9 ...
sounds: impact boom whoosh zap charge down ping land step"""
import os, subprocess, sys
import numpy as np, soundfile as sf
SR = 48000
piece, src, dst, marks = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
T = lambda d: np.arange(int(d * SR)) / SR
rng = np.random.default_rng(3)
def nz(n): return rng.standard_normal(n)
def lp(x, f):  # simple one-pole low-pass, f may move over time
    a = 1 - np.exp(-2 * np.pi * np.broadcast_to(f, x.shape) / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a[i] * (x[i] - s); y[i] = s
    return y
def sweep(f): return np.sin(2 * np.pi * np.cumsum(f) / SR)
def impact():
    t = T(0.7); return 0.75 * sweep(48 + 120 * np.exp(-t * 26)) * np.exp(-t * 6.5) + 0.55 * lp(nz(len(t)), 2600 * np.exp(-t * 9) + 150) * np.exp(-t * 11) * 1.6 + 0.2 * nz(len(t)) * np.exp(-t * 60)
def boom():
    t = T(2.0); return 0.95 * sweep(34 + 130 * np.exp(-t * 14)) * np.exp(-t * 2.3) + 1.1 * lp(nz(len(t)), 1900 * np.exp(-t * 3) + 90) * np.exp(-t * 2.6) + 0.35 * nz(len(t)) * np.exp(-t * 45)
def whoosh():
    t = T(0.45); e = np.sin(np.pi * np.clip(t / 0.45, 0, 1)) ** 2; x = nz(len(t)); return 0.75 * (lp(x, 500 + 3800 * e) - lp(x, 250 + 500 * e)) * e
def zap():
    t = T(0.4); g = (rng.random(len(t) // 240 + 1) > 0.45).repeat(240)[: len(t)]; return 0.2 * np.sign(sweep(90 + 60 * g)) * g * np.exp(-t * 7) + 0.25 * nz(len(t)) * g * np.exp(-t * 9)
def charge():
    t = T(1.0); k = t; return 0.13 * (sweep(110 + 420 * k ** 2) + 0.6 * sweep(166 + 620 * k ** 2) + 0.5 * np.sign(sweep(55 + 60 * k))) * np.clip(t / 0.08, 0, 1) * np.clip((1 - t) / 0.2, 0, 1) + 0.35 * lp(nz(len(t)), 300 + 2500 * k) * np.clip((1 - t) / 0.2, 0, 1)
def down():
    t = T(0.9); return 0.26 * (sweep(620 * np.exp(-t * 3.2) + 40) + 0.5 * sweep(930 * np.exp(-t * 3.2) + 40)) * np.clip((0.9 - t) / 0.5, 0, 1) * np.clip(t / 0.01, 0, 1)
def ping():
    t = T(1.2); return 0.2 * (np.sin(2 * np.pi * 2093 * t) + 0.5 * np.sin(2 * np.pi * 3136 * t)) * np.exp(-t * 4) * np.clip(t / 0.003, 0, 1)
def land():
    t = T(0.4); return 0.5 * lp(nz(len(t)), 700) * np.exp(-t * 10) * 1.6
def step():
    t = T(0.12); return 0.35 * lp(nz(len(t)), 900) * np.exp(-t * 34) * 1.6
S = dict(impact=impact, boom=boom, whoosh=whoosh, zap=zap, charge=charge, down=down, ping=ping, land=land, step=step)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src], capture_output=True, text=True).stdout)
fx = np.zeros(int((dur + 0.1) * SR)); quiet = np.ones_like(fx)
for m in marks:
    n, at = m.split("@")
    if n == "hush":  # hush@a-b: the music goes away for a moment
        a, b = [int(float(v) * SR) for v in at.split("-")]; quiet[a:b] = 0.06; continue
    x, i = S[n](), int(float(at) * SR); x = x[: len(fx) - i]; fx[i:i + len(x)] += x
quiet = np.convolve(np.pad(quiet, 2400, "edge"), np.ones(4801) / 4801, "valid")[: len(fx)]
mu, sr = sf.read("/tmp/a3d-music.wav"); mu = mu[: len(fx)]; mu = np.pad(mu, ((0, len(fx) - len(mu)), (0, 0))) * quiet[:, None]
sf.write("/tmp/a3d-m.wav", mu, SR); sf.write("/tmp/a3d-f.wav", np.clip(fx * 0.8, -1, 1), SR)
v = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pieces", piece, "voice", "voice.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-i", v, "-i", "/tmp/a3d-m.wav", "-i", "/tmp/a3d-f.wav", "-filter_complex",
  "[1:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15:TP=-2,aresample=48000,apad,asplit=2[v][k];[2:a]volume=-7dB[m];[m][k]sidechaincompress=threshold=0.03:ratio=5:attack=20:release=220[md];[3:a]aformat=channel_layouts=stereo,volume=-3dB[f];[v][md][f]amix=inputs=3:duration=longest:normalize=0,alimiter=limit=0.9[a]",
  "-map", "0:v", "-map", "[a]", "-t", str(dur), "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", dst], check=True)
