"""Write BC1 (DXT1) and BC3 (DXT5) DDS textures with a full mip chain. numpy only, so it runs in
plain Python and inside Blender.

    from dds import write_bc1_dds, write_bc3_dds
    write_bc1_dds("out/prop_diff.dds", rgb)    # rgb: (H, W, 3) uint8, top row first
    write_bc3_dds("out/smoke.dds", rgba)       # rgba: (H, W, 4) uint8, particle sprites

    python scripts/export/dds.py in.png out.dds           # BC1, needs Pillow for reading the PNG
    python scripts/export/dds.py --alpha in.png out.dds   # BC3 with alpha

BC1 has no alpha channel worth using here: inflate textures are opaque (the mesh follows the
silhouette), so DXT1 at 4 bits per pixel is the right format for GTA V props.
BC3 keeps a smooth alpha (8 levels per 4x4 block between its own min and max), which particle
sprites (smoke, sparks, glows) need; see scripts/textures/ptfx_sprite.py.
Sizes are rounded up to a power of two; mips go down to 4x4.
"""

import struct
import sys

import numpy as np


def _next_pow2(x):
    p = 4
    while p < x:
        p *= 2
    return p


def _resize_nearest_pow2(rgb):
    h, w = rgb.shape[:2]
    H, W = _next_pow2(h), _next_pow2(w)
    if (H, W) == (h, w):
        return rgb
    ys = (np.arange(H) * h / H).astype(int)
    xs = (np.arange(W) * w / W).astype(int)
    return rgb[ys][:, xs]


def _to565(c):
    c = np.clip(c, 0, 255)
    r = np.round(c[:, 0] * 31 / 255).astype(np.uint16)
    g = np.round(c[:, 1] * 63 / 255).astype(np.uint16)
    b = np.round(c[:, 2] * 31 / 255).astype(np.uint16)
    return (r << 11) | (g << 5) | b


def _from565(v):
    v = v.astype(np.uint32)
    r, g, b = (v >> 11) & 31, (v >> 5) & 63, v & 31
    return np.stack([(r << 3) | (r >> 2), (g << 2) | (g >> 4), (b << 3) | (b >> 2)], axis=1).astype(np.float32)


def bc1_encode(rgb):
    """(H, W, 3) uint8 with H, W multiples of 4 -> BC1 block bytes (row-major blocks)."""
    h, w = rgb.shape[:2]
    blocks = (rgb.reshape(h // 4, 4, w // 4, 4, 3).transpose(0, 2, 1, 3, 4)
              .reshape(-1, 16, 3).astype(np.float32))
    mean = blocks.mean(axis=1, keepdims=True)
    centred = blocks - mean
    cov = np.einsum("nki,nkj->nij", centred, centred)
    axis = np.ones((len(blocks), 3), np.float32)
    for _ in range(8):  # power iteration: main colour direction of each block
        axis = np.einsum("nij,nj->ni", cov, axis)
        axis /= np.linalg.norm(axis, axis=1, keepdims=True) + 1e-8
    proj = np.einsum("nki,ni->nk", centred, axis)
    hi = mean[:, 0] + axis * proj.max(axis=1, keepdims=True)
    lo = mean[:, 0] + axis * proj.min(axis=1, keepdims=True)
    c0, c1 = _to565(hi), _to565(lo)
    swap = c0 < c1
    c0, c1 = np.where(swap, c1, c0), np.where(swap, c0, c1)
    p0, p1 = _from565(c0), _from565(c1)
    palette = np.stack([p0, p1, (2 * p0 + p1) / 3, (p0 + 2 * p1) / 3], axis=1)        # (n, 4, 3)
    dist = ((blocks[:, :, None, :] - palette[:, None, :, :]) ** 2).sum(axis=3)       # (n, 16, 4)
    idx = dist.argmin(axis=2).astype(np.uint32)
    idx[c0 == c1] = 0  # equal endpoints would switch BC1 to 3-colour mode
    bits = (idx << (2 * np.arange(16, dtype=np.uint32))).sum(axis=1).astype(np.uint32)
    out = np.empty(len(blocks), dtype=[("c0", "<u2"), ("c1", "<u2"), ("bits", "<u4")])
    out["c0"], out["c1"], out["bits"] = c0, c1, bits
    return out.tobytes()


def bc3_alpha_encode(alpha):
    """(H, W) uint8 with H, W multiples of 4 -> BC3/BC4 alpha blocks (8 bytes each, 8-value mode)."""
    h, w = alpha.shape
    blocks = alpha.reshape(h // 4, 4, w // 4, 4).transpose(0, 2, 1, 3).reshape(-1, 16).astype(np.int32)
    a0, a1 = blocks.max(axis=1), blocks.min(axis=1)
    # a0 > a1 selects the 8-value mode; a flat block (a0 == a1) just uses index 0 everywhere
    weights = np.array([7, 0, 6, 5, 4, 3, 2, 1], np.int32)       # weight of a0 for palette index 0..7
    palette = (weights[None, :] * a0[:, None] + (7 - weights[None, :]) * a1[:, None] + 3) // 7
    idx = np.abs(blocks[:, :, None] - palette[:, None, :]).argmin(axis=2).astype(np.uint64)
    idx[a0 == a1] = 0
    bits = (idx << (3 * np.arange(16, dtype=np.uint64))).sum(axis=1).astype(np.uint64)
    out = np.zeros((len(blocks), 8), np.uint8)
    out[:, 0], out[:, 1] = a0, a1
    for b in range(6):
        out[:, 2 + b] = (bits >> np.uint64(8 * b)) & np.uint64(0xFF)
    return out


def bc3_encode(rgba):
    """(H, W, 4) uint8 -> BC3 (DXT5) block bytes: an alpha block then a BC1 colour block per 4x4."""
    alpha = bc3_alpha_encode(rgba[..., 3])
    colour = np.frombuffer(bc1_encode(np.ascontiguousarray(rgba[..., :3])), np.uint8).reshape(-1, 8)
    return np.concatenate([alpha, colour], axis=1).tobytes()


def _mips(img):
    levels = [img]
    while min(levels[-1].shape[:2]) > 4:
        m = levels[-1].astype(np.float32)
        m = (m[0::2, 0::2] + m[1::2, 0::2] + m[0::2, 1::2] + m[1::2, 1::2]) / 4
        levels.append(np.round(m).astype(np.uint8))
    return levels


def _write(path, h, w, fourcc, block_bytes, levels, data):
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000   # caps, height, width, pixelformat, mipcount, linearsize
    pixel_format = struct.pack("<II4sIIIII", 32, 0x4, fourcc, 0, 0, 0, 0, 0)
    caps = 0x1000 | 0x400000 | 0x8                         # texture, mipmap, complex
    header = struct.pack("<IIIIIII", 124, flags, h, w, (w // 4) * (h // 4) * block_bytes, 0, levels)
    header += b"\0" * 44 + pixel_format + struct.pack("<IIIII", caps, 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"DDS " + header + data)


def write_bc1_dds(path, rgb):
    rgb = _resize_nearest_pow2(np.ascontiguousarray(rgb[..., :3]).astype(np.uint8))
    h, w = rgb.shape[:2]
    levels = _mips(rgb)
    _write(path, h, w, b"DXT1", 8, len(levels), b"".join(bc1_encode(level) for level in levels))
    return w, h, len(levels)


def write_bc3_dds(path, rgba):
    """BC3 (DXT5) with a full mip chain: colour plus a smooth 8-bit-like alpha, for particle sprites
    and other see-through textures. rgba: (H, W, 4) uint8, top row first."""
    rgba = np.ascontiguousarray(rgba).astype(np.uint8)
    if rgba.shape[-1] == 3:
        rgba = np.concatenate([rgba, np.full(rgba.shape[:2] + (1,), 255, np.uint8)], axis=2)
    rgba = _resize_nearest_pow2(rgba)
    h, w = rgba.shape[:2]
    levels = _mips(rgba)
    _write(path, h, w, b"DXT5", 16, len(levels), b"".join(bc3_encode(level) for level in levels))
    return w, h, len(levels)


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--alpha"]
    if len(args) != 2:
        print("usage: python scripts/export/dds.py [--alpha] in.png out.dds   (--alpha = BC3/DXT5 with alpha)",
              file=sys.stderr)
        sys.exit(2)
    from PIL import Image
    if "--alpha" in sys.argv:
        w, h, mips = write_bc3_dds(args[1], np.asarray(Image.open(args[0]).convert("RGBA")))
        kind = "BC3"
    else:
        w, h, mips = write_bc1_dds(args[1], np.asarray(Image.open(args[0]).convert("RGB")))
        kind = "BC1"
    print(f"wrote {args[1]} ({w}x{h}, {kind}, {mips} mips)")
