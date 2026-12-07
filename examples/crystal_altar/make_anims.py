"""Write altar_anims.json: one looping clip for the crystal altar (spec: animate_bones.py).

    python examples/crystal_altar/make_anims.py

    altar_spin  8.0 s loop  the rune ring turns once counter-clockwise; the crystal turns twice
                            the other way and bobs up and down twice. LINEAR keys every 10 frames
                            (30 deg of ring, 60 deg of crystal), so the spin speed stays even and
                            the last frame meets the first without a hitch.
"""

import json
import math
import os

FPS = 30
END = 240                 # 8 s
STEP = 10
BOB = 0.035               # crystal bob height in metres


def r3(v):
    return [round(x, 4) for x in v]


def spin():
    ring, crystal = [], []
    for f in range(0, END + 1, STEP):
        t = f / END
        ring.append([f, {"rot": r3([0, 0, 360 * t])}])
        crystal.append([f, {"rot": r3([0, 0, -720 * t]),
                            "loc": r3([0, 0, BOB * math.sin(2 * math.pi * 2 * t)])}])
    return {"end": END, "interp": "LINEAR",
            "keys": {"crystal_altar_ring": ring, "crystal_altar_crystal": crystal}}


def main():
    spec = {"fps": FPS, "clips": {"altar_spin": spin()}}
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "altar_anims.json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=1)
    print(f"wrote: {path}")


if __name__ == "__main__":
    main()
