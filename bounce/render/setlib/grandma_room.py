"""grandma_room: Grandma's cosy living room (saved set; metadata in grandma_room.json).

The vase table (SURFACES "vase_table") stands behind the actors at (0, -4.3), sofa on screen-right... window, clock,
photos and the BASEMENT door on the back wall (x 9). Indoor: walls and ceiling are cutaways. Ceiling at 15 (tall Grandma).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat

FACE = (math.radians(90), 0, math.radians(180))


def build(rng, lk):
    X0, X1, Y0, Y1, H = -17.0, 17.0, -11.0, 13.0, 15.0
    dark = bool(lk.get("night"))
    L = lk.get("lights", 1.0)
    plane("gr_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0,
          _noise_mat("gr_planks", "#c98f58", "#b77c48", scale=6.0, rough=0.5, bump=0.1, detail=2))
    wall, stripe = mat("gr_wall", "#bfe8df", 0.85), mat("gr_stripe", "#a8dcd1", 0.85)
    wood, trim = mat("gr_wood", "#8a5a33", 0.55), mat("gr_trim", "#ffffff", 0.5)
    sky = emit_mat("gr_sky", "#2b3a78" if dark else "#bfe6ff", 0.5 if dark else 1.7)

    def wall_group(name, c, size, p, n, extra=None):
        B = Batch(name)
        B.box((c[0], c[1], H / 2), (size[0], size[1], H), wall)
        along_x = size[0] > size[1]
        n_s = int(max(size) // 2.4)
        for i in range(n_s):                                      # striped wallpaper
            o = -max(size) / 2 + (i + 0.5) * max(size) / n_s
            if along_x:
                B.box((c[0] + o, c[1], H / 2 + 1.6), (1.1, size[1] + 0.03, H - 3.2), stripe)
            else:
                B.box((c[0], c[1] + o, H / 2 + 1.6), (size[0] + 0.03, 1.1, H - 3.2), stripe)
        B.box((c[0], c[1], 1.6), (size[0] + 0.06, size[1] + 0.06, 3.2), wood)
        B.box((c[0], c[1], 3.3), (size[0] + 0.14, size[1] + 0.14, 0.25), trim)
        if extra:
            extra(B)
        objs = B.build()
        if name == "gr_back":
            objs.append(K.text("BASEMENT", (9.0, Y0 + 0.28, 9.0), 0.85, "#5a2a12", rot=FACE))
        cutaway(objs, p, n)

    def back(B):
        for x in (-9.5,):                                           # window with curtains
            B.box((x, Y0 + 0.2, 7.2), (6.2, 0.3, 5.4), trim)
            B.box((x, Y0 + 0.36, 7.2), (5.5, 0.1, 4.7), sky)
            B.box((x, Y0 + 0.45, 7.2), (0.22, 0.12, 4.7), trim)
            B.box((x, Y0 + 0.45, 7.2), (5.5, 0.12, 0.22), trim)
            for sx in (-1, 1):
                B.box((x + sx * 3.2, Y0 + 0.55, 7.0), (1.3, 0.35, 6.6), mat("gr_curtain", "#ff8fab", 0.8))
        for (x, z, w, h, c) in ((0.0, 8.6, 2.6, 3.0, "#ffd166"), (3.4, 7.6, 1.9, 2.2, "#8ecbff"), (-3.4, 7.6, 1.9, 2.2, "#c9a7ff")):
            B.box((x, Y0 + 0.2, z), (w + 0.5, 0.25, h + 0.5), wood)    # family pictures: little block people
            B.box((x, Y0 + 0.36, z), (w, 0.1, h), mat("gr_pic" + c[1:], c, 0.6))
            B.box((x, Y0 + 0.44, z - h * 0.22), (w * 0.42, 0.08, h * 0.4), mat("gr_blouse", "#ffffff", 0.7))
            B.box((x, Y0 + 0.46, z + h * 0.12), (w * 0.26, 0.08, h * 0.24), mat("gr_skin", "#ffd7b5", 0.7))
            B.box((x, Y0 + 0.48, z + h * 0.27), (w * 0.34, 0.08, h * 0.12), mat("gr_hair", "#c9ccd3", 0.7))
        B.box((9.0, Y0 + 0.15, 3.9), (4.8, 0.3, 7.8), trim)            # basement door
        B.box((9.0, Y0 + 0.3, 3.7), (4.0, 0.3, 7.4), mat("gr_bdoor", "#5a3a22", 0.6))
        for (dx, z) in ((-0.95, 5.3), (0.95, 5.3), (-0.95, 1.95), (0.95, 1.95)):
            B.box((9.0 + dx, Y0 + 0.47, z), (1.35, 0.1, 2.7), mat("gr_bdoor2", "#452a17", 0.6))
        B.box((10.6, Y0 + 0.6, 3.5), (0.35, 0.35, 0.35), mat("gr_knob", "#d4a017", 0.25))
        B.box((9.0, Y0 + 0.2, 9.0), (5.4, 0.16, 1.2), mat("gr_sign", "#ffe9b8", 0.7))

    def left(B):                                                     # fireplace
        B.box((X0 + 1.0, 0.0, 3.0), (2.0, 7.0, 6.0), mat("gr_brick", "#c8705a", 0.85))
        B.box((X0 + 2.0, 0.0, 1.9), (0.12, 3.6, 3.2), mat("gr_soot", "#1d1512", 0.9))
        B.box((X0 + 2.1, 0.0, 0.9), (0.2, 2.2, 1.2), emit_mat("gr_fire", "#ff8a2b", 0.6 if dark else 3.0))
        B.box((X0 + 1.2, 0.0, 6.2), (2.8, 7.8, 0.4), wood)
        B.box((X0 + 1.2, -2.0, 7.0), (0.6, 0.9, 1.2), mat("gr_clock", "#f5c542", 0.4))

    wall_group("gr_back", (0, Y0 - 0.25), (X1 - X0, 0.5), (0, Y0, 0), (0, 1, 0), back)
    wall_group("gr_front", (0, Y1 + 0.25), (X1 - X0, 0.5), (0, Y1, 0), (0, -1, 0))
    wall_group("gr_left", (X0 - 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X0 + 2.3, 0, 0), (1, 0, 0), left)
    wall_group("gr_right", (X1 + 0.25, (Y0 + Y1) / 2), (0.5, Y1 - Y0), (X1, 0, 0), (-1, 0, 0))
    T = Batch("gr_table")
    T.box((0, -4.3, 2.6), (3.4, 2.8, 0.3), wood)
    T.box((0, -4.3, 2.77), (2.4, 1.8, 0.03), mat("gr_doily", "#ffffff", 0.9))
    for x in (-1.4, 1.4):
        for y in (-5.4, -3.2):
            T.box((x, y, 1.22), (0.3, 0.3, 2.45), wood)
    T.build()
    R = Batch("gr_rug")
    R.cone((0, 2.5, 0.0), 7.2, 7.2, 0.05, mat("gr_rug1", "#ff8fab", 0.95), sides=36)
    R.cone((0, 2.5, 0.0), 5.4, 5.4, 0.07, mat("gr_rug2", "#ffe3ec", 0.95), sides=36)
    R.cone((0, 2.5, 0.0), 3.2, 3.2, 0.09, mat("gr_rug3", "#ffb84d", 0.95), sides=36)
    R.build(shadows=False)
    sofa, cush = mat("gr_sofa", "#7c6cf0", 0.8), mat("gr_cush", "#ffd166", 0.8)
    C = Batch("gr_sofa")
    C.box((-9.5, -7.2, 1.0), (8.4, 3.6, 1.6), sofa)
    C.box((-9.5, -8.7, 2.6), (8.4, 1.0, 3.0), sofa)
    for sx in (-1, 1):
        C.box((-9.5 + sx * 4.4, -7.2, 1.6), (1.0, 3.8, 2.6), sofa)
        C.box((-9.5 + sx * 2.6, -7.8, 2.5), (1.6, 0.6, 1.5), cush)
    S.occluder(C.build())
    D = Batch("gr_lamp")
    D.cone((4.9, -8.2, 0.0), 0.9, 0.9, 0.2, wood, sides=14)
    D.box((4.9, -8.2, 3.0), (0.2, 0.2, 5.8), wood)
    D.cone((4.9, -8.2, 5.6), 1.4, 0.8, 1.6, emit_mat("gr_shade", "#ffdf9e", 0.5 if dark else 1.6), sides=16)
    D.build()
    A = Batch("gr_ceiling")
    A.box((0, 0, H + 0.2), (X1 - X0 + 60, Y1 - Y0 + 60, 0.4), mat("gr_ceil", "#fff8ec", 0.8))
    cutaway(A.build(shadows=False), (0, 0, H), (0, 0, -1))
    K.area_light((0, 1.0, H - 0.5), (10.0, 10.0), 1250.0 * L, "#fff0dc" if not dark else "#8ea4ff", shadow=True, square=True)
    K.area_light((-9.5, Y0 + 1.0, 7.2), (5.5, 4.7), 380.0 * (0.5 if dark else 1.0), "#d9efff" if not dark else "#7d97ff",
                 shadow=False, rot=(math.radians(90), 0, 0))
    S.point((4.9, -7.2, 6.4), "#ffcf8a", 160.0 * max(L, 0.45), 0.5)
