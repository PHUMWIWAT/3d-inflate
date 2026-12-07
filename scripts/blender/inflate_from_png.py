"""Inflate a PNG into a closed, low-poly, textured 3D mesh (GLB or OBJ).

Plain Python 3.8+ (no Blender needed). Packages: numpy, Pillow, opencv-python-headless, triangle
    python -m pip install numpy Pillow opencv-python-headless triangle

Usage:
    python scripts/blender/inflate_from_png.py --input input/logo.png --output out/logo.glb \
        --preset sign --width-m 1.2
    python scripts/blender/inflate_from_png.py --input input/bear.png --output out/bear.glb \
        --preset plush --height-m 0.5 --max-tris 1200
    python scripts/blender/inflate_from_png.py --input input/pizza.png --output out/pizza.glb \
        --preset food --width-m 0.35 --orient flat --back-scale 0

Steps (see references/inflate-workflow.md):
    mask -> contours (with holes) -> simplify -> constrained triangulation -> inflate by distance
    to the edge -> mirror back (+ optional rim wall) -> planar UVs -> bled texture -> GLB/OBJ

Output is in metres, origin at the bottom centre (lowest point Z = 0), front facing -Y in Blender
(+Z in glTF). --orient flat lays it on the ground with the image facing up.

Exit code: 0 = written, 1 = written but over --max-tris (best attempt), 2 = error (message on stderr).
"""

import argparse
import json
import math
import os
import struct
import sys

try:
    import cv2
    import numpy as np
    import triangle as tr
    from PIL import Image
except ImportError as e:  # pragma: no cover
    print(f"ERROR: missing package ({e.name}). Run: python -m pip install numpy Pillow "
          "opencv-python-headless triangle", file=sys.stderr)
    sys.exit(2)

# thickness: metres if "abs"; if "rel", a fraction of the natural balloon depth (a disk inflated
#   to a sphere: depth = its diameter; thin parts get proportionally thinner)
# rim: wall height as a fraction of thickness (0 = front and back meet at a sharp edge)
# area: interior max triangle area as a fraction of the silhouette area (None = no interior points)
# back: default back side (mirror = same image seen from behind, color = plain average colour)
PRESETS = {
    "sign":    dict(edge_points=128, area=None,    profile="flat",   thickness=("abs", 0.03),  rim=1.0, texture=1024, back="color"),
    "sticker": dict(edge_points=72,  area=None,    profile="flat",   thickness=("abs", 0.005), rim=1.0, texture=512,  back="color"),
    "plush":   dict(edge_points=72,  area=1 / 150, profile="round",  thickness=("rel", 0.8),   rim=0.0, texture=512,  back="mirror"),
    "food":    dict(edge_points=48,  area=1 / 100, profile="round",  thickness=("rel", 0.7),   rim=0.0, texture=512,  back="mirror"),
    "pillow":  dict(edge_points=48,  area=1 / 100, profile="pillow", thickness=("rel", 0.4),   rim=0.3, texture=512,  back="mirror"),
}
PROFILES = ("round", "soft", "pillow", "flat", "cone")
PROC_MAX = 1024     # silhouettes are traced at most this many pixels on the longer side
PROC_MIN = 512      # ...and at least this many (small images are upscaled)
BLEED_PX = 8


class InflateError(Exception):
    pass


# ---------------------------------------------------------------- image -> mask

def load_image(path):
    try:
        im = Image.open(path)
        im.load()
    except Exception as e:
        raise InflateError(f"cannot read image {path}: {e}")
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    rgba = np.asarray(im.convert("RGBA")).copy()
    if has_alpha and (rgba[..., 3] < 250).mean() < 0.001:
        has_alpha = False  # alpha channel present but fully opaque
    return rgba, has_alpha


def build_mask(rgba, has_alpha, bg, bg_tol, alpha_threshold):
    h, w = rgba.shape[:2]
    if bg == "none":
        return np.full((h, w), 255, np.uint8), "full image"
    if has_alpha and bg == "auto":
        return np.where(rgba[..., 3] >= alpha_threshold * 255, 255, 0).astype(np.uint8), "alpha"
    rgb = rgba[..., :3].astype(np.int32)
    if bg in ("auto", "corner"):
        border = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
        key = np.median(border, axis=0)
        source = "background key (border colour)"
    else:
        hx = bg.lstrip("#")
        if len(hx) != 6:
            raise InflateError(f"--bg must be auto, alpha, none, corner or #rrggbb, got {bg}")
        key = np.array([int(hx[i:i + 2], 16) for i in (0, 2, 4)])
        source = f"background key #{hx}"
    dist = np.sqrt(((rgb - key) ** 2).sum(axis=2))
    return np.where(dist > bg_tol, 255, 0).astype(np.uint8), source


def clean_mask(mask, min_component):
    k = max(1, round(max(mask.shape) / 256))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    n, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n <= 1:
        raise InflateError("the mask is empty: no opaque pixels found (try --bg or --alpha-threshold)")
    areas = stats[1:, cv2.CC_STAT_AREA]
    keep = [i + 1 for i, a in enumerate(areas) if a >= min_component * areas.max()]
    return np.where(np.isin(labels, keep), 255, 0).astype(np.uint8)


def bleed(rgb, mask, px):
    """Grow edge colours outward so texture filtering never picks up background."""
    rgb = rgb.astype(np.float32)
    m = (mask > 0).astype(np.float32)
    mean = rgb[m > 0].mean(axis=0) if m.any() else np.zeros(3, np.float32)
    for _ in range(px):
        s = cv2.blur(rgb * m[..., None], (3, 3))
        wsum = cv2.blur(m, (3, 3))
        grow = (m == 0) & (wsum > 1e-6)
        if not grow.any():
            break
        rgb[grow] = s[grow] / wsum[grow][:, None]
        m[grow] = 1.0
    rgb[m == 0] = mean
    return np.clip(rgb, 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- mask -> polygons

def polygon_area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def trace(mask):
    contours, hier = cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    if hier is None:
        raise InflateError("no contours found in the mask")
    hier = hier[0]
    return [(c.reshape(-1, 2).astype(np.float64), hier[i][3] != -1) for i, c in enumerate(contours)]


def simplify(contours, eps):
    out = []
    for pts, is_hole in contours:
        if len(pts) < 3:
            continue
        a = cv2.approxPolyDP(pts.reshape(-1, 1, 2).astype(np.float32), eps, True).reshape(-1, 2)
        if len(a) < 3 or abs(polygon_area(a)) < max(4.0, 4 * eps * eps):
            continue
        out.append((a.astype(np.float64), is_hole))
    return out


def simplify_to(contours, target):
    """Largest detail (smallest epsilon) whose total point count stays within target."""
    perim = max(cv2.arcLength(c.reshape(-1, 1, 2).astype(np.float32), True) for c, _ in contours)
    lo, hi = 0.25, max(1.0, perim / 3)
    best = simplify(contours, hi)
    for _ in range(32):
        mid = (lo + hi) / 2
        polys = simplify(contours, mid)
        if sum(len(p) for p, _ in polys) <= target:
            best, hi = polys, mid
        else:
            lo = mid
    if not any(not h for _, h in best):
        raise InflateError("the silhouette vanished while simplifying (raise --edge-points)")
    return best


def inside_point(poly, shape):
    """A point well inside a polygon (deepest pixel of its raster)."""
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round(poly).astype(np.int32)], 255)
    if not m.any():
        return None
    d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
    y, x = np.unravel_index(int(np.argmax(d)), d.shape)
    return [float(x), float(y)]


def raster_polys(polys, shape):
    """Mask of the simplified polygons (outers filled, holes cut, islands in holes refilled)."""
    m = np.zeros(shape, np.uint8)
    outers = sorted([p for p, h in polys if not h], key=lambda p: -abs(polygon_area(p)))
    holes = [p for p, h in polys if h]
    for o in outers:  # large to small so islands inside holes are drawn after the hole is cut
        cv2.fillPoly(m, [np.round(o).astype(np.int32)], 255)
        for hp in holes:
            if cv2.pointPolygonTest(o.astype(np.float32).reshape(-1, 1, 2), (float(hp[0][0]), float(hp[0][1])), False) >= 0:
                cv2.fillPoly(m, [np.round(hp).astype(np.int32)], 0)
    return m


def inner_rings(poly_mask, polys, radius, fractions=(0.08, 0.25)):
    """Loose points on rings inset from the outline, so the steep part of the balloon near the edge
    gets enough vertices (no dents). Parts thinner than the inset simply get no ring."""
    dist = cv2.distanceTransform(poly_mask, cv2.DIST_L2, 5)
    seg = [np.linalg.norm(np.roll(p, -1, 0) - p, axis=1).mean() for p, _ in polys]
    spacing = max(2.0, float(np.mean(seg)))
    pts = []
    for i, frac in enumerate(fractions):
        k = frac * radius
        if k < 1.5:
            continue
        ring = np.where(dist > k, 255, 0).astype(np.uint8)
        cs, _ = cv2.findContours(ring, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
        step = max(1, round(spacing * (1 + 0.5 * i)))
        for c in cs:
            c = c.reshape(-1, 2)
            if len(c) >= 3 * step:
                pts.extend(c[::step].astype(np.float64).tolist())
    return np.array(pts, np.float64).reshape(-1, 2)


def triangulate(polys, shape, max_area, extra=None):
    verts, segs, holes, index = [], [], [], {}

    def vid(p):
        key = (round(p[0], 4), round(p[1], 4))
        if key not in index:
            index[key] = len(verts)
            verts.append(key)
        return index[key]

    for poly, is_hole in polys:
        ids = [vid(p) for p in poly]
        for i in range(len(ids)):
            a, b = ids[i], ids[(i + 1) % len(ids)]
            if a != b:
                segs.append((a, b))
        if is_hole:
            hp = inside_point(poly, shape)
            if hp:
                holes.append(hp)
    if extra is not None:
        for p in extra:
            vid(p)
    data = {"vertices": np.array(verts, np.float64), "segments": np.array(segs, np.int32)}
    if holes:
        data["holes"] = np.array(holes, np.float64)
    opts = "pQY"
    if max_area:
        opts += f"q20a{max_area:.4f}"
    t = tr.triangulate(data, opts)
    if "triangles" not in t or len(t["triangles"]) == 0:
        raise InflateError("triangulation produced no triangles")
    return t["vertices"], t["triangles"]


def split_chords(v2, tris):
    """When front and back meet at the outline (rim 0), an edge joining two outline vertices
    through the inside (a chord, common in thin parts) would sit at depth 0 on both sides and make
    the mesh non-manifold. Split every chord at its midpoint (an inside point, so it gets raised),
    and split triangles whose three edges are all outline (tiny pieces) at their centroid."""
    edges = {}
    for t in tris:
        for i in range(3):
            a, b = int(t[i]), int(t[(i + 1) % 3])
            key = (min(a, b), max(a, b))
            edges[key] = edges.get(key, 0) + 1
    boundary = {k for k, n in edges.items() if n == 1}
    bverts = {v for k in boundary for v in k}
    chords = [k for k, n in edges.items() if n == 2 and k[0] in bverts and k[1] in bverts]
    verts = [tuple(p) for p in v2]
    mid = {}
    for a, b in chords:
        mid[(a, b)] = len(verts)
        verts.append(((v2[a][0] + v2[b][0]) / 2, (v2[a][1] + v2[b][1]) / 2))

    def m(a, b):
        return mid.get((min(a, b), max(a, b)))

    out = []
    for t in tris:
        a, b, c = (int(x) for x in t)
        split = [m(a, b), m(b, c), m(c, a)]
        k = sum(s is not None for s in split)
        if k == 0:
            if all((min(x, y), max(x, y)) in boundary for x, y in ((a, b), (b, c), (c, a))):
                ci = len(verts)
                verts.append(tuple((v2[a] + v2[b] + v2[c]) / 3))
                out += [(a, b, ci), (b, c, ci), (c, a, ci)]
            else:
                out.append((a, b, c))
            continue
        # rotate so the split edges come first: (a,b), then (b,c)
        for _ in range(3):
            if split[0] is not None and (k < 2 or split[1] is not None):
                break
            a, b, c = b, c, a
            split = [m(a, b), m(b, c), m(c, a)]
        if k == 1:
            out += [(a, split[0], c), (split[0], b, c)]
        elif k == 2:
            m1, m2 = split[0], split[1]
            out += [(m1, b, m2), (a, m1, m2), (a, m2, c)]
        else:
            mab, mbc, mca = split
            out += [(a, mab, mca), (mab, b, mbc), (mca, mbc, c), (mab, mbc, mca)]
    return np.array(verts, np.float64), np.array(out, np.int64)


# ---------------------------------------------------------------- inflate

def _sor(h, inside, iters, omega=1.9):
    """Red-black SOR for laplace(h) = -4 inside, h = 0 outside (grid spacing 1)."""
    yy, xx = np.indices(h.shape)
    colours = [inside & ((yy + xx) % 2 == c) for c in (0, 1)]
    for _ in range(iters):
        for sel in colours:
            nb = np.roll(h, 1, 0) + np.roll(h, -1, 0) + np.roll(h, 1, 1) + np.roll(h, -1, 1)
            h[sel] += omega * ((nb[sel] + 4.0) / 4.0 - h[sel])
    return h


def poisson_field(mask, max_side=512):
    """Balloon height field. sqrt(h) of the solution is an exact sphere for a disk and a rounded
    tube for a strip, so depth follows the local width (thin limbs stay thin).
    Returns (h, f): h in grid units squared, f = grid pixels per mask pixel."""
    H, W = mask.shape
    f = min(1.0, max_side / max(H, W))
    gw, gh = max(3, round(W * f)), max(3, round(H * f))
    levels = []
    w, hgt = gw, gh
    while True:
        m = cv2.resize(mask, (w, hgt), interpolation=cv2.INTER_AREA) >= 128
        m[0, :] = m[-1, :] = m[:, 0] = m[:, -1] = False
        levels.append(m)
        if max(w, hgt) <= 48:
            break
        w, hgt = max(3, w // 2), max(3, hgt // 2)
    h = np.zeros(levels[-1].shape)
    for i, m in enumerate(reversed(levels)):
        if h.shape != m.shape:
            scale = (m.shape[1] / h.shape[1]) ** 2  # h grows with the square of the grid size
            h = cv2.resize(h, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_LINEAR) * scale
        h[~m] = 0
        h = _sor(h, m, 300 if i == 0 else 60)
    return h, gw / W


def sample(field, x, y):
    """Bilinear sample of a 2D field at float pixel coordinates."""
    mx = x.astype(np.float32).reshape(-1, 1)
    my = y.astype(np.float32).reshape(-1, 1)
    return cv2.remap(field.astype(np.float32), mx, my, cv2.INTER_LINEAR,
                     borderMode=cv2.BORDER_CONSTANT, borderValue=0).reshape(-1)


def profile_fn(name, q):
    """q = normalized balloon height (0 at the edge, 1 at the thickest point, round cross-section)."""
    if name == "round":
        return q
    if name == "soft":
        return np.sqrt(q)
    if name == "pillow":
        t = np.clip(q / 0.6, 0, 1)
        return t * t * (3 - 2 * t)
    if name == "cone":
        return q * q
    return np.ones_like(q)


def build_mesh(v2, tris, field, opt):
    """v2: (n,2) traced pixels (x right, y down). Returns geometry in plane coords (X, H, D) metres."""
    n = len(v2)
    s = opt["scale"]
    X = (v2[:, 0] - opt["cx"]) * s
    H = (opt["ybottom"] - v2[:, 1]) * s
    P = np.stack([X, H], axis=1)

    # front winding CCW in (X, H) -> normal +D
    a, b, c = P[tris[:, 0]], P[tris[:, 1]], P[tris[:, 2]]
    cross = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    tris = np.where((cross < 0)[:, None], tris[:, [0, 2, 1]], tris)
    tris = tris[np.abs(cross) > 1e-12]

    # boundary edges: used by exactly one triangle
    edge_tri = {}
    for ti, (i, j, k) in enumerate(tris):
        for e0, e1, third in ((i, j, k), (j, k, i), (k, i, j)):
            key = (min(e0, e1), max(e0, e1))
            edge_tri.setdefault(key, []).append((e0, e1, third))
    bedges = [v[0] for v in edge_tri.values() if len(v) == 1]
    bverts = np.zeros(n, bool)
    for e0, e1, _ in bedges:
        bverts[e0] = bverts[e1] = True

    # height from the balloon field (sqrt of the Poisson solution), normalized to the thickest point
    h, f = field
    q = np.sqrt(np.clip(sample(h, v2[:, 0] * f, v2[:, 1] * f), 0, None) / max(float(h.max()), 1e-9))
    d = np.clip(q, 0.02, 1)  # inside points always get some depth
    d[bverts] = 0.0
    T, r = opt["thickness"], opt["rim"] * opt["thickness"] / 2
    prof = profile_fn(opt["profile"], d)
    zf = r + (T / 2 - r) * prof
    zb = -(r + (T / 2 - r) * prof * opt["back_scale"])

    uf = np.stack([v2[:, 0] / opt["pw"], v2[:, 1] / opt["ph"]], axis=1)
    atlas = opt["back"] != "mirror"
    if atlas:
        ub = np.stack([0.5 + 0.5 * uf[:, 0], uf[:, 1]], axis=1)
        uf = np.stack([0.5 * uf[:, 0], uf[:, 1]], axis=1)
    else:
        ub = uf

    pos = [np.stack([X, H, zf], axis=1)]
    uvs = [uf]
    group = [np.arange(n)]                   # vertices in one group share a smooth normal
    faces = [tris]

    share = (r == 0) and not atlas
    if share:  # back reuses the front boundary vertices
        inner = np.where(~bverts)[0]
        back_id = np.arange(n)
        back_id[inner] = n + np.arange(len(inner))
        pos.append(np.stack([X[inner], H[inner], zb[inner]], axis=1))
        uvs.append(ub[inner])
        group.append(n + np.arange(len(inner)))
    else:
        back_id = n + np.arange(n)
        pos.append(np.stack([X, H, zb], axis=1))
        uvs.append(ub)
        g = n + np.arange(n)
        if r == 0:
            g[bverts] = np.where(bverts)[0]  # same position as the front edge -> one smooth normal
        group.append(g)
    faces.append(back_id[tris][:, [0, 2, 1]])
    nverts = sum(len(p) for p in pos)

    # rim wall (own vertices: hard edge, front UVs)
    rim_tris = []
    rim_normals = {}
    if r > 0:
        out = {}
        for e0, e1, third in bedges:
            e = P[e1] - P[e0]
            nrm = np.array([e[1], -e[0]])
            if np.dot(nrm, P[third] - P[e0]) > 0:
                nrm = -nrm
            ln = np.linalg.norm(nrm)
            nrm = nrm / ln if ln > 0 else nrm
            out[(e0, e1)] = nrm
            for vtx in (e0, e1):
                rim_normals[vtx] = rim_normals.get(vtx, np.zeros(2)) + nrm
        ring = sorted(rim_normals)
        rf = {v: nverts + i for i, v in enumerate(ring)}
        rb = {v: nverts + len(ring) + i for i, v in enumerate(ring)}
        ring = np.array(ring)
        pos.append(np.stack([X[ring], H[ring], np.full(len(ring), r)], axis=1))
        pos.append(np.stack([X[ring], H[ring], np.full(len(ring), -r)], axis=1))
        uvs.append(np.stack([0.5 * v2[ring, 0] / opt["pw"] if atlas else v2[ring, 0] / opt["pw"],
                             v2[ring, 1] / opt["ph"]], axis=1))
        uvs.append(uvs[-1])
        group.append(np.full(len(ring), -1))
        group.append(np.full(len(ring), -1))
        for (e0, e1), nrm in out.items():
            fa, fb, ba, bb = rf[e0], rf[e1], rb[e0], rb[e1]
            # pick the winding whose normal points outward
            pa, pb = np.array([*P[e0], r]), np.array([*P[e1], r])
            pbb = np.array([*P[e1], -r])
            fn = np.cross(pb - pa, pbb - pa)
            if fn[0] * nrm[0] + fn[1] * nrm[1] >= 0:
                rim_tris += [(fa, fb, bb), (fa, bb, ba)]
            else:
                rim_tris += [(fa, bb, fb), (fa, ba, bb)]
        faces.append(np.array(rim_tris, np.int64).reshape(-1, 3))

    pos = np.concatenate(pos)
    uvs = np.concatenate(uvs)
    group = np.concatenate(group)
    faces = np.concatenate(faces).astype(np.int64)

    # smooth normals over front+back (grouped), flat outward normals on the rim
    normals = np.zeros_like(pos)
    surf = faces[: len(faces) - len(rim_tris)]
    fn = np.cross(pos[surf[:, 1]] - pos[surf[:, 0]], pos[surf[:, 2]] - pos[surf[:, 0]])
    gsum = np.zeros((nverts, 3))
    for k in range(3):
        np.add.at(gsum, group[surf[:, k]], fn)
    has_group = group >= 0
    normals[has_group] = gsum[group[has_group]]
    if r > 0:
        ring_list = sorted(rim_normals)
        for i, v in enumerate(ring_list):
            nn = rim_normals[v]
            normals[nverts + i] = [nn[0], nn[1], 0]
            normals[nverts + len(ring_list) + i] = [nn[0], nn[1], 0]
    ln = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.where(ln > 0, normals / np.maximum(ln, 1e-12), np.array([0, 0, 1.0]))

    counts = dict(front=len(tris), back=len(tris), rim=len(rim_tris))
    return pos, normals, uvs, faces, counts


def to_output_frame(pos, normals, orient):
    """Plane (X, H, D) -> glTF (Y-up, front +Z). Origin bottom centre."""
    X, H, D = pos[:, 0], pos[:, 1], pos[:, 2]
    if orient == "upright":
        # Blender (X, -D, H) -> glTF (X, H, D)
        p = np.stack([X - (X.min() + X.max()) / 2, H - H.min(), D - (D.min() + D.max()) / 2], axis=1)
        n = normals.copy()
    else:
        # Blender (X, H, D) -> glTF (X, D, -H)
        p = np.stack([X - (X.min() + X.max()) / 2, D - D.min(), -(H - (H.min() + H.max()) / 2)], axis=1)
        n = np.stack([normals[:, 0], normals[:, 2], -normals[:, 1]], axis=1)
    return p, n


# ---------------------------------------------------------------- writers

def png_bytes(img):
    import io
    buf = io.BytesIO()
    Image.fromarray(img).save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def write_glb(path, pos, nrm, uv, faces, tex, name):
    pos = pos.astype(np.float32)
    nrm = nrm.astype(np.float32)
    uv = uv.astype(np.float32)
    idx = faces.astype(np.uint32).reshape(-1)
    image = png_bytes(tex)
    chunks, views, offset = [], [], 0

    def add(data, target=None):
        nonlocal offset
        pad = (-len(data)) % 4
        v = {"buffer": 0, "byteOffset": offset, "byteLength": len(data)}
        if target:
            v["target"] = target
        views.append(v)
        chunks.append(data + b"\0" * pad)
        offset += len(data) + pad
        return len(views) - 1

    vp, vn, vt = add(pos.tobytes(), 34962), add(nrm.tobytes(), 34962), add(uv.tobytes(), 34962)
    vi, vimg = add(idx.tobytes(), 34963), add(image)
    gltf = {
        "asset": {"version": "2.0", "generator": "ai-3d-asset-artist inflate_from_png.py"},
        "scene": 0, "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "name": name}],
        "meshes": [{"name": name, "primitives": [{
            "attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2},
            "indices": 3, "material": 0}]}],
        "materials": [{"name": f"{name}_mat", "pbrMetallicRoughness": {
            "baseColorTexture": {"index": 0}, "metallicFactor": 0.0, "roughnessFactor": 0.8}}],
        "textures": [{"source": 0, "sampler": 0}],
        "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}],
        "images": [{"bufferView": vimg, "mimeType": "image/png", "name": f"{name}_tex"}],
        "accessors": [
            {"bufferView": vp, "componentType": 5126, "count": len(pos), "type": "VEC3",
             "min": pos.min(axis=0).tolist(), "max": pos.max(axis=0).tolist()},
            {"bufferView": vn, "componentType": 5126, "count": len(nrm), "type": "VEC3"},
            {"bufferView": vt, "componentType": 5126, "count": len(uv), "type": "VEC2"},
            {"bufferView": vi, "componentType": 5125, "count": len(idx), "type": "SCALAR"},
        ],
        "bufferViews": views,
        "buffers": [{"byteLength": offset}],
    }
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * ((-len(js)) % 4)
    binary = b"".join(chunks)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(binary)))
        f.write(struct.pack("<II", len(js), 0x4E4F534A) + js)
        f.write(struct.pack("<II", len(binary), 0x004E4942) + binary)


def write_obj(path, pos, nrm, uv, faces, tex, name):
    base = os.path.splitext(path)[0]
    tex_name = os.path.basename(base) + "_tex.png"
    mtl_name = os.path.basename(base) + ".mtl"
    Image.fromarray(tex).save(base + "_tex.png")
    with open(base + ".mtl", "w", encoding="ascii") as f:
        f.write(f"newmtl {name}_mat\nKd 1 1 1\nKs 0 0 0\nmap_Kd {tex_name}\n")
    with open(path, "w", encoding="ascii") as f:
        f.write(f"# ai-3d-asset-artist inflate_from_png.py (Y-up, metres)\nmtllib {mtl_name}\no {name}\n")
        f.writelines(f"v {x:.6f} {y:.6f} {z:.6f}\n" for x, y, z in pos)
        f.writelines(f"vt {u:.6f} {1 - v:.6f}\n" for u, v in uv)
        f.writelines(f"vn {x:.5f} {y:.5f} {z:.5f}\n" for x, y, z in nrm)
        f.write(f"usemtl {name}_mat\n")
        f.writelines("f " + " ".join(f"{i + 1}/{i + 1}/{i + 1}" for i in t) + "\n" for t in faces)


# ---------------------------------------------------------------- main

def next_pow2(x):
    return 1 << max(0, math.ceil(math.log2(max(1, x))))


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Inflate a PNG into a low-poly textured mesh.")
    p.add_argument("--input", required=True, help="PNG (or any image Pillow reads)")
    p.add_argument("--output", required=True, help=".glb or .obj")
    p.add_argument("--preset", choices=list(PRESETS), default="plush")
    size = p.add_mutually_exclusive_group(required=True)
    size.add_argument("--width-m", type=float, help="real width of the object in metres")
    size.add_argument("--height-m", type=float, help="real height of the image's up axis in metres")
    p.add_argument("--thickness", type=float, help="total depth in metres (overrides the preset)")
    p.add_argument("--profile", choices=PROFILES, help="cross-section shape (overrides the preset)")
    p.add_argument("--rim", type=float, help="edge wall height as a fraction of the thickness, 0..1")
    p.add_argument("--back", help="mirror (same image seen from behind) | color (average colour) | "
                   "image:path/back.png (default: preset; sign/sticker = color, others = mirror)")
    p.add_argument("--back-scale", type=float, default=1.0, help="back depth vs front, 0 = flat back")
    p.add_argument("--orient", choices=["upright", "flat"], default="upright",
                   help="upright = stands like a sign; flat = lies on the ground, image facing up")
    p.add_argument("--edge-points", type=int, help="target total points on all outlines")
    p.add_argument("--interior-area", type=float,
                   help="interior max triangle area as a fraction of the silhouette area; 0 = none")
    p.add_argument("--max-tris", type=int, help="triangle budget; detail is lowered until it fits")
    p.add_argument("--texture-size", type=int, help="max texture side (power of two)")
    p.add_argument("--bg", default="auto",
                   help="auto (alpha, else border colour) | corner | none (whole image) | #rrggbb")
    p.add_argument("--bg-tol", type=float, default=40.0, help="colour distance for background keying")
    p.add_argument("--alpha-threshold", type=float, default=0.5)
    p.add_argument("--min-component", type=float, default=0.002,
                   help="drop pieces smaller than this fraction of the largest piece")
    p.add_argument("--name", help="mesh name (default: output file name)")
    p.add_argument("--debug-dir", help="write mask.png and outline.png here")
    p.add_argument("--json", action="store_true", help="print the result as JSON")
    a = p.parse_args(argv)
    a.back = a.back or PRESETS[a.preset]["back"]
    if a.back not in ("mirror", "color") and not a.back.startswith("image:"):
        p.error("--back must be mirror, color or image:path")
    if not a.output.lower().endswith((".glb", ".obj")):
        p.error("--output must end in .glb or .obj")
    return a


def run(a):
    pre = PRESETS[a.preset]
    rgba, has_alpha = load_image(a.input)
    mask_full, mask_src = build_mask(rgba, has_alpha, a.bg, a.bg_tol, a.alpha_threshold)
    mask_full = clean_mask(mask_full, a.min_component)

    # crop to the silhouette (+ padding for bleed)
    ys, xs = np.nonzero(mask_full)
    pad = BLEED_PX + 2
    x0, x1 = max(0, xs.min() - pad), min(mask_full.shape[1], xs.max() + 1 + pad)
    y0, y1 = max(0, ys.min() - pad), min(mask_full.shape[0], ys.max() + 1 + pad)
    crop_rgb = rgba[y0:y1, x0:x1, :3]
    crop_mask = mask_full[y0:y1, x0:x1]
    ch, cw = crop_mask.shape

    # trace at PROC_MIN..PROC_MAX pixels; small images are upscaled and softened so the outline is
    # smooth instead of stair-stepped
    f = PROC_MAX / max(cw, ch) if max(cw, ch) > PROC_MAX else max(1.0, PROC_MIN / max(cw, ch))
    pw, ph = max(1, round(cw * f)), max(1, round(ch * f))
    if f < 1:
        proc = cv2.resize(crop_mask, (pw, ph), interpolation=cv2.INTER_AREA)
    elif f > 1:
        proc = cv2.resize(crop_mask, (pw, ph), interpolation=cv2.INTER_LINEAR)
        proc = cv2.GaussianBlur(proc, (0, 0), sigmaX=0.5 * f)
    else:
        proc = crop_mask.copy()
    proc = np.where(proc >= 128, 255, 0).astype(np.uint8)
    proc[0, :] = proc[-1, :] = 0  # keep outlines closed when the shape touches the image edge
    proc[:, 0] = proc[:, -1] = 0
    contours = trace(proc)
    sil_area = float((proc > 0).sum())

    profile = a.profile or pre["profile"]
    rim = pre["rim"] if a.rim is None else min(1.0, max(0.0, a.rim))
    if profile == "flat" and rim < 1.0 and a.rim is None:
        rim = 1.0
    area_frac = pre["area"] if a.interior_area is None else (a.interior_area or None)
    if profile == "flat":
        area_frac = None  # interior points add nothing to a flat face
    edge_points = a.edge_points or pre["edge_points"]

    attempt, best = 0, None
    while True:
        attempt += 1
        polys = simplify_to(contours, edge_points)
        allp = np.concatenate([p for p, _ in polys])
        wpx = allp[:, 0].max() - allp[:, 0].min()
        hpx = allp[:, 1].max() - allp[:, 1].min()
        scale = (a.width_m / wpx) if a.width_m else (a.height_m / hpx)
        poly_mask = raster_polys(polys, proc.shape)
        field = poisson_field(poly_mask)
        natural = 2 * math.sqrt(float(field[0].max())) / field[1] * scale  # sphere depth at the thickest point
        kind, val = pre["thickness"]
        thickness = a.thickness or (val if kind == "abs" else val * natural)
        max_area = area_frac * sil_area if area_frac else None
        extra = None
        if area_frac:
            extra = inner_rings(poly_mask, polys, math.sqrt(float(field[0].max())) / field[1])
        v2, tris = triangulate(polys, proc.shape, max_area, extra)
        used = np.unique(tris)
        remap = -np.ones(len(v2), np.int64)
        remap[used] = np.arange(len(used))
        v2, tris = v2[used], remap[tris]
        if rim == 0:
            v2, tris = split_chords(v2, tris)
        opt = dict(scale=scale, cx=(allp[:, 0].max() + allp[:, 0].min()) / 2, ybottom=allp[:, 1].max(),
                   thickness=thickness, rim=rim, profile=profile, back_scale=max(0.0, a.back_scale),
                   back="mirror" if a.back == "mirror" else "atlas", pw=pw, ph=ph)
        mesh = build_mesh(v2, tris, field, opt)
        total = len(mesh[3])
        best = (mesh, polys, edge_points, area_frac, thickness)
        if not a.max_tris or total <= a.max_tris or attempt >= 30:
            break
        ratio = a.max_tris / total
        if area_frac:
            area_frac = area_frac / max(ratio, 0.05) * 1.1
            edge_points = max(8, int(edge_points * max(0.85, math.sqrt(ratio))))
        else:
            new = max(8, int(edge_points * ratio * 0.95))
            if new == edge_points:
                break
            edge_points = new

    (pos, nrm, uv, faces, counts), polys, edge_points, area_frac, thickness = best
    pos, nrm = to_output_frame(pos, nrm, a.orient)

    # texture: front (and back) at full resolution, bled, power of two
    front = bleed(crop_rgb, crop_mask, BLEED_PX)
    limit = next_pow2(a.texture_size or pre["texture"])
    if a.back == "mirror":
        side = min(limit, next_pow2(max(cw, ch)))
        tex = cv2.resize(front, (side, side), interpolation=cv2.INTER_AREA)
    else:
        side = min(limit, next_pow2(max(2 * cw, ch)))
        if a.back == "color":
            colour = crop_rgb[crop_mask > 0].mean(axis=0)
            back = np.empty_like(front)
            back[:] = colour.astype(np.uint8)
        else:
            bpath = a.back[len("image:"):]
            brgba, b_alpha = load_image(bpath)
            H0, W0 = rgba.shape[:2]
            if brgba.shape[:2] != (H0, W0):
                brgba = np.asarray(Image.fromarray(brgba).resize((W0, H0), Image.LANCZOS))
            brgba = brgba[:, ::-1]  # the back view is the front mirrored left-right
            bmask, _ = build_mask(brgba, b_alpha, a.bg, a.bg_tol, a.alpha_threshold)
            bm = bmask[y0:y1, x0:x1]
            back = bleed(brgba[y0:y1, x0:x1, :3], bm if bm.any() else crop_mask, BLEED_PX)
        half = side // 2
        tex = np.concatenate([cv2.resize(front, (half, side), interpolation=cv2.INTER_AREA),
                              cv2.resize(back, (half, side), interpolation=cv2.INTER_AREA)], axis=1)

    out_dir = os.path.dirname(os.path.abspath(a.output))
    os.makedirs(out_dir, exist_ok=True)
    name = a.name or os.path.splitext(os.path.basename(a.output))[0]
    if a.output.lower().endswith(".glb"):
        write_glb(a.output, pos, nrm, uv, faces, tex, name)
    else:
        write_obj(a.output, pos, nrm, uv, faces, tex, name)

    if a.debug_dir:
        os.makedirs(a.debug_dir, exist_ok=True)
        cv2.imwrite(os.path.join(a.debug_dir, "mask.png"), proc)
        over = cv2.cvtColor(cv2.resize(crop_rgb, (pw, ph)), cv2.COLOR_RGB2BGR)
        for p, h in polys:
            cv2.polylines(over, [np.round(p).astype(np.int32)], True, (0, 0, 255) if h else (0, 200, 0), 1)
        cv2.imwrite(os.path.join(a.debug_dir, "outline.png"), over)

    # Blender-frame dimensions (X, Y, Z) from glTF (x, y_up, z)
    dims = pos.max(axis=0) - pos.min(axis=0)
    dims_blender = [float(dims[0]), float(dims[2]), float(dims[1])]
    total = len(faces)
    return {
        "input": a.input, "output": a.output, "mask": mask_src, "preset": a.preset,
        "profile": profile, "orient": a.orient, "back": a.back,
        "outlines": sum(1 for _, h in polys if not h), "holes": sum(1 for _, h in polys if h),
        "edge_points": int(sum(len(p) for p, _ in polys)),
        "interior_area": area_frac, "thickness_m": round(float(thickness), 4),
        "tris": total, "tris_front": counts["front"], "tris_back": counts["back"], "tris_rim": counts["rim"],
        "max_tris": a.max_tris, "over_budget": bool(a.max_tris and total > a.max_tris),
        "dimensions_m": [round(x, 4) for x in dims_blender],
        "texture": f"{tex.shape[1]}x{tex.shape[0]}", "vertices": int(len(pos)),
    }


def main(argv=None):
    a = parse_args(argv)
    try:
        r = run(a)
    except InflateError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(r, indent=2))
    else:
        budget = f" / {r['max_tris']}" if r["max_tris"] else ""
        status = "OVER BUDGET" if r["over_budget"] else "OK"
        print("INFLATE")
        print(f"mask: {r['mask']}")
        print(f"preset: {r['preset']}  profile: {r['profile']}  orient: {r['orient']}  back: {r['back']}")
        print(f"outlines: {r['outlines']}  holes: {r['holes']}  edge points: {r['edge_points']}")
        print(f"tris: {r['tris']}{budget} (front {r['tris_front']}, back {r['tris_back']}, "
              f"rim {r['tris_rim']})  {status}")
        d = r["dimensions_m"]
        print(f"dimensions (m): {d[0]:.3f} x {d[1]:.3f} x {d[2]:.3f}  (X x Y x Z)  thickness {r['thickness_m']}")
        print(f"texture: {r['texture']}")
        print(f"wrote: {r['output']}")
        print("RESULT: " + ("OVER BUDGET (best attempt written)" if r["over_budget"] else "OK"))
    return 1 if r["over_budget"] else 0


if __name__ == "__main__":
    sys.exit(main())
