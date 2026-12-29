"""Fast, multi-voice narration with exact word times (free Microsoft voices).

Used by `make_video.py voice` when settings.json has "voice" -> "provider": "edge" and "play_speed" (and the clip has no
recording of your own). Writes <clip>/audio/vo.wav and <clip>/timings.json directly.

settings.json -> "voice":
    "edge_voice"   the narrator
    "play_speed"   1.3 = played 1.3 times faster
    "pitch_up"     true = the pitch rises with the speed (like speeding up a tape); false = same pitch, only faster
    "max_pause"    silences longer than this (seconds) are cut down to it
    "characters"   {"grandma": {"voice": ..., "rate": "-4%", "pitch": "-12Hz", "play_speed": 1.2, "pitch_up": false}}

<clip>/voice_plan.json (optional):
    {"speakers": [["grandma", "Max, have you seen my vase?"]],     exact words from the script -> who says them
     "pauses": [["She looked", 0.6]],                              silence before these words
     "tail": 0.4}                                                  silence after the last word
"""
import asyncio
import json
import os
import re
import subprocess
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import settings  # noqa: E402

SR = 48000


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


async def _speak(text, voice, rate, pitch, path):
    import edge_tts
    proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or None
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary", proxy=proxy)
    words = []
    with open(path, "wb") as f:
        async for ch in c.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, ch["text"]))
    return words


def _load(path, af=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path] + (["-af", af] if af else []) + \
          ["-ar", str(SR), "-ac", "1", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.float32).copy()


def _token_times(tokens, words):
    """Spread the engine's words over our tokens by matching letters in order."""
    letters, owner = "", []
    for i, (_, _, w) in enumerate(words):
        n = norm(w)
        letters += n
        owner += [i] * len(n)
    out, k = [], 0
    for tok in tokens:
        n = norm(tok)
        j = letters.find(n, k, k + len(n) + 12) if n else -1
        if j < 0:
            j = min(k, max(0, len(owner) - 1))
        e = min(len(owner) - 1, j + max(0, len(n) - 1))
        out.append([words[owner[j]][0], words[owner[e]][1]])
        k = j + len(n)
    return out


def _squeeze(a, times, max_pause, keep):
    """Cut silences longer than max_pause; `keep` = {token index: pause to have before that token}."""
    win = int(0.01 * SR)
    n = len(a) // win
    e = np.sqrt((a[:n * win].reshape(n, win) ** 2).mean(1) + 1e-12)
    loud = e > max(1e-4, np.percentile(e, 95) * 0.03)
    first, last = int(np.argmax(loud)), n - int(np.argmax(loud[::-1]))
    parts, marks, out_len = [], [(0.0, 0.0)], 0
    i = first
    while i < last:
        j = i
        while j < last and loud[j] == loud[i]:
            j += 1
        seg = a[i * win:j * win]
        if not loud[i]:
            t0, t1 = i * 0.01, j * 0.01
            want = next((p for k, p in keep.items() if t0 - 0.12 <= times[k][0] <= t1 + 0.12), max_pause)
            L = int(want * SR)
            if want > max_pause and len(seg) < L:
                seg = np.concatenate([seg[:len(seg) // 2], np.zeros(L - len(seg), np.float32), seg[len(seg) // 2:]])
            elif len(seg) > L:
                h = L // 2
                seg = np.concatenate([seg[:h], seg[len(seg) - (L - h):]])
        marks.append((i * 0.01, out_len / SR))
        parts.append(seg)
        out_len += len(seg)
        marks.append((j * 0.01, out_len / SR))
        i = j
    xs, ys = [m[0] for m in marks], [m[1] for m in marks]
    return np.concatenate(parts), [[float(np.interp(s, xs, ys)), float(np.interp(t, xs, ys))] for s, t in times]


def _find(tokens, phrase, start=0):
    p = [norm(w) for w in phrase.split()]
    t = [norm(w) for w in tokens]
    for i in range(start, len(t) - len(p) + 1):
        if t[i:i + len(p)] == p:
            return i, i + len(p)
    raise SystemExit("voice_plan.json: %r is not in the script" % phrase)


def make(clip):
    cfg = settings.load()["voice"]
    script = open(os.path.join(clip, "script.txt"), encoding="utf8").read()
    tokens = script.split()
    pp = os.path.join(clip, "voice_plan.json")
    plan = json.load(open(pp, encoding="utf8")) if os.path.exists(pp) else {}
    who = ["narrator"] * len(tokens)
    for name, line in plan.get("speakers", []):
        i, j = _find(tokens, line)
        who[i:j] = [name] * (j - i)
    pauses = {_find(tokens, ph)[0]: s for ph, s in plan.get("pauses", [])}
    base = dict(voice=cfg["edge_voice"], rate=cfg.get("rate", "+0%"), pitch=cfg.get("pitch", "+0Hz"),
                play_speed=float(cfg.get("play_speed", 1.0)), pitch_up=bool(cfg.get("pitch_up", False)))
    max_pause = float(cfg.get("max_pause", 0.16))
    adir = os.path.join(clip, "audio")
    os.makedirs(adir, exist_ok=True)
    runs, i = [], 0
    while i < len(tokens):
        j = i
        while j < len(tokens) and who[j] == who[i]:
            j += 1
        runs.append((i, j))
        i = j
    out, times, t_now = [], [], 0.0
    ref = None
    for r, (i, j) in enumerate(runs):
        v = dict(base, **(cfg.get("characters", {}).get(who[i], {}) if who[i] != "narrator" else {}))
        text = re.sub(r'["\u201c\u201d]', "", " ".join(tokens[i:j]))
        f = os.path.join(adir, "line_%02d_%s.mp3" % (r, who[i]))
        for attempt in range(5):                             # the free service sometimes hangs up: try again
            try:
                words = asyncio.run(_speak(text, v["voice"], v["rate"], v["pitch"], f))
                break
            except Exception as e:  # noqa: BLE001
                if attempt == 4:
                    raise
                print("voice part %d (%s): %s, trying again..." % (r, v["voice"], type(e).__name__), flush=True)
                time.sleep(2 * (attempt + 1))
        sp = float(v["play_speed"])
        a = _load(f)
        tt = _token_times(tokens[i:j], words)
        inner = {k - i: p * sp for k, p in pauses.items() if i < k < j}          # squeeze works before the speed-up
        a, tt = _squeeze(a, tt, max_pause * sp, inner)
        tmp = os.path.join(adir, "_t.wav")
        import wave
        w = wave.open(tmp, "w")
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
        a = _load(tmp, "asetrate=%d,aresample=%d" % (round(SR * sp), SR) if v["pitch_up"] else "atempo=%.4f" % sp)
        os.remove(tmp)
        rms = float(np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)))
        ref = ref or rms
        a *= ref / rms                                                           # every voice equally loud
        gap = pauses.get(i, 0.0 if r == 0 else max_pause)
        out += [np.zeros(int(gap * SR), np.float32), a]
        t_now += int(gap * SR) / SR
        times += [[round(s / sp + t_now, 3), round(e / sp + t_now, 3)] for s, e in tt]
        t_now += len(a) / SR
    tail = float(plan.get("tail", 0.35))
    out.append(np.zeros(int(tail * SR), np.float32))
    a = np.concatenate(out)
    import wave
    w = wave.open(os.path.join(adir, "vo.wav"), "w")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
    json.dump(dict(words=tokens, times=times, duration=round(len(a) / SR, 3)),
              open(os.path.join(clip, "timings.json"), "w"), indent=0)
    print("voice: %d words, %d voice parts, %.1f seconds" % (len(tokens), len(runs), len(a) / SR))


if __name__ == "__main__":
    make(sys.argv[1])
