"""town_square: a bright, colourful main street (saved set; metadata in town_square.json).

Actors on the light plaza around the origin, a row of candy-coloured shops behind them (y -15), the town hall with a
clock in the middle, the bakery on screen-left, the dentist on screen-right, a road and more houses in front (+y).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, asphalt_mat, _noise_mat

FACE = (math.radians(90), 0, math.radians(180))


def shop(B, x, y, w, h, wall, roof, awn, side=1, door_x=0.0):
    """Shop front on the line y, facing +y (side=1) or -y (side=-1)."""
    d = 9.0
    f = lambda o: y + side * o  # noqa: E731
    B.box((x, f(-d / 2), h / 2), (w, d, h), wall)
    B.box((x, f(-d / 2), h + 0.35), (w + 0.7, d + 0.7, 0.7), roof)
    white, glass = mat("tq_white", "#ffffff", 0.5), mat("tq_glass", "#9fdcff", 0.12, emit=0.25, spec=0.8)
    B.box((x + door_x, f(0.12), 2.7), (2.7, 0.24, 5.4), white)
    B.box((x + door_x, f(0.26), 2.55), (2.1, 0.2, 4.9), roof)
    for dx in ((-w * 0.31, w * 0.31) if door_x == 0 else (-door_x * 0.8,)):
        ww = w * 0.27 if door_x == 0 else w * 0.42
        B.box((x + dx, f(0.12), 3.0), (ww + 0.5, 0.24, 3.5), white)
        B.box((x + dx, f(0.26), 3.0), (ww, 0.2, 3.0), glass)
    n = int(w // 1.2)
    for i in range(n):                                       # striped awning
        B.box((x - w / 2 + (i + 0.5) * w / n, f(0.95), 5.75), (w / n, 1.9, 0.3), awn if i % 2 else white)
    if h > 10.5:
        for dx in (-w * 0.28, w * 0.28):
            B.box((x + dx, f(0.12), h - 2.0), (2.5, 0.24, 2.3), white)
            B.box((x + dx, f(0.26), h - 2.0), (2.0, 0.2, 1.8), glass)


def build(rng, lk):
    plane("tq_lawn", -900, -900, 900, 900, 0.0, _noise_mat("tq_grass", "#79d84f", "#66c93f", scale=14.0, rough=0.9, bump=0.15))
    G = Batch("tq_ground")
    pave, pave2 = _noise_mat("tq_pave", "#fbe7bd", "#f6deac", scale=20.0, rough=0.8, bump=0.05), _noise_mat("tq_pave2", "#f3cf8e", "#edc680", scale=20.0, rough=0.8, bump=0.05)
    G.box((0, -2.0, 0.03), (110, 26, 0.06), pave)
    for i in range(-9, 10):
        for j in range(-3, 3):
            if (i + j) % 2 == 0:
                G.box((i * 5.0, j * 4.4 + 0.2, 0.035), (5.0, 4.4, 0.06), pave2)
    G.box((0, 20.0, 0.03), (900, 17, 0.06), asphalt_mat("asphalt"))
    for i in range(-14, 15):
        G.box((i * 8.0, 20.0, 0.07), (3.6, 0.35, 0.02), mat("tq_line", "#ffd23f", 0.6))
    G.box((0, 31.0, 0.05), (900, 5, 0.1), pave)
    G.build()
    c = dict(coral="#ff7a6b", mint="#5fd6a8", yellow="#ffd04d", sky="#57b8ff", lilac="#b792ff", pink="#ff9fcb",
             orange="#ffa24a", teal="#22b8b0")
    m = {k: mat("tq_" + k, v, 0.75) for k, v in c.items()}
    red, navy, choc = mat("tq_red", "#e5484d", 0.6), mat("tq_navy", "#3b4a9c", 0.6), mat("tq_choc", "#8b4a2b", 0.6)
    B = Batch("tq_shops")
    y = -15.0
    shop(B, -13.5, y, 12, 9.6, m["pink"], choc, red)                                # bakery
    shop(B, 13.5, y, 12, 9.6, m["mint"], m["teal"], m["sky"])                         # dentist
    shop(B, -26.5, y, 12, 12.0, m["yellow"], m["orange"], m["teal"])
    shop(B, 26.5, y, 12, 12.4, m["coral"], navy, m["yellow"])
    shop(B, -39.5, y, 12, 10.0, m["sky"], navy, red)
    shop(B, 39.5, y, 12, 9.4, m["lilac"], m["lilac"], m["pink"])
    # town hall: white columns, a pediment, a clock
    white, cream = mat("tq_white", "#ffffff", 0.5), mat("tq_cream", "#fff3da", 0.7)
    B.box((0, y - 5.0, 6.0), (13.4, 9.0, 12.0), cream)
    B.box((0, y + 0.6, 0.35), (13.6, 2.6, 0.7), white)
    for x in (-5.4, -2.7, 2.7, 5.4):
        B.cone((x, y + 0.9, 0.7), 0.5, 0.45, 8.6, white, sides=14)
    B.box((0, y + 0.7, 9.9), (13.8, 2.4, 1.4), white)
    B.box((0, y - 0.4, 3.6), (3.2, 0.3, 6.2), choc)
    B.box((0, y - 4.0, 14.0), (5.0, 5.0, 5.0), cream)
    B.box((0, y - 4.0, 16.8), (5.8, 5.8, 0.7), white)
    B.cone((0, y - 4.0, 17.1), 3.4, 0.0, 4.2, m["teal"], sides=4, rot=math.pi / 4)
    for (xx, yy) in ((-46.0, -8.0),):
        B.box((xx, yy, 0.0), (0.1, 0.1, 0.1), white)
    # across the street
    for i, (k1, r, a) in enumerate((("lilac", navy, m["yellow"]), ("mint", choc, red), ("coral", navy, m["sky"]),
                                    ("yellow", m["teal"], m["pink"]), ("sky", choc, m["orange"]), ("pink", navy, m["mint"]))):
        shop(B, -40 + i * 16, 36.0, 13, 9.5 + (i % 3) * 1.4, m[k1], r, a, side=-1)
    B.build()
    clock = Batch("tq_clock")
    for z, w in ((14.4, 1),):
        clock.box((0, y - 1.42, z), (3.0, 0.16, 3.0), white)
        clock.box((0, y - 1.32, z + 0.5), (0.22, 0.06, 1.1), navy)
        clock.box((0.4, y - 1.32, z), (0.9, 0.06, 0.22), navy)
    clock.build()
    K.text("TOWN HALL", (0, y + 1.98, 9.9), 1.35, "#3b4a9c", rot=FACE)
    K.text("BAKERY", (-13.5, y + 0.2, 8.0), 1.9, "#ffffff", rot=FACE, extrude=0.12)
    K.text("DENTIST", (13.5, y + 0.2, 8.0), 1.9, "#ffffff", rot=FACE, extrude=0.12)
    T = Batch("tq_trees")
    leaf, leaf2, trunk = mat("tq_leaf", "#4fc65a", 0.85), mat("tq_leaf2", "#7ddb5e", 0.85), mat("tq_trunk", "#8a5a33", 0.9)
    for (x, yy, s) in ((-20.2, -11.5, 1.0), (20.2, -11.5, 1.05), (-33, -11.0, 1.1), (33, -11.0, 1.0), (-7.4, -12.4, 0.62),
                       (7.4, -12.4, 0.62), (-30, 29.0, 1.1), (-6, 29.0, 1.0), (18, 29.0, 1.1), (42, 29.0, 1.0)):
        T.cone((x, yy, 0.0), 1.5 * s, 1.35 * s, 0.9 * s, white, sides=10)
        T.box((x, yy, 2.2 * s), (0.6 * s, 0.6 * s, 3.4 * s), trunk)
        T.box((x, yy, 5.0 * s), (4.2 * s, 4.2 * s, 3.0 * s), leaf)
        T.box((x, yy, 7.0 * s), (2.9 * s, 2.9 * s, 1.6 * s), leaf2)
    for (x, yy, s) in ((-70, -60, 34), (-20, -80, 42), (45, -70, 36), (95, -60, 30), (-110, -50, 28)):    # soft hills
        T.cone((x, yy, -1.0), s, s * 0.45, s * 0.42, mat("tq_hill", "#8fdc7a", 0.9), sides=18)
    T.build()
    F = Batch("tq_bunting")                                                       # little flags over the plaza
    cols = [red, m["yellow"], m["sky"], m["mint"], m["lilac"]]
    for k in range(46):
        x = -34.5 + k * 1.5
        F.box((x, -11.6, 11.0 - 1.1 * math.sin(math.pi * ((k % 12) / 11.0))), (0.75, 0.08, 0.95), cols[k % 5])
    F.build(shadows=False)
