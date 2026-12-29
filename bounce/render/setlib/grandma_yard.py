"""grandma_yard: Grandma's little pink cottage and its garden (saved set; metadata in grandma_yard.json).

The cottage stands behind the actors: walls x -8..8, y -20..-9, eaves at z 8, ridge along x at z 14 (a giant can burst
through the roof at (0, -14.5)). Green lawn, stepping stones, picket fence, flowers, a mailbox, neighbours behind.
"""
import math

import bpy

import sets as S
from sets import Batch, box, mat, plane, asphalt_mat, _noise_mat, _link

HX, Y0, Y1, EAVE, RIDGE = 8.0, -20.0, -9.0, 8.0, 14.0


def cottage(x, y, wall, roof, s=1.0, face=1, name="cot"):
    """Gabled cottage, front wall on the line y, facing +y (face=1) or -y."""
    hx, dep, ev, rg = HX * s, (Y1 - Y0) * s, EAVE * s, RIDGE * s
    white = mat("gy_white", "#ffffff", 0.5)
    B = Batch(name)
    cy = y - face * dep / 2
    B.box((x, cy, ev / 2), (2 * hx, dep, ev), wall)
    f = lambda o: y + face * o * s  # noqa: E731
    B.box((x, f(0.12), 3.1 * s), (3.4 * s, 0.24, 6.2 * s), white)
    B.box((x, f(0.28), 2.9 * s), (2.6 * s, 0.24, 5.6 * s), mat("gy_door", "#2bb3a3", 0.5))
    B.box((x + 0.9 * s, f(0.46), 2.9 * s), (0.25 * s, 0.2, 0.25 * s), mat("gy_knob", "#f5c542", 0.3))
    for dx in (-5.0, 5.0):
        B.box((x + dx * s, f(0.12), 4.0 * s), (3.7 * s, 0.24, 3.5 * s), white)
        B.box((x + dx * s, f(0.26), 4.0 * s), (3.1 * s, 0.2, 2.9 * s), mat("gy_glass", "#a9e4ff", 0.12, emit=0.3, spec=0.8))
        B.box((x + dx * s, f(0.4), 4.0 * s), (0.2 * s, 0.12, 2.9 * s), white)
        B.box((x + dx * s, f(0.4), 4.0 * s), (3.1 * s, 0.12, 0.2 * s), white)
        B.box((x + dx * s, f(0.6), 2.0 * s), (3.9 * s, 1.0 * s, 0.6 * s), mat("gy_box", "#8a5a33", 0.8))
        for k in range(5):
            B.box((x + (dx - 1.4 + k * 0.7) * s, f(0.7), 2.55 * s), (0.5 * s, 0.5 * s, 0.6 * s),
                  mat("gy_f%d" % (k % 3), ("#ff5d8f", "#ffd23f", "#ffffff")[k % 3], 0.7))
    B.build()
    for sx in (-1, 1):                                           # gable ends
        xx = x + sx * hx
        me = bpy.data.meshes.new("gable")
        me.from_pydata([(xx, cy - dep / 2, ev), (xx, cy + dep / 2, ev), (xx, cy, rg)], [], [(0, 1, 2)])
        me.materials.append(wall)
        _link(bpy.data.objects.new("gable", me))
    pitch = math.atan2(rg - ev, dep / 2)
    slab = (dep / 2) / math.cos(pitch) + 1.1 * s
    for sy in (-1, 1):
        r = box("roof", (x, cy + sy * (dep / 4 + 0.25 * s), (ev + rg) / 2 + 0.12 * s), (2 * hx + 1.6 * s, slab, 0.5 * s), roof, bevel=0)
        r.rotation_euler[0] = -sy * pitch
    return cy


def build(rng, lk):
    plane("gy_lawn", -900, -900, 900, 900, 0.0, _noise_mat("gy_grass", "#79d84f", "#66c93f", scale=14.0, rough=0.9, bump=0.15))
    wall, roof = mat("gy_wall", "#ffb3cf", 0.8), mat("gy_roof", "#c2413b", 0.8)
    cottage(0, Y1, wall, roof, name="grandma_house")
    white = mat("gy_white", "#ffffff", 0.5)
    G = Batch("gy_ground")
    stone = _noise_mat("gy_stone", "#f6e3b8", "#ecd6a4", scale=20.0, rough=0.8, bump=0.05)
    for i in range(7):
        G.box((0.25 * (-1) ** i, -7.2 + i * 2.6, 0.04), (2.6, 1.9, 0.08), stone)
    G.box((0, 14.5, 0.04), (900, 5.0, 0.08), stone)
    G.box((0, 25.0, 0.03), (900, 16.0, 0.06), asphalt_mat("asphalt"))
    for i in range(-14, 15):
        G.box((i * 8.0, 25.0, 0.07), (3.6, 0.35, 0.02), mat("gy_line", "#ffd23f", 0.6))
    G.build()
    F = Batch("gy_fence")                                         # low fence beside the house (never before a face)
    for sx in (-1, 1):
        for i in range(17):
            x = sx * (9.4 + i * 1.5)
            F.box((x, -10.0, 1.3), (0.7, 0.2, 2.6), white)
        for z in (0.9, 1.9):
            F.box((sx * 21.4, -10.12, z), (24.6, 0.12, 0.3), white)
    F.build()
    P = Batch("gy_plants")
    leaf, leaf2, trunk = mat("gy_leaf", "#4fc65a", 0.85), mat("gy_leaf2", "#7ddb5e", 0.85), mat("gy_trunk", "#8a5a33", 0.9)
    cols = [mat("gy_p%d" % i, c, 0.7) for i, c in enumerate(("#ff5d8f", "#ffd23f", "#a56bff", "#ffffff", "#ff8a3d"))]
    for i in range(46):                                           # flower beds along the wall and the fence
        x = -7.4 + (i % 23) * 0.68 if i < 23 else rng.uniform(9.5, 30) * rng.choice((-1, 1))
        if abs(x) < 2.1:
            continue
        y = -8.3 + rng.uniform(-0.3, 0.5)
        P.box((x, y, 0.45), (0.12, 0.12, 0.9), leaf)
        P.box((x, y, 1.0), (0.45, 0.45, 0.4), cols[i % 5])
    for (x, y, s) in ((-14, -14, 1.2), (15, -15, 1.3), (-26, -13, 1.0), (28, -12, 1.1), (-22, 16.5, 1.0), (24, 16.5, 1.0)):
        P.box((x, y, 2.4 * s), (0.9 * s, 0.9 * s, 4.8 * s), trunk)
        P.box((x, y, 6.2 * s), (5.4 * s, 5.4 * s, 3.8 * s), leaf)
        P.box((x, y, 8.8 * s), (3.6 * s, 3.6 * s, 2.0 * s), leaf2)
    for (x, y, s) in ((-70, -70, 36), (-15, -90, 44), (50, -80, 38), (105, -70, 32), (-120, -60, 30)):
        P.cone((x, y, -1.0), s, s * 0.45, s * 0.42, mat("gy_hill", "#8fdc7a", 0.9), sides=18)
    P.box((13.5, 11.0, 1.7), (0.35, 0.35, 3.4), white)                # mailbox
    P.box((13.5, 11.0, 3.8), (1.2, 1.9, 1.1), mat("gy_mail", "#3f8cff", 0.4))
    P.box((14.2, 11.3, 4.4), (0.1, 0.5, 0.8), mat("gy_flag", "#e5484d", 0.5))
    P.build()
    looks = (("#8fd3ff", "#3b4a9c"), ("#ffe08a", "#d9822b"), ("#c7a8ff", "#5b3fa0"), ("#a4eccb", "#1f8f7a"))
    for i, (x, y, fc) in enumerate(((-36, -16, 1), (36, -16, 1), (-62, -20, 1), (62, -20, 1), (-40, 39, -1), (-13, 39, -1),
                                    (14, 39, -1), (41, 39, -1))):
        a, b = looks[i % 4]
        cottage(x, y, mat("gy_w" + a[1:], a, 0.8), mat("gy_r" + b[1:], b, 0.8), s=1.0 if fc > 0 else 0.95, face=fc)
