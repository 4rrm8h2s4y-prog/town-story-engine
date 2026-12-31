"""Hill beast + kingdom check: one still per mode / look (LOOK=golden|moon|rage)."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera")]
import anim, shots as C  # noqa


def build():
    modes = ["shut", "roar", "yawn", "sleep", "peek", "shut"]
    S = anim.Scene("hill", duration=6 / 12, set_name="kingdom")
    S.look = os.environ.get("LOOK", "golden")
    leo = S.actor("leo", avatar="red", x=3.0, y=0.0, yaw=0)
    leo.face(0, "yawn")
    fr = dict(pos=(0, -13, 0), size=(16, 8, 24), yaw=0)
    for i, m in enumerate(modes):
        S.props.append(dict(kind="turkey", pos=(0, -13, 0), yaw=0, scale=3.0, style="hillbeast:" + m, star=True,
                            path=[(0, 0, -13, 0, 0.0, 0.0), (1, 0, -13, 0, 0.0, 0.0)],
                            vis=[[0, i == 0]] + ([[i / 12 - 0.01, True]] if i else []) + [[(i + 1) / 12 - 0.01, False]]))
        if i == 5:
            C.shot(S, i / 12, leo, size="medium", height="ground", az=0, move="hold")
        else:
            C.shot(S, i / 12, fr, size="wide", height="chest", az=(10, -20, 0, 15, -15)[i], move="hold")
    return S
