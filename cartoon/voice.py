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
TEMPO = 1.12   # the owner wants it fast, so that nobody skips: about 230-240 words a minute. Line speeds stay 1.0-1.18.
PAUSE = 0.5    # the pauses between the lines ("after") are halved, except long ones (0.7 s and more = on purpose)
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
    x, sr = tts.create(L.get("say") or L["text"], voice=v, speed=min(1.5, TEMPO * float(L.get("speed") or opt("--speed", 1.12))),
                       lang="en-gb" if v[0] == "b" else "en-us")
    x = N.tidy(np.asarray(x, np.float32), sr, max_pause=0.13)
    L["file"] = L["id"] + ".wav"
    sf.write(os.path.join(vdir, L["file"]), np.asarray(x, np.float32), sr)
keep = json.dumps(S, indent=1, ensure_ascii=False)
for L in S["lines"]:
    p = L.get("after", 0.2)
    L["after"] = p if p >= 0.7 else round(p * PAUSE, 3)
open(sp, "w", encoding="utf8").write(json.dumps(S, indent=1, ensure_ascii=False))
try:
    subprocess.run(["node", os.path.join(ROOT, "cartoon", "kit", "tools", "voice.mjs"), piece], check=True)
finally:
    open(sp, "w", encoding="utf8").write(keep)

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
print("words timed: %d of %d, %.1f seconds, %d words a minute" % (ok, total, V["duration"], total * 60 / V["duration"]))
