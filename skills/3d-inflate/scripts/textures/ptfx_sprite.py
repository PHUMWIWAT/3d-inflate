"""Particle sprite textures for Cfx Catalyst: a sprite sheet from animation frames, or a simple
procedural starter sprite, written as PNG + BC3 (DXT5, with alpha) DDS ready for Catalyst's
Textures tab (Import .dds). Plain Python 3.8+ with numpy and Pillow; no Blender needed.

    # sprite sheet from frames (sorted by name), 4 columns, 128 px cells
    python scripts/textures/ptfx_sprite.py --frames out/smoke_frames --cols 4 --cell 128 \
        --name myfx_smoke_sheet --out out/ptfx_tex

    # procedural sprite: soft (round glow), spark (streak), ring (shockwave), smoke (noisy puff)
    python scripts/textures/ptfx_sprite.py --procedural smoke --size 256 --name myfx_smoke --out out/ptfx_tex

Writes <out>/<name>.png, <out>/<name>.dds and <out>/<name>.json. For a sheet the JSON (and the
printed summary) holds the Catalyst settings for an animated Draw Sprite (docs/15, Clip regions):
Create Clip Regions with the same rows and columns, then on ParticleDrawSprite set Texture Frame min 0,
Texture Frame max = Last Frame = frames - 1, Enable Texture Animation and Match Remaining Life on.
Note: clip regions live in the game-wide ptxclipregions.dat, not in the .ypt (see docs/15).

Sprites are white or tinted by --color and get their shape from alpha, so the Color behavior in
Catalyst can colour them freely. For an Add-blended sprite (fire, sparks, glow) --additive bakes
alpha into the colour on a black background, which is what Add blending shows.

Exit code: 0 = written, 2 = error.
"""

import argparse
import json
import math
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "export"))
from dds import write_bc3_dds  # noqa: E402

KINDS = ("soft", "spark", "ring", "smoke")


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(2)


def pow2(x):
    p = 4
    while p < x:
        p *= 2
    return p


def pow2_count(x):
    p = 1
    while p < x:
        p *= 2
    return p


def parse_colour(text):
    text = text.strip()
    if text.startswith("#") and len(text) == 7:
        return [int(text[i:i + 2], 16) for i in (1, 3, 5)]
    v = [float(x) for x in text.split(",")]
    if len(v) != 3:
        raise ValueError(text)
    return [int(round(255 * min(max(c, 0.0), 1.0))) for c in v]


def value_noise(size, cells, rng):
    """Smooth noise in 0..1: white noise blurred with a Gaussian (FFT), feature size ~ size / cells.
    No lattice, so no square blocks."""
    white = rng.random((size, size))
    k = np.fft.fftfreq(size)
    sigma = size / cells / 2.5
    g = np.exp(-2 * (np.pi * sigma) ** 2 * (k[:, None] ** 2 + k[None, :] ** 2))
    n = np.real(np.fft.ifft2(np.fft.fft2(white) * g))
    n -= n.min()
    return n / max(n.max(), 1e-9)


def procedural(kind, size, seed=1):
    """Alpha mask (size, size) float 0..1 for a starter sprite."""
    c = (np.arange(size) + 0.5) / size * 2 - 1
    y, x = np.meshgrid(c, c, indexing="ij")
    r = np.sqrt(x * x + y * y)
    if kind == "soft":
        a = np.clip(1 - r, 0, 1) ** 2
    elif kind == "spark":
        a = np.clip(1 - np.abs(x) / 0.12, 0, 1) * np.clip(1 - np.abs(y), 0, 1) ** 1.5
        a = np.maximum(a, np.clip(1 - r / 0.25, 0, 1) ** 2)
    elif kind == "ring":
        a = np.clip(1 - np.abs(r - 0.7) / 0.18, 0, 1) ** 2
    elif kind == "smoke":
        rng = np.random.default_rng(seed)
        n = 0.45 * value_noise(size, 4, rng) + 0.35 * value_noise(size, 9, rng) + 0.2 * value_noise(size, 20, rng)
        n = np.clip((n - n.mean()) / (n.std() * 3) + 0.5, 0, 1)   # spread the contrast: clumps and gaps
        # soft round falloff, wobbled by the noise so the edge is not a perfect circle
        edge = np.clip(1 - r / (0.7 + 0.3 * n), 0, 1) ** 1.3
        a = edge * n ** 1.4
        a = a / max(a.max(), 1e-6)
    else:
        raise ValueError(kind)
    return np.clip(a, 0, 1)


def to_rgba(alpha, colour, additive):
    h, w = alpha.shape
    rgba = np.empty((h, w, 4), np.uint8)
    col = np.array(colour, np.float32)
    if additive:
        rgba[..., :3] = np.round(col[None, None, :] * alpha[..., None]).astype(np.uint8)
        rgba[..., 3] = 255
    else:
        rgba[..., :3] = col.astype(np.uint8)
        rgba[..., 3] = np.round(alpha * 255).astype(np.uint8)
    return rgba


def load_frames(path):
    from PIL import Image
    if os.path.isdir(path):
        files = sorted(f for f in os.listdir(path) if f.lower().endswith((".png", ".tga", ".jpg", ".jpeg")))
        files = [os.path.join(path, f) for f in files]
    else:
        files = [path]
    if not files:
        fail(f"no image frames in {path}")
    return [Image.open(f).convert("RGBA") for f in files], files


def pack_sheet(frames, cols, cell, additive):
    from PIL import Image
    # the sheet must be a power of two on both sides without stretching the cells, so the grid is
    # power-of-two too (cells are); unused cells at the end stay transparent
    n = len(frames)
    cols = pow2_count(cols or math.ceil(math.sqrt(n)))
    rows = pow2_count(math.ceil(n / cols))
    cell = pow2(cell)
    sheet = np.zeros((rows * cell, cols * cell, 4), np.uint8)
    for k, im in enumerate(frames):
        im = im.resize((cell, cell), Image.LANCZOS)
        a = np.asarray(im)
        if additive:
            a = a.copy()
            a[..., :3] = np.round(a[..., :3] * (a[..., 3:4] / 255.0)).astype(np.uint8)
            a[..., 3] = 255
        r, c = divmod(k, cols)
        sheet[r * cell:(r + 1) * cell, c * cell:(c + 1) * cell] = a
    return sheet, rows, cols, cell


def main():
    p = argparse.ArgumentParser(prog="ptfx_sprite.py")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--frames", help="folder of frame images (sorted by name) or one image")
    src.add_argument("--procedural", choices=KINDS, help="generate a starter sprite")
    p.add_argument("--name", required=True, help="texture name (a-z, 0-9, _), also the file name")
    p.add_argument("--out", required=True, help="output folder")
    p.add_argument("--cols", type=int, default=0,
                   help="sheet columns (default: ceil(sqrt(frames))), rounded up to a power of 2 like the rows")
    p.add_argument("--cell", type=int, default=128, help="frame cell size in px, rounded up to a power of 2")
    p.add_argument("--size", type=int, default=128, help="procedural sprite size in px (power of 2)")
    p.add_argument("--color", default="#ffffff", help="procedural colour, #rrggbb or r,g,b 0-1 (default white)")
    p.add_argument("--seed", type=int, default=1, help="procedural noise seed (smoke)")
    p.add_argument("--additive", action="store_true",
                   help="bake alpha into colour on black (for Add blend mode: fire, sparks, glow)")
    a = p.parse_args()
    if not re.fullmatch(r"[a-z0-9_]{1,63}", a.name):
        fail("--name must be 1-63 characters of a-z, 0-9 and _ (lowercase)")
    try:
        colour = parse_colour(a.color)
    except ValueError:
        fail(f"--color: expected #rrggbb or r,g,b, got '{a.color}'")
    os.makedirs(a.out, exist_ok=True)

    info = {"name": a.name, "format": "BC3", "additive": a.additive}
    if a.procedural:
        size = pow2(a.size)
        rgba = to_rgba(procedural(a.procedural, size, a.seed), colour, a.additive)
        info.update(kind=a.procedural, width=size, height=size)
    else:
        frames, files = load_frames(a.frames)
        rgba, rows, cols, cell = pack_sheet(frames, a.cols, a.cell, a.additive)
        n = len(frames)
        info.update(kind="sheet", frames=n, rows=rows, cols=cols, cell=cell,
                    width=rgba.shape[1], height=rgba.shape[0],
                    catalyst={"clip_regions_rows": rows, "clip_regions_columns": cols,
                              "texture_frame_min": 0, "texture_frame_max": n - 1, "last_frame": n - 1,
                              "enable_texture_animation": True, "match_remaining_life": True})
        if n < rows * cols:
            info["note"] = f"{rows * cols - n} empty cell(s) at the end; frames stop at {n - 1}"

    from PIL import Image
    png = os.path.join(a.out, a.name + ".png")
    dds = os.path.join(a.out, a.name + ".dds")
    Image.fromarray(rgba, "RGBA").save(png)
    w, h, mips = write_bc3_dds(dds, rgba)
    info.update(dds=os.path.basename(dds), png=os.path.basename(png), mips=mips, width=w, height=h)
    with open(os.path.join(a.out, a.name + ".json"), "w", encoding="utf-8") as f:
        json.dump(info, f, indent=2)
    print(f"wrote {dds} ({w}x{h}, BC3, {mips} mips)")
    if "catalyst" in info:
        c = info["catalyst"]
        print(f"Catalyst: Create Clip Regions {c['clip_regions_rows']} rows x {c['clip_regions_columns']} columns; "
              f"ParticleDrawSprite Texture Frame min 0, max {c['texture_frame_max']}, "
              f"Last Frame {c['last_frame']}, Enable Texture Animation, Match Remaining Life")


if __name__ == "__main__":
    main()
