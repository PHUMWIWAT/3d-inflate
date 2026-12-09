"""Write lantern_anims.json: the lantern's breeze sway (spec: skills/3d-inflate/scripts/blender/animate_bones.py).

    python examples/lantern_post/make_anims.py

    lantern_sway  8.0 s loop  the lantern swings on its hook in a light breeze: a slow main swing
                              across the arm (about X, up to ~6 deg) with two faster, smaller wobbles
                              on top, and a smaller swing along the arm (about Y) on its own rhythm,
                              so the path never looks like a clean pendulum. Every wave has a whole
                              number of cycles in 8 s, so the loop has no seam. A slight twist about Z
                              follows the swing, as a lantern on a chain does.
"""

import json
import math
import os

FPS = 30
END = 240        # 8 s
STEP = 4         # a key every 4 frames; LINEAR between them is smooth at this swing size


def wave(t, parts):
    return sum(a * math.sin(2 * math.pi * n * t + ph) for a, n, ph in parts)


def sway():
    keys = []
    for f in range(0, END + 1, STEP):
        t = f / END
        rx = wave(t, ((4.2, 1, 0.0), (1.4, 3, 0.8), (0.6, 5, 2.1)))   # across the arm
        ry = wave(t, ((2.0, 2, 1.3), (0.8, 3, 0.4)))                  # along the arm
        rz = wave(t, ((3.0, 1, 1.9),))                                 # slow twist on the chain
        keys.append([f, {"rot": [round(rx, 3), round(ry, 3), round(rz, 3)]}])
    return {"end": END, "interp": "LINEAR", "keys": {"lantern_post_lantern": keys}}


def main():
    spec = {"fps": FPS, "clips": {"lantern_sway": sway()}}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lantern_anims.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=1)
    print(f"wrote: {path}")


if __name__ == "__main__":
    main()
