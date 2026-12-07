"""Write tree_anims.json: the idle clip for the apple tree (spec: animate_bones.py).

    python examples/apple_tree/make_anims.py

    tree_idle  8.0 s loop  a soft breeze. One gust signal (three sines whose periods divide the
                           loop, so it closes without a hitch) drives the whole tree; every level
                           follows it a little later and a little more:
                             trunk     bends under 1 deg (soft skin: the foot stays put)
                             branches  1.6 deg, 0.35 rad behind the trunk, each with its own wobble
                             leaves    2.4 deg, 0.8 rad behind, plus a quick rustle and a slow
                                       0.8 % breathing scale, every clump on its own phase
                             apples    swing on their stems like pendulums, 1.3 rad behind their
                                       clump, up to about 7 deg
"""

import json
import math
import os
import random

FPS = 30
END = 240                 # 8 s
STEP = 8
W = 2 * math.pi / END
WIND = (0.85, 0.53)       # wind direction in the ground plane (mostly +X, a little +Y)

BRANCHES = ["n", "e", "s", "w", "up"]
CLUMPS = [f"low{k}" for k in range(6)] + [f"mid{k}" for k in range(3)] + ["top"]
APPLES = 16


def r3(v):
    return [round(x, 4) for x in v]


def gust(t):
    """Gust strength at frame t, about -1..1."""
    a = W * t
    return (0.6 * math.sin(a) + 0.3 * math.sin(2 * a + 1.3) + 0.15 * math.sin(3 * a + 0.4)) / 1.05


def lean(deg, t, lag, cross=0.0, cross_ph=0.0):
    """Rotation that leans the part downwind by `deg` * gust; `cross` adds a side-to-side sway."""
    g = gust(t - lag / W) * deg
    c = cross * math.sin(2 * W * t + cross_ph)
    # wind along +X leans the top toward +X = rotation about +Y; along +Y = rotation about -X
    return [-WIND[1] * g + WIND[0] * c, WIND[0] * g + WIND[1] * c, 0.0]


def add(v, w):
    return [a + b for a, b in zip(v, w)]


def idle():
    rnd = random.Random(11)
    keys = {"apple_tree_trunk": [], **{f"apple_tree_branch_{b}": [] for b in BRANCHES},
            **{f"apple_tree_leaves_{c}": [] for c in CLUMPS},
            **{f"apple_tree_apple_{i:02d}": [] for i in range(APPLES)}}
    br_ph = {b: rnd.uniform(0, 6.28) for b in BRANCHES}
    cl_ph = {c: (rnd.uniform(0, 6.28), rnd.uniform(0, 6.28), rnd.uniform(0, 6.28)) for c in CLUMPS}
    ap_ph = [(rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.2)) for _ in range(APPLES)]
    for f in range(0, END, STEP):
        keys["apple_tree_trunk"].append([f, {"rot": r3(lean(0.9, f, 0.0, 0.25, 0.5))}])
        for b in BRANCHES:
            keys[f"apple_tree_branch_{b}"].append([f, {"rot": r3(lean(1.6, f, 0.35, 0.6, br_ph[b]))}])
        for c in CLUMPS:
            p1, p2, p3 = cl_ph[c]
            rustle = [1.1 * math.sin(3 * W * f + p1) + 0.5 * math.sin(5 * W * f + p2),
                      1.0 * math.sin(3 * W * f + p2) + 0.5 * math.sin(6 * W * f + p1), 0.0]
            s = 0.008 * math.sin(2 * W * f + p3)
            keys[f"apple_tree_leaves_{c}"].append([f, {"rot": r3(add(lean(2.4, f, 0.8), rustle)),
                                                        "scale": r3([1 + s, 1 + s, 1 - s])}])
        for i, (ph, amp) in enumerate(ap_ph):
            swing = [amp * 2.0 * math.sin(4 * W * f + ph), amp * 1.6 * math.sin(3 * W * f + ph + 1.1), 0.0]
            keys[f"apple_tree_apple_{i:02d}"].append([f, {"rot": r3(add(lean(5.0 * amp, f, 1.3), swing))}])
    return {"end": END, "interp": "BEZIER", "cycle": True, "keys": keys}


def main():
    spec = {"fps": FPS, "clips": {"tree_idle": idle()}}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tree_anims.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=1)
    print(f"wrote: {path}")


if __name__ == "__main__":
    main()
