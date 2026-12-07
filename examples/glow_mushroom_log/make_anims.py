"""Write mushroom_anims.json: the clips for the glowing mushroom log (spec: animate_bones.py).

    python examples/glow_mushroom_log/make_anims.py

The motion is soft on purpose: stems bend (rig_parts.py --soft), caps follow a little late
(overlapping action) and everything squashes and stretches with "scale" keys.

    mushroom_idle  4.0 s loop  slow sway + breathing; every mushroom has its own phase and speed
    mushroom_boop  1.6 s       a poke: squash, stretch, then a springy wobble that ripples out
                               from the big mushroom to the small ones
    mushroom_wake  1.2 s       pop up from tiny, overshoot and settle (spawn / grow)
"""

import json
import math
import os

FPS = 30
# name: (sway degrees, phase, delay frames in boop/wake)
MUSH = {"big": (4.0, 0.0, 0), "left": (6.0, 2.1, 4), "top": (3.5, 4.0, 3),
        "tiny": (5.0, 1.0, 6), "right": (6.5, 5.2, 5)}


def r3(v):
    return [round(x, 4) for x in v]


def stem(k):
    return f"mushroom_log_stem_{k}"


def cap(k):
    return f"mushroom_log_cap_{k}"


def idle():
    end, step = 120, 10
    w = 2 * math.pi / end
    keys = {}
    for k, (amp, ph, _d) in MUSH.items():
        ks, kc = [], []
        for f in range(0, end, step):
            a = w * f + ph
            breath = math.sin(2 * a + 0.7)
            ks.append([f, {"rot": r3([amp * math.sin(a), amp * 0.7 * math.cos(a + 0.4), 0]),
                           "scale": r3([1 - 0.015 * breath, 1 - 0.015 * breath, 1 + 0.03 * breath])}])
            lag = a - 0.9                                   # the cap trails the stem
            puff = math.sin(2 * a - 0.3)
            kc.append([f, {"rot": r3([-0.8 * amp * math.sin(lag), -0.6 * amp * math.cos(lag + 0.4), 0]),
                           "scale": r3([1 + 0.035 * puff, 1 + 0.035 * puff, 1 - 0.05 * puff])}])
        keys[stem(k)], keys[cap(k)] = ks, kc
    return {"end": end, "interp": "BEZIER", "cycle": True, "keys": keys}


def boop():
    end, step = 48, 2
    keys = {}
    for k, (amp, ph, delay) in MUSH.items():
        ks, kc = [], []
        side = 1 if ph < 3 else -1
        for f in range(0, end + 1, step):
            t = max(0, f - delay)
            env = math.exp(-t / 11.0)
            s = math.sin(2 * math.pi * t / 16) * env if f < end else 0.0
            c = math.sin(2 * math.pi * (t - 3) / 16) * env if f < end and t >= 3 else 0.0
            ks.append([f, {"rot": r3([side * 5 * c, 3 * c, 0]),
                           "scale": r3([1 + 0.10 * s, 1 + 0.10 * s, 1 - 0.20 * s])}])
            kc.append([f, {"rot": r3([-side * 10 * c, -6 * c, 0]),
                           "scale": r3([1 + 0.14 * c, 1 + 0.14 * c, 1 - 0.18 * c])}])
        keys[stem(k)], keys[cap(k)] = ks, kc
    return {"end": end, "interp": "BEZIER", "keys": keys}


def wake():
    end = 36
    keys = {}
    for k, (_a, _p, delay) in MUSH.items():
        d = delay * 1.5
        def at(x):
            return int(round(min(end, d + x)))
        keys[stem(k)] = [[0, {"scale": [0.05, 0.05, 0.05]}], [at(1), {"scale": [0.05, 0.05, 0.05]}],
                         [at(10), {"scale": [0.95, 0.95, 1.18]}], [at(16), {"scale": [1.06, 1.06, 0.93]}],
                         [at(22), {"scale": [0.98, 0.98, 1.02]}], [end, {"scale": [1, 1, 1]}]]
        keys[cap(k)] = [[0, {"scale": [0.3, 0.3, 0.3]}], [at(6), {"scale": [0.3, 0.3, 0.3]}],
                        [at(13), {"scale": [1.22, 1.22, 0.85]}], [at(19), {"scale": [0.92, 0.92, 1.08]}],
                        [at(25), {"scale": [1.03, 1.03, 0.98]}], [end, {"scale": [1, 1, 1]}]]
    for k in keys:                                          # drop duplicate frames (short delays)
        seen, out = set(), []
        for f, v in keys[k]:
            if f not in seen:
                seen.add(f)
                out.append([f, v])
        keys[k] = out
    return {"end": end, "interp": "BEZIER", "keys": keys}


def main():
    spec = {"fps": FPS, "clips": {"mushroom_idle": idle(), "mushroom_boop": boop(), "mushroom_wake": wake()}}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mushroom_anims.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=1)
    print(f"wrote: {path}")


if __name__ == "__main__":
    main()
