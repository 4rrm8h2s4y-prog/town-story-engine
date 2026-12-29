"""basement_hall: a dark, narrow hallway that ends at the basement door (saved set; metadata in basement_hall.json).

The doorway is at (0, -12); put the door itself there as a prop so it can shake: {"prop": "basement_door",
"pos": [0, -11.9, 0]}. A cold light glows under the door. Use the look "spooky" (the default here).
"""
import math

import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane, cutaway, _noise_mat


def build(rng, lk):
    X, Y0, Y1, H = 5.0, -12.0, 14.0, 10.5
    plane("bh_floor", -X, Y0, X, Y1 + 20, 0.0, _noise_mat("bh_planks", "#5d4030", "#4a3225", scale=6.0, rough=0.45, bump=0.1, detail=2))
    wall, wood, trim = mat("bh_wall", "#7d9a96", 0.9), mat("bh_wood", "#4d3423", 0.6), mat("bh_trim", "#8c8375", 0.6)
    B = Batch("bh_back")
    for sx in (-1, 1):
        B.box((sx * 3.7, Y0 - 0.2, H / 2), (2.7, 0.4, H), wall)
        B.box((sx * 2.25, Y0 + 0.05, 3.85), (0.5, 0.4, 7.7), trim)
    B.box((0, Y0 - 0.2, 9.1), (4.8, 0.4, 2.9), wall)
    B.box((0, Y0 + 0.05, 7.75), (5.0, 0.4, 0.5), trim)
    B.box((0, Y0 - 2.5, 4.0), (6.0, 0.2, 8.0), mat("bh_black", "#020203", 1.0))
    B.box((0, Y0 + 0.45, 0.04), (3.9, 0.22, 0.08), emit_mat("bh_glow", "#7dffb0", 5.0))       # light under the door
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    for sx in (-1, 1):
        W = Batch("bh_side%d" % sx)
        W.box((sx * (X + 0.2), (Y0 + Y1) / 2, H / 2), (0.4, Y1 - Y0, H), wall)
        W.box((sx * (X + 0.15), (Y0 + Y1) / 2, 1.5), (0.4, Y1 - Y0, 3.0), wood)
        W.box((sx * (X + 0.1), (Y0 + Y1) / 2, 3.1), (0.5, Y1 - Y0, 0.2), trim)
        for i, y in enumerate((-8.0, -3.0, 2.0)):                                          # crooked old pictures
            W.box((sx * (X - 0.05), y, 6.2 + 0.3 * (i % 2)), (0.15, 2.0, 2.6), wood)
            W.box((sx * (X - 0.14), y, 6.2 + 0.3 * (i % 2)), (0.05, 1.5, 2.1), mat("bh_pic", "#b9a88a", 0.8))
            W.box((sx * (X - 0.18), y, 5.8 + 0.3 * (i % 2)), (0.04, 0.8, 0.9), mat("bh_pic2", "#2c2a33", 0.8))
        cutaway(W.build(), (sx * X, 0, 0), (-sx, 0, 0))
    C = Batch("bh_ceiling")
    C.box((0, (Y0 + Y1) / 2, H + 0.2), (2 * X + 1, Y1 - Y0, 0.4), mat("bh_ceil", "#4c5560", 0.9))
    cutaway(C.build(), (0, 0, H), (0, 0, -1))
    R = Batch("bh_rug")
    R.box((0, 0.0, 0.03), (3.4, 20.0, 0.05), mat("bh_rug", "#6b2737", 0.95))
    R.build(shadows=False)
    K.area_light((0, 3.0, H - 0.4), (3.0, 3.0), 480.0, "#9fb2ff", shadow=True, square=True)     # moonlight on the face
    K.area_light((0, -7.0, H - 0.4), (3.0, 3.0), 420.0, "#93b0ff", shadow=True, square=True)
    K.area_light((0, Y0 + 0.6, 0.12), (3.6, 0.3), 45.0, "#7dffb0", shadow=False, rot=(math.radians(200), 0, 0))
    S.point((0, 7.0, 5.0), "#a9b8ff", 170.0, 1.0)
