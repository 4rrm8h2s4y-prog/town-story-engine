"""Very quick look at a video before the preview: a few small stills of every beat on one sheet.

    python bounce/tools/stills.py <clip_dir> [beats, e.g. 0,3,7] [--res 270x480] [--jobs 3] [--per 3]
-> <clip_dir>/stills/sheet_1.jpg ...   (one still just after every cut, and one near the end of every shot)
"""
import argparse
import glob
import json
import os
import subprocess
import sys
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
ap.add_argument("beats", nargs="?")
ap.add_argument("--res", default="270x480")
ap.add_argument("--jobs", type=int, default=4)
ap.add_argument("--rows", type=int, default=3)
a = ap.parse_args()
clip = os.path.abspath(a.clip)
FPS, segs, frames_of, build = plan_story.load(clip)
out = os.path.join(clip, "stills")
os.makedirs(out, exist_ok=True)


def prep(i):
    S = build(i)
    d = os.path.join(out, "%02d" % i)
    os.makedirs(d, exist_ok=True)
    for f in glob.glob(os.path.join(d, "*.png")):
        os.remove(f)
    data = S.bake(FPS)
    anim.save(data, os.path.join(d, "bake.json"))
    n, cuts = len(data["frames"]), sorted(c[0] for c in S.cuts) + [S.duration]
    fr = set()
    for c0, c1 in zip(cuts, cuts[1:]):
        fr |= {int(c0 * FPS + (c1 - c0) * FPS * u) + 1 for u in (0.12, 0.88)}
    return i, d, sorted(min(n, max(1, f)) for f in fr)


def draw(job):
    i, d, fr = job
    r = subprocess.run([settings.blender_exe(), "-b", "--python", os.path.join(B, "render", "blender_render.py"), "--",
                        os.path.join(d, "bake.json"), d, "--res", a.res, "--samples", "4", "--blur", "0", "--quality", "preview",
                        "--frames", ",".join(map(str, fr)) + ","], capture_output=True, text=True)
    if "RENDERED" not in r.stdout:
        print("beat %d FAILED\n%s\n%s" % (i, r.stdout[-1500:], r.stderr[-1500:]))


want = [int(v) for v in a.beats.split(",")] if a.beats else range(len(segs))
jobs = [prep(i) for i in want]
with ThreadPoolExecutor(a.jobs) as ex:
    list(ex.map(draw, jobs))
from PIL import Image, ImageDraw  # noqa: E402
cells = []
for i, d, fr in jobs:
    for f in sorted(glob.glob(os.path.join(d, "*.png"))):
        im = Image.open(f).convert("RGB")
        ImageDraw.Draw(im).text((6, 4), "%d/%s" % (i, os.path.basename(f)[1:4]), fill=(255, 0, 0))
        cells.append(im)
for f in glob.glob(os.path.join(out, "sheet_*.jpg")):
    os.remove(f)
w, h = map(int, a.res.split("x"))
cols, per = 7, 7 * a.rows
for k in range(0, len(cells), per):
    sh = Image.new("RGB", (w * cols, h * a.rows))
    for j, im in enumerate(cells[k:k + per]):
        sh.paste(im, (j % cols * w, j // cols * h))
    sh.save(os.path.join(out, "sheet_%d.jpg" % (k // per + 1)), quality=88)
print("stills:", len(cells), "->", out)
