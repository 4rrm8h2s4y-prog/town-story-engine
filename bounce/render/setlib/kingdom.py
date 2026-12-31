"""kingdom: a storybook walled town (saved set; metadata in kingdom.json). Built 2026-12-31 for the monster stories.

Actors on a cobbled plaza around the origin. Behind them (-y): a stone town wall (15 studs tall, y -26..-23) with towers
and blue roofs, a castle on a hill beyond it, cottages left and right. A giant can rise behind the wall at y -31 and stand
on the plaza at y -14. The camera side (+y) stays clear. Looks: golden (default), moon, rage.
"""
import math

import maze_kit as M
import sets as S
import sets_school as K
from sets import Batch, mat, emit_mat, plane


def tower(B, x, y, r, h, stone, trim, roof, win, flag):
    B.cone((x, y, 0), r * 1.12, r, h, stone, 14)
    B.cone((x, y, h), r * 1.25, r * 1.25, 1.4, trim, 14)
    for i in range(8):
        a = i * math.pi / 4
        B.box((x + math.cos(a) * r * 1.12, y + math.sin(a) * r * 1.12, h + 1.9), (1.0, 1.0, 1.1), trim, math.degrees(a))
    B.cone((x, y, h + 1.4), r * 1.18, 0.0, r * 2.6, roof, 14)
    B.box((x, y, h + 1.4 + r * 2.6), (0.2, 0.2, 3.0), trim)
    B.box((x + 1.1, y, h + 2.3 + r * 2.6), (2.0, 0.12, 1.1), flag)
    for z in (h * 0.45, h * 0.78):
        B.box((x, y + r * 1.03, z), (1.1, 0.5, 2.0), win)


def build(rng, lk):
    dark = lk.get("name") in ("moon", "rage", "night")
    plane("kd_grass", -700, -700, 700, 700, 0.0, S.grass_mat("kd_lawn"))
    try:
        cob = S._noise_mat("kd_cobble", "#bda588", "#d2bd9c", scale=9.0, rough=0.95, speck="#94806a", bump=0.25)
    except Exception:
        cob = mat("kd_cobble", "#bfa98c", 0.9)
    G = Batch("kd_ground")
    G.box((0, -4.0, 0.04), (58, 38, 0.08), cob)
    G.box((0, 50.0, 0.035), (12, 72, 0.07), cob)
    G.cone((0, -3.0, 0.07), 9.6, 9.6, 0.04, mat("kd_ring", "#8f7c68", 0.9), 40)
    G.cone((0, -3.0, 0.09), 8.9, 8.9, 0.04, cob, 40)
    G.build(shadows=False)
    stone = S._brick_mat("kd_stone", "#d9c3a0", "#e6d3b2", "#b09a7c", scale=0.3)
    trim, roof = mat("kd_trim", "#f1e2c4", 0.8), mat("kd_roof", "#2f6fb0", 0.6)
    roof2 = mat("kd_roof2", "#e0703a", 0.7)
    win = emit_mat("kd_win", "#ffd98a", 3.0 if dark else 0.7)
    flag = mat("kd_flag", "#f7c531", 0.7)
    W = Batch("kd_wall")
    W.box((0, -24.5, 7.0), (190, 3.0, 14.0), stone)
    W.box((0, -24.5, 14.3), (190, 3.8, 0.7), trim)
    for i in range(-31, 32):
        W.box((i * 3.0, -23.2, 15.3), (1.6, 0.9, 1.6), trim)
    W.box((0, -22.8, 4.5), (9.0, 0.6, 9.0), mat("kd_gate", "#7a4c2a", 0.8))          # the big town gate
    for z in (2.0, 6.5):
        W.box((0, -22.45, z), (9.0, 0.25, 0.6), mat("kd_iron", "#3a3f47", 0.5))
    for x in (-52, -27, 27, 52):
        tower(W, x, -25.0, 4.2, 20.0, stone, trim, roof, win, flag)
    # castle on the hill
    W.cone((-6, -120, -2), 80, 42, 18, mat("kd_hill", "#5fae48", 0.95), 24)
    W.box((-6, -118, 30), (40, 18, 30), stone)
    for (x, y, r, h) in ((-28, -112, 6, 52), (16, -112, 6, 48), (-6, -124, 8, 70), (-16, -108, 4, 40), (5, -108, 4, 44)):
        tower(W, x, y, r, h, stone, trim, roof, win, flag)
    W.build()
    # cottages with steep roofs
    H = Batch("kd_town")
    beam = mat("kd_beam", "#6b4428", 0.85)
    for (x, y, s, c) in ((-29, -10, 1.0, "#f3dfb6"), (30, -11, 1.05, "#efd0a8"), (-33, 9, 1.05, "#f6e6c6"), (34, 10, 1.0, "#f3d9b0")):
        w, d, h = 12 * s, 11 * s, 8.5 * s
        H.box((x, y, h / 2), (w, d, h), mat("kd_h" + c.strip("#"), c, 0.85))
        for k in range(6):
            H.box((x, y, h + 0.55 + k * 1.1), (w * (1.12 - k * 0.18), d * 1.1, 1.12), roof2 if x < 0 else roof)
        side = 1 if x < 0 else -1
        fx = x + side * (w / 2 + 0.08)
        for q in (-0.46, 0.0, 0.46):
            H.box((fx, y + q * d, h / 2), (0.25, 0.5, h), beam)
        H.box((fx, y, h * 0.62), (0.25, d, 0.5), beam)
        for q in (-0.25, 0.25):
            H.box((fx + side * 0.05, y + q * d, h * 0.8), (0.3, 1.9, 1.9), win)
        H.box((fx + side * 0.1, y - 0.24 * d, 2.0), (0.3, 2.0, 4.0), beam)
        H.box((x, y + d / 2 + 0.08, h * 0.6), (2.2, 0.3, 2.2), win)
    leaf, leaf2, trunk = mat("kd_leaf", "#f08a4b", 0.85), mat("kd_leaf2", "#f7b54a", 0.85), mat("kd_trunk", "#7a4f2c", 0.8)
    for (x, y, s) in ((-18, -18, 0.9), (18.5, -18.5, 1.0), (-21, 2, 0.8), (22, 1, 0.8), (-38, -17, 1.2), (39, -18, 1.1)):
        K._round_tree(H, x, y, s, leaf if rng.random() < 0.5 else leaf2, trunk, rng)
    pole, bulb = mat("kd_pole", "#3a3f47", 0.5), emit_mat("kd_bulb", "#ffd98a", 7.0 if dark else 1.2)
    for (x, y) in ((-14.5, -15), (14.5, -15), (-16, 6), (16, 6)):
        H.box((x, y, 3.6), (0.35, 0.35, 7.2), pole)
        H.box((x, y, 7.5), (1.1, 1.1, 1.3), bulb)
        H.box((x, y, 8.3), (1.4, 1.4, 0.3), pole)
    H.build()
    if lk.get("name") == "moon":
        MM = Batch("kd_moon")
        MM.cone((70, -330, 150), 1, 1, 1, emit_mat("kd_moon_m", "#fff6d8", 1.6), 6)
        MM.build(shadows=False)
        import bpy
        bpy.ops.mesh.primitive_uv_sphere_add(radius=26, location=(62, -330, 140), segments=32, ring_count=16)
        o = bpy.context.active_object
        o.data.materials.append(emit_mat("kd_moon_s", "#fff3cf", 1.5))
        o.visible_shadow = False
    if dark:
        M.fill_lights([(-7, 12, 9, 420), (7, 12, 9, 420)], color=(0.8, 0.85, 1.0) if lk["name"] == "moon" else (1.0, 0.6, 0.5))
