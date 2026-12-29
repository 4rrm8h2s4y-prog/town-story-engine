"""Draws a video in a cloud session without a graphics card. Can be stopped and started again: finished parts are kept.

    python cloud/render.py <name> --stills     one picture per beat -> bounce/clips/<name>/stills.jpg (look at it first)
    python cloud/render.py <name>              draws for up to 9 minutes, then prints MORE (run it again) or DONE
    python cloud/render.py <name> --redo 3,7   throws beats 3 and 7 away first (after changing them in plan.json)

About 4-5 seconds per picture, 12 pictures per second of video: a 50 second video takes about 45-60 minutes.
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.update(TOWN_CLOUD="1", TOWN_FPS="12")
os.environ["PATH"] = os.path.join(ROOT, "cloud") + os.pathsep + os.environ["PATH"]
sys.path.insert(0, ROOT)
import make_video as M  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("name")
ap.add_argument("--stills", action="store_true")
ap.add_argument("--redo", default="")
ap.add_argument("--minutes", type=float, default=9)
a = ap.parse_args()
clip, start = M.clip_dir(a.name), time.time()
st = M._story(clip)


def draw(i, out, res, frames=None):
    cmd = [sys.executable, os.path.join(ROOT, "bounce", "run.py"), os.path.join(clip, "story.py"), "--fps", str(st.FPS),
           "--res", res, "--samples", "1", "--quality", "preview", "--sheet-only", "--out", out]
    r = subprocess.run(cmd + (["--frames", frames] if frames else []), env=dict(os.environ, SEG=str(i)),
                       capture_output=True, text=True)
    if "done ->" not in r.stdout:
        sys.exit("beat %d FAILED\n%s\n%s" % (i, r.stdout[-1500:], r.stderr[-1500:]))


def need(i):
    f0, f1 = st.frames_of(*st.SEGMENTS[i][1:3])
    return f1 - f0


if a.stills:
    import cv2
    import numpy as np
    pics = []
    for i in range(len(st.SEGMENTS)):
        out, k = os.path.join(clip, "stills", str(i)), max(1, need(i) // 2)
        shutil.rmtree(out, ignore_errors=True)
        draw(i, out, "360x640", "%d-%d" % (k, k))
        im = cv2.imread(sorted(glob.glob(os.path.join(out, "frames", "*.png")))[0])
        cv2.putText(im, str(i), (8, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 255, 255), 3)
        pics.append(im)
        print("still", i, flush=True)
    while len(pics) % 6:
        pics.append(np.zeros_like(pics[0]))
    cv2.imwrite(os.path.join(clip, "stills.jpg"), np.vstack([np.hstack(pics[r:r + 6]) for r in range(0, len(pics), 6)]))
    print("STILLS ->", os.path.join(clip, "stills.jpg"))
    sys.exit(0)

for i in [x for x in a.redo.split(",") if x]:
    shutil.rmtree(os.path.join(clip, "segs", i), ignore_errors=True)
for i in range(len(st.SEGMENTS)):
    out = os.path.join(clip, "segs", str(i))
    if os.path.exists(os.path.join(out, "ok")) and len(glob.glob(os.path.join(out, "frames", "*.png"))) == need(i):
        continue
    if time.time() - start > a.minutes * 60 - 5 * need(i) - 25 and time.time() - start > 60:
        print("MORE: %d of %d beats finished, run the same command again" % (i, len(st.SEGMENTS)))
        sys.exit(0)
    shutil.rmtree(out, ignore_errors=True)
    t = time.time()
    draw(i, out, "1080x1920")
    open(os.path.join(out, "ok"), "w").close()
    print("beat %d/%d drawn (%d pictures, %.0f s)" % (i, len(st.SEGMENTS) - 1, need(i), time.time() - t), flush=True)
subprocess.run([sys.executable, os.path.join(ROOT, "bounce", "tools", "story_render.py"), clip, "--only-post"], check=True)
print("DONE ->", os.path.join(clip, "out.mp4"))
