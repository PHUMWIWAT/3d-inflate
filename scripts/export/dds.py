"""Write BC1 (DXT1) DDS textures with a full mip chain. numpy only, so it runs in plain Python
and inside Blender.

    from dds import write_bc1_dds
    write_bc1_dds("out/prop_diff.dds", rgb)   # rgb: (H, W, 3) uint8, top row first

    python scripts/export/dds.py in.png out.dds   # needs Pillow for reading the PNG

BC1 has no alpha channel worth using here: inflate textures are opaque (the mesh follows the
silhouette), so DXT1 at 4 bits per pixel is the right format for GTA V props.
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


def write_bc1_dds(path, rgb):
    rgb = _resize_nearest_pow2(np.ascontiguousarray(rgb[..., :3]).astype(np.uint8))
    h, w = rgb.shape[:2]
    levels = [rgb]
    while min(levels[-1].shape[:2]) > 4:
        m = levels[-1].astype(np.float32)
        m = (m[0::2, 0::2] + m[1::2, 0::2] + m[0::2, 1::2] + m[1::2, 1::2]) / 4
        levels.append(np.round(m).astype(np.uint8))
    data = b"".join(bc1_encode(level) for level in levels)
    flags = 0x1 | 0x2 | 0x4 | 0x1000 | 0x20000 | 0x80000   # caps, height, width, pixelformat, mipcount, linearsize
    pixel_format = struct.pack("<II4sIIIII", 32, 0x4, b"DXT1", 0, 0, 0, 0, 0)
    caps = 0x1000 | 0x400000 | 0x8                         # texture, mipmap, complex
    header = struct.pack("<IIIIIII", 124, flags, h, w, (w // 4) * (h // 4) * 8, 0, len(levels))
    header += b"\0" * 44 + pixel_format + struct.pack("<IIIII", caps, 0, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"DDS " + header + data)
    return w, h, len(levels)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("usage: python scripts/export/dds.py in.png out.dds", file=sys.stderr)
        sys.exit(2)
    from PIL import Image
    w, h, mips = write_bc1_dds(sys.argv[2], np.asarray(Image.open(sys.argv[1]).convert("RGB")))
    print(f"wrote {sys.argv[2]} ({w}x{h}, BC1, {mips} mips)")
