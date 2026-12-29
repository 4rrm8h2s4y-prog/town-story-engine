"""Makes the channel's own background track: "Sneaky Town" (an original tune, written here note by note; no samples,
no real song). Plucked strings tiptoe, a tuba bass sneaks chromatically, a clarinet-like voice answers, finger snaps.

    python audio_tools/make_music.py            -> assets/music/sneaky_town.flac (about 69 s, loops without a gap)

Every video uses it through settings.json -> "music".
"""
import os
import subprocess

import numpy as np

SR = 48000
BPM = 112.0
BEAT = 60.0 / BPM
SWING = 0.62                                   # the off-beat comes late: that is the sneaky walk
BARS = 32
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "music", "sneaky_town.flac")
N = int(BARS * 4 * BEAT * SR)
rng = np.random.RandomState(11)
mix = np.zeros(N)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12.0)


def put(x, bar, pos, g):
    """pos in eighth notes (0-7), odd ones swung; the tail wraps round to the start so the loop has no seam."""
    b = int(pos // 2) + ((pos % 2) * SWING if pos % 2 == 1 else (pos % 2) / 2)
    i = int((bar * 4 + b) * BEAT * SR)
    np.add.at(mix, (i + np.arange(len(x))) % N, x * g)


def pluck(m, d=0.55, bright=0.5):              # plucked string (a short noise burst going round a delay line)
    f = hz(m)
    n = int(SR / f)
    L = int(d * SR)
    buf = rng.uniform(-1, 1, n)
    for _ in range(int(3 - 2 * bright)):
        buf = 0.5 * (buf + np.roll(buf, 1))
    buf -= buf.mean()
    out = np.empty(L)
    for i in range(0, L, n):
        k = min(n, L - i)
        out[i:i + k] = buf[:k]
        buf = 0.985 * (0.5 * buf + 0.5 * np.roll(buf, 1))
    t = np.arange(L) / SR
    out *= np.exp(-t * 5.0) * np.minimum(1, (d - t) / 0.03)
    return out / (np.abs(out).max() + 1e-9)


def tuba(m, d=0.34):
    t = np.arange(int(d * SR)) / SR
    f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.55 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t) + 0.1 * np.sin(8 * np.pi * f * t)
    return x * np.minimum(1, t / 0.012) * np.exp(-t * 5) * np.minimum(1, (d - t) / 0.05) / 1.6


def reed(m, d):                                # hollow, clarinet-like: odd harmonics, a little vibrato
    t = np.arange(int(d * SR)) / SR
    f = hz(m)
    ph = 2 * np.pi * f * t + 0.05 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.25) * f / 100
    x = np.sin(ph) + 0.34 * np.sin(3 * ph) + 0.14 * np.sin(5 * ph)
    return x * np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.06) / 1.4


def bell(m, d=0.6):                            # toy glockenspiel
    t = np.arange(int(d * SR)) / SR
    f = hz(m)
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2.76 * f * t) * np.exp(-t * 9)) * np.exp(-t * 7) * np.minimum(1, t / 0.002)


def snap():
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    x = np.diff(rng.uniform(-1, 1, n + 1)) * np.exp(-t * 70) + 0.6 * np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 90)
    return x / np.abs(x).max()


def brush():
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    x = np.diff(rng.uniform(-1, 1, n + 1)) * np.exp(-t * 60)
    return x / np.abs(x).max()


# 8-bar harmony in D minor: tiptoe down the chromatic stairs, then a cheeky turn
CH = [("Dm", 38, (62, 65, 69)), ("Dm", 38, (62, 65, 69)), ("Gm", 43, (62, 67, 70)), ("A7", 45, (61, 64, 67)),
      ("Dm", 38, (62, 65, 69)), ("Bb", 46, (62, 65, 70)), ("E7", 40, (62, 64, 68)), ("A7", 45, (61, 64, 67))]
WALK = [(0, 0, 3, 4), (0, -1, -2, -3), (0, 0, 3, 4), (0, 4, 7, 4), (0, 0, 3, 4), (0, -1, -2, -3), (0, 4, 3, 2), (0, -2, -4, -5)]
# melody: (bar, eighth, midi, length in eighths)
MEL_A = [(0, 0, 74, 1), (0, 1, 73, 1), (0, 2, 74, 1), (0, 5, 69, 2), (1, 0, 72, 1), (1, 1, 71, 1), (1, 2, 70, 1), (1, 5, 69, 2),
         (2, 0, 70, 1), (2, 1, 69, 1), (2, 2, 70, 1), (2, 5, 67, 2), (3, 0, 69, 1), (3, 2, 73, 1), (3, 4, 76, 3),
         (4, 0, 77, 1), (4, 1, 76, 1), (4, 2, 77, 1), (4, 5, 74, 2), (5, 0, 77, 1), (5, 1, 76, 1), (5, 2, 74, 1), (5, 5, 70, 2),
         (6, 0, 71, 1), (6, 2, 74, 1), (6, 4, 76, 1), (6, 6, 80, 1), (7, 0, 81, 1), (7, 3, 69, 1), (7, 4, 73, 1), (7, 6, 69, 1)]
MEL_B = [(0, 1, 81, 1), (0, 3, 77, 1), (0, 5, 74, 1), (1, 1, 80, 1), (1, 3, 77, 1), (1, 5, 74, 1), (2, 1, 79, 1), (2, 3, 74, 1),
         (2, 5, 70, 1), (3, 0, 69, 1), (3, 1, 70, 1), (3, 2, 71, 1), (3, 3, 72, 1), (3, 4, 73, 3), (4, 1, 81, 1), (4, 3, 77, 1),
         (4, 5, 74, 1), (5, 1, 82, 1), (5, 3, 77, 1), (5, 5, 74, 1), (6, 0, 76, 2), (6, 3, 74, 1), (6, 4, 71, 2), (7, 0, 73, 1),
         (7, 2, 76, 1), (7, 4, 81, 2)]
for bar in range(BARS):
    sec, b = bar // 8, bar % 8
    _, root, tri = CH[b]
    for q in range(4):
        put(tuba(root + WALK[b][q] - (12 if root > 44 else 0)), bar, q * 2, 0.75 if q % 2 == 0 else 0.55)
        if q % 2 == 1:
            put(snap(), bar, q * 2, 0.17)
        put(brush(), bar, q * 2 + 1, 0.05)
        for k, m in enumerate(tri):                 # tiptoe chords on the off-beats
            put(pluck(m, 0.3, 0.3), bar, q * 2 + 1, 0.16)
    for i in range(8):                              # quiet running pattern under sections 2 and 4
        if sec in (1, 3) and i % 2 == 0:
            put(pluck(tri[(i // 2) % 3] + 12, 0.35, 0.8), bar, i, 0.13)
for sec in range(4):
    for (b, e, m, ln) in (MEL_A if sec in (0, 1, 3) else MEL_B):
        bar = sec * 8 + b
        L = ln * BEAT / 2 * 0.85
        put(pluck(m, 0.6, 0.7), bar, e, 0.42)
        if sec in (1, 3):
            put(reed(m - 12, max(0.12, L)), bar, e, 0.2)
        if sec in (2, 3):
            put(bell(m + 12), bar, e, 0.10 if sec == 3 else 0.16)
room = np.zeros(N)                                  # a small room so it does not sound dry
for d, g in ((0.031, 0.22), (0.047, 0.17), (0.071, 0.12), (0.109, 0.08)):
    room += np.roll(mix, int(d * SR)) * g
x = mix + room
x = np.tanh(x / np.abs(x).max() * 1.6)
x = x / np.abs(x).max() * 0.8
os.makedirs(os.path.dirname(OUT), exist_ok=True)
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", OUT], stdin=subprocess.PIPE)
p.communicate((x * 32767).astype(np.int16).tobytes())
print("music: %.1f s -> %s" % (N / SR, OUT))
