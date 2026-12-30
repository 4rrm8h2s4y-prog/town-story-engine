"""Narration + word times for a cartoon piece (Kokoro voices + pocketsphinx, both work in a cloud session).

    python cartoon/voice.py cartoon/pieces/<name> [--voice am_michael] [--speed 1.12]

Reads <piece>/voice/script.json, writes one take per line, then voice/voice.wav and voice.json (every word timed).
A line may carry "voice": "bf_emma" (another speaker), "speed": 1.0 and "say" (the spoken form).
"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "audio_tools"))
import make_voice as MV  # noqa: E402
import narrate as N  # noqa: E402
from kokoro_onnx import Kokoro  # noqa: E402

a = sys.argv[1:]
piece = os.path.abspath(a[0])


def opt(k, d):
    return a[a.index(k) + 1] if k in a else d


vdir = os.path.join(piece, "voice")
sp = os.path.join(vdir, "script.json")
S = json.load(open(sp, encoding="utf8"))
MV.kokoro_download()
tts = Kokoro(os.path.join(MV.KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(MV.KOKORO_DIR, "voices-v1.0.bin"))
for L in S["lines"]:
    v = L.get("voice") or S.get("voice") or opt("--voice", "am_michael")
    if v[2:3] != "_":
        v = "am_michael"
    x, sr = tts.create(L.get("say") or L["text"], voice=v, speed=float(L.get("speed") or opt("--speed", 1.12)),
                       lang="en-gb" if v[0] == "b" else "en-us")
    L["file"] = L["id"] + ".wav"
    sf.write(os.path.join(vdir, L["file"]), np.asarray(x, np.float32), sr)
json.dump(S, open(sp, "w", encoding="utf8"), indent=1, ensure_ascii=False)
subprocess.run(["node", os.path.join(ROOT, "cartoon", "kit", "tools", "voice.mjs"), piece], check=True)

vj = os.path.join(piece, "voice.json")
V = json.load(open(vj, encoding="utf8"))
tmp = os.path.join(vdir, "_tmp.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(vdir, "voice.wav"), "-ar", str(N.SR), "-ac", "1", tmp],
               check=True)
audio, _ = sf.read(tmp, dtype="float32")
os.remove(tmp)
align, ok, total = N.aligner(), 0, 0
for L in V["lines"]:
    s = max(0.0, L["t0"] - 0.05)
    seg = audio[int(s * N.SR):int((L["t1"] + 0.15) * N.SR)]
    toks = [w["w"] for w in L["words"]]
    T = align(seg, toks)
    ok += sum(t is not None for t in T)
    total += len(toks)
    for w, (t0, t1) in zip(L["words"], N.fill(T, toks, len(seg) / N.SR)):
        w["t0"], w["t1"] = round(s + float(t0), 3), round(s + float(t1), 3)
        w.pop("est", None)
json.dump(V, open(vj, "w", encoding="utf8"), indent=1, ensure_ascii=False)
print("words timed: %d of %d, %.1f seconds" % (ok, total, V["duration"]))
