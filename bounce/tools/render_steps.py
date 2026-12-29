"""Draw a video in steps on a slow computer (no fast graphics card). It can be stopped and started again: pictures
that are already there are kept. First every 2nd picture of the whole video (that is the preview, in full quality),
then the ones in between.

    python bounce/tools/render_steps.py <clip_dir> [--res 1080x1920] [--samples 4] [--jobs 2] [--pass 1|2|12]
           [--segs 3,7] [--redo]     changed scenes are noticed by themselves; --redo draws everything again
Then: python bounce/tools/story_render.py <clip_dir> --only-post
"""
import argparse
import glob
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.dirname(HERE)
ROOT = os.path.dirname(B)
sys.path[:0] = [HERE, ROOT, os.path.join(B, "core")]
import anim  # noqa: E402
import plan_story  # noqa: E402
import settings  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("clip")
ap.add_argument("--res", default="1080x1920")
ap.add_argument("--samples", type=int, default=4)
ap.add_argument("--jobs", type=int, default=2)
ap.add_argument("--pass", dest="passes", default="12")
ap.add_argument("--segs")
ap.add_argument("--redo", action="store_true")
ap.add_argument("--plan-only", action="store_true", help="only work out what has to be drawn")
a = ap.parse_args()
clip = os.path.abspath(a.clip)
FPS, segs, frames_of, build = plan_story.load(clip)
want = [int(v) for v in a.segs.split(",")] if a.segs else list(range(len(segs)))
count = {}


def changed(old, new):
    """Frame numbers whose picture changed between two bakes (None = everything: the set or a prop changed)."""
    def rest(d):
        d = {k: v for k, v in d.items() if k != "frames"}
        d["effects"] = [e for e in d.get("effects", []) if e.get("kind") != "sfx"]
        return json.dumps(d, sort_keys=True)
    if rest(old) != rest(new):
        return None
    of, nf = old["frames"], new["frames"]
    diff = {k for k in range(max(len(of), len(nf))) if k >= len(of) or k >= len(nf) or of[k] != nf[k]}
    return sorted({j + 1 for k in diff for j in (k - 1, k) if j >= 0})       # blur looks one frame ahead


for i in want:
    d = os.path.join(clip, "segs", str(i))
    os.makedirs(os.path.join(d, "frames"), exist_ok=True)
    data = build(i).bake(FPS)
    new = os.path.join(d, "bake_new.json")
    anim.save(data, new)
    old = os.path.join(d, "bake.json")
    tag = os.path.join(d, "res.txt")
    if a.redo or not os.path.exists(tag) or open(tag).read() != a.res:
        for f in glob.glob(os.path.join(d, "frames", "*.png")):
            os.remove(f)
        open(tag, "w").write(a.res)
    elif os.path.exists(old):
        ch = changed(json.load(open(old)), json.load(open(new)))
        fs = glob.glob(os.path.join(d, "frames", "*.png"))
        rm = [f for f in fs if ch is None or int(os.path.basename(f)[:4]) in ch]
        for f in rm:
            os.remove(f)
        if rm:
            print("segment %d changed: %d pictures to draw again" % (i, len(rm)), flush=True)
    os.replace(new, old)
    count[i] = len(data["frames"])


if a.plan_only:
    sys.exit(0)


def good(f):
    try:                                      # a picture cut off half-way has no end mark
        with open(f, "rb") as h:
            h.seek(-12, 2)
            return b"IEND" in h.read()
    except OSError:
        return False


def draw(job):
    i, fr = job
    d = os.path.join(clip, "segs", str(i))
    for _ in range(3):
        todo = [f for f in fr if not good(os.path.join(d, "frames", "%04d.png" % f))]
        if not todo:
            return True
        r = subprocess.run([settings.blender_exe(), "-b", "--python", os.path.join(B, "render", "blender_render.py"), "--",
                            os.path.join(d, "bake.json"), os.path.join(d, "frames"), "--res", a.res, "--samples",
                            str(a.samples), "--quality", "preview", "--frames", ",".join(map(str, todo)) + ","],
                           capture_output=True, text=True)
    print("segment %d is not complete\n%s" % (i, (r.stdout + r.stderr)[-1200:]), flush=True)
    return False


t0 = time.time()
ok = True
for ps in a.passes:
    jobs = [(i, list(range(1 if ps == "1" else 2, count[i] + 1, 2))) for i in want]
    with ThreadPoolExecutor(a.jobs) as ex:
        for (i, _), res in zip(jobs, ex.map(draw, jobs)):
            ok &= res
            print("pass %s, segment %d %s  (%d min)" % (ps, i, "ok" if res else "FAILED", (time.time() - t0) / 60), flush=True)
sys.exit(0 if ok else 1)
