"""Check a mesh against the skill's low-poly / FiveM rules. Pure Python 3.8+, no packages needed.

Usage:
    python scripts/validation/check_mesh.py out/logo.glb --max-tris 800
    python scripts/validation/check_mesh.py out/chair.glb
    python scripts/validation/check_mesh.py out/sign.obj --allow-open --json
    python scripts/validation/check_mesh.py out/table_pbr.glb --allow-uv-tiling

Input: .glb / .gltf / .obj. Both are read as Y-up (glTF standard, Blender's default OBJ export) and
reported in Z-up metres, like Blender and GTA V. Pass --z-up for an OBJ that is already Z-up.

Checks (FAIL = blocks delivery, WARN = look at it):
    tris            <= --max-tris when given; otherwise reported only              FAIL / INFO
    ngons           faces with more than 4 corners (OBJ)                           FAIL
    degenerate      zero-area faces                                                FAIL
    duplicate faces same corners twice                                             FAIL
    manifold        open or non-manifold edges after welding by position           FAIL (WARN with --allow-open)
    winding         neighbouring faces with opposite winding                       FAIL
    normals         closed mesh with negative volume (inside out)                  FAIL
    uv              every face has UVs and all UVs within 0..1                     FAIL (WARN with --allow-uv-tiling)
    duplicate verts glTF: same position + UV + normal stored twice; OBJ: same position  WARN
    origin          lowest point at Z=0 and centred in X/Y                         FAIL
    size            --max-size limit; always prints size vs a 1.818 m player       FAIL / INFO

Exit code: 0 = PASS (warnings allowed), 1 = FAIL, 2 = could not read the file.
"""

import argparse
import base64
import json
import math
import os
import struct
import sys

PED_HEIGHT = 1.818  # references/scale/player_ped_ref
WELD = 1e-5          # metres; positions closer than this count as the same point
AREA_EPS = 1e-10     # m^2
UV_EPS = 1e-4


class ReadError(Exception):
    pass


# ---------------------------------------------------------------- readers
# Each reader returns a list of faces: (corner_positions[], corner_uvs[] | None, corner_normals[] | None, ngon_size)
# Triangles only for glTF; OBJ faces keep their corners so n-gons can be reported, then get fan-triangulated.

COMP = {5120: ("b", 1), 5121: ("B", 1), 5122: ("h", 2), 5123: ("H", 2), 5125: ("I", 4), 5126: ("f", 4)}
NCOMP = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def mat_mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def node_matrix(node):
    if "matrix" in node:
        m = node["matrix"]  # column-major
        return [[m[c * 4 + r] for c in range(4)] for r in range(4)]
    t = node.get("translation", [0, 0, 0])
    x, y, z, w = node.get("rotation", [0, 0, 0, 1])
    s = node.get("scale", [1, 1, 1])
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[0][0] * s[0], r[0][1] * s[1], r[0][2] * s[2], t[0]],
            [r[1][0] * s[0], r[1][1] * s[1], r[1][2] * s[2], t[1]],
            [r[2][0] * s[0], r[2][1] * s[1], r[2][2] * s[2], t[2]],
            [0, 0, 0, 1]]


def xform_point(m, p):
    return tuple(m[i][0] * p[0] + m[i][1] * p[1] + m[i][2] * p[2] + m[i][3] for i in range(3))


def xform_dir(m, n):
    v = [m[i][0] * n[0] + m[i][1] * n[1] + m[i][2] * n[2] for i in range(3)]
    ln = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / ln for c in v)


def read_gltf(path):
    with open(path, "rb") as f:
        data = f.read()
    bin_chunk = None
    if data[:4] == b"glTF":
        off, doc = 12, None
        while off < len(data):
            ln, kind = struct.unpack_from("<II", data, off)
            chunk = data[off + 8: off + 8 + ln]
            if kind == 0x4E4F534A:
                doc = json.loads(chunk.decode("utf-8"))
            elif kind == 0x004E4942:
                bin_chunk = chunk
            off += 8 + ln
        if doc is None:
            raise ReadError("GLB has no JSON chunk")
    else:
        doc = json.loads(data.decode("utf-8"))

    buffers = []
    for i, b in enumerate(doc.get("buffers", [])):
        uri = b.get("uri")
        if uri is None:
            buffers.append(bin_chunk if i == 0 else b"")
        elif uri.startswith("data:"):
            buffers.append(base64.b64decode(uri.split(",", 1)[1]))
        else:
            with open(os.path.join(os.path.dirname(path), uri), "rb") as f:
                buffers.append(f.read())

    def accessor(idx):
        a = doc["accessors"][idx]
        if "bufferView" not in a:
            raise ReadError("sparse/empty accessors are not supported")
        if "sparse" in a:
            raise ReadError("sparse accessors are not supported")
        bv = doc["bufferViews"][a["bufferView"]]
        fmt, size = COMP[a["componentType"]]
        n = NCOMP[a["type"]]
        stride = bv.get("byteStride") or size * n
        base = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
        buf = buffers[bv["buffer"]]
        out = []
        for k in range(a["count"]):
            vals = struct.unpack_from("<" + fmt * n, buf, base + k * stride)
            if a.get("normalized") and fmt != "f":
                mx = float((1 << (size * 8 - (1 if fmt.islower() else 0))) - 1)
                vals = tuple(max(v / mx, -1.0) for v in vals)
            out.append(vals if n > 1 else vals[0])
        return out

    faces, meshes_seen = [], 0
    stats = {"dup_verts": 0}

    def visit(ni, parent):
        nonlocal meshes_seen
        node = doc["nodes"][ni]
        m = mat_mul(parent, node_matrix(node))
        if "mesh" in node:
            meshes_seen += 1
            for prim in doc["meshes"][node["mesh"]]["primitives"]:
                mode = prim.get("mode", 4)
                if mode != 4:
                    continue  # points/lines/strips are ignored (exporters write triangles)
                at = prim["attributes"]
                pos = [xform_point(m, p) for p in accessor(at["POSITION"])]
                uv = accessor(at["TEXCOORD_0"]) if "TEXCOORD_0" in at else None
                nrm = [xform_dir(m, n) for n in accessor(at["NORMAL"])] if "NORMAL" in at else None
                idx = accessor(prim["indices"]) if "indices" in prim else list(range(len(pos)))
                vkeys = {(key(pos[i]),
                          (round(uv[i][0], 6), round(uv[i][1], 6)) if uv else None,
                          tuple(round(c, 4) for c in nrm[i]) if nrm else None) for i in range(len(pos))}
                stats["dup_verts"] += len(pos) - len(vkeys)
                for t in range(0, len(idx) - 2, 3):
                    c = idx[t:t + 3]
                    faces.append(([pos[i] for i in c],
                                  [(uv[i][0], 1.0 - uv[i][1]) for i in c] if uv else None,
                                  [nrm[i] for i in c] if nrm else None,
                                  3))
        for ch in node.get("children", []):
            visit(ch, m)

    ident = [[1 if i == j else 0 for j in range(4)] for i in range(4)]
    scene = doc["scenes"][doc.get("scene", 0)] if doc.get("scenes") else {"nodes": list(range(len(doc.get("nodes", []))))}
    for ni in scene.get("nodes", []):
        visit(ni, ident)
    return faces, meshes_seen, stats["dup_verts"]


def read_obj(path):
    v, vt, vn, faces, objects = [], [], [], [], 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.split()
            if not parts:
                continue
            tag = parts[0]
            if tag == "v":
                v.append(tuple(float(x) for x in parts[1:4]))
            elif tag == "vt":
                vt.append((float(parts[1]), float(parts[2]) if len(parts) > 2 else 0.0))
            elif tag == "vn":
                vn.append(tuple(float(x) for x in parts[1:4]))
            elif tag in ("o", "g"):
                objects += 1
            elif tag == "f":
                cp, cu, cn = [], [], []
                for c in parts[1:]:
                    s = c.split("/")
                    ix = lambda k, arr: (int(s[k]) - 1 if int(s[k]) > 0 else len(arr) + int(s[k])) \
                        if len(s) > k and s[k] else None
                    pi, ti, nii = ix(0, v), ix(1, vt), ix(2, vn)
                    cp.append(v[pi])
                    cu.append(vt[ti] if ti is not None else None)
                    cn.append(vn[nii] if nii is not None else None)
                uvs = None if any(u is None for u in cu) else cu
                nrms = None if any(n is None for n in cn) else cn
                faces.append((cp, uvs, nrms, len(cp)))
    dup = len(v) - len({key(p) for p in v})  # same position written twice = unwelded
    return faces, max(objects, 1), dup


# ---------------------------------------------------------------- geometry helpers

def to_z_up(p):
    return (p[0], -p[2], p[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def key(p):
    return (round(p[0] / WELD), round(p[1] / WELD), round(p[2] / WELD))


# ---------------------------------------------------------------- checks

def analyse(faces, z_up_input):
    conv = (lambda p: p) if z_up_input else to_z_up
    res = {"ngons": 0, "faces_without_uv": 0, "uv_out_of_range": 0, "degenerate": 0}
    tris = []
    for pos, uv, nrm, n in faces:
        if n > 4:
            res["ngons"] += 1
        if uv is None:
            res["faces_without_uv"] += 1
        else:
            for u, w in uv:
                if u < -UV_EPS or u > 1 + UV_EPS or w < -UV_EPS or w > 1 + UV_EPS:
                    res["uv_out_of_range"] += 1
                    break
        pos = [conv(p) for p in pos]
        for k in range(1, len(pos) - 1):  # fan triangulation
            tris.append(((pos[0], pos[k], pos[k + 1]),
                         (uv[0], uv[k], uv[k + 1]) if uv else None,
                         (nrm[0], nrm[k], nrm[k + 1]) if nrm else None))
    res["tris"] = len(tris)

    # welded topology
    ids, verts = {}, []
    wf, face_keys = [], set()
    dup_faces = 0
    vol6 = 0.0
    for p3, _, _ in tris:
        tri = []
        for p in p3:
            k = key(p)
            if k not in ids:
                ids[k] = len(verts)
                verts.append(p)
            tri.append(ids[k])
        area2 = cross(sub(p3[1], p3[0]), sub(p3[2], p3[0]))
        if len(set(tri)) < 3 or math.sqrt(sum(c * c for c in area2)) / 2 < AREA_EPS:
            res["degenerate"] += 1
            continue
        fk = tuple(sorted(tri))
        if fk in face_keys:
            dup_faces += 1
            continue
        face_keys.add(fk)
        wf.append(tri)
        a, b, c = p3
        vol6 += a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0])
    res["duplicate_faces"] = dup_faces
    res["welded_verts"] = len(verts)

    edges = {}
    for t in wf:
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            e = (min(a, b), max(a, b))
            d = edges.setdefault(e, [0, 0])
            d[0 if a < b else 1] += 1
    boundary = nonmanifold = flipped = 0
    for fwd, back in edges.values():
        n = fwd + back
        if n == 1:
            boundary += 1
        elif n > 2:
            nonmanifold += 1
        elif fwd == 2 or back == 2:
            flipped += 1
    res["boundary_edges"] = boundary
    res["nonmanifold_edges"] = nonmanifold
    res["inconsistent_winding_edges"] = flipped
    res["closed"] = boundary == 0 and nonmanifold == 0
    res["volume_m3"] = vol6 / 6.0

    if verts:
        lo = [min(v[i] for v in verts) for i in range(3)]
        hi = [max(v[i] for v in verts) for i in range(3)]
    else:
        lo = hi = [0, 0, 0]
    res["min"], res["max"] = lo, hi
    res["size"] = [hi[i] - lo[i] for i in range(3)]
    return res


def main():
    ap = argparse.ArgumentParser(prog="check_mesh.py", description="Validate a mesh for the FiveM prop pipeline.")
    ap.add_argument("input")
    ap.add_argument("--max-tris", type=int, help="optional triangle limit; without it the count is only reported")
    ap.add_argument("--allow-open", action="store_true", help="open edges are a warning (flat signs, cards, inflated fronts)")
    ap.add_argument("--allow-uv-tiling", action="store_true",
                    help="UVs outside 0..1 are a warning (repeating PBR materials, scripts/blender/apply_pbr.py)")
    ap.add_argument("--max-size", type=float, help="fail if any side is longer than this (metres)")
    ap.add_argument("--origin-tol", type=float, default=0.01, help="allowed offset of the origin from bottom centre (m)")
    ap.add_argument("--z-up", action="store_true", help="input OBJ is already Z-up")
    ap.add_argument("--json", action="store_true", help="print the result as JSON instead of text")
    a = ap.parse_args()

    ext = os.path.splitext(a.input)[1].lower()
    try:
        if not os.path.isfile(a.input):
            raise ReadError("file not found")
        if ext in (".glb", ".gltf"):
            faces, n_meshes, dup_verts = read_gltf(a.input)
            z_up = False
        elif ext == ".obj":
            faces, n_meshes, dup_verts = read_obj(a.input)
            z_up = a.z_up
        else:
            raise ReadError(f"unsupported type '{ext}' (use .glb, .gltf or .obj)")
        if not faces:
            raise ReadError("no triangles found")
        r = analyse(faces, z_up)
    except (ReadError, OSError, ValueError, KeyError, IndexError, struct.error) as e:
        print(f"ERROR: cannot read {a.input}: {e}", file=sys.stderr)
        sys.exit(2)

    budget = a.max_tris
    rows = []  # (label, value, status)

    def row(label, value, ok, warn=False):
        rows.append((label, value, "OK" if ok else ("WARN" if warn else "FAIL")))

    if budget:
        row("tris", f"{r['tris']} / {budget}", r["tris"] <= budget)
    else:
        rows.append(("tris", f"{r['tris']} (no limit set)", "INFO"))
    if ext == ".obj":
        row("ngons", r["ngons"], r["ngons"] == 0)
    row("degenerate faces", r["degenerate"], r["degenerate"] == 0)
    row("duplicate faces", r["duplicate_faces"], r["duplicate_faces"] == 0)
    open_e, nm_e = r["boundary_edges"], r["nonmanifold_edges"]
    if open_e == 0 and nm_e == 0:
        row("manifold", "yes", True)
    else:
        row("manifold", f"no ({open_e} open, {nm_e} non-manifold edges)",
            False, warn=a.allow_open and nm_e == 0)
    row("winding", "consistent" if r["inconsistent_winding_edges"] == 0
        else f"{r['inconsistent_winding_edges']} flipped edges", r["inconsistent_winding_edges"] == 0)
    if r["closed"]:
        row("normals", "outward" if r["volume_m3"] > 0 else "inside out (negative volume)", r["volume_m3"] > 0)
    else:
        rows.append(("normals", "not checked (mesh is open)", "INFO"))
    if r["faces_without_uv"]:
        row("uv", f"missing on {r['faces_without_uv']} faces", False)
    elif r["uv_out_of_range"]:
        row("uv", f"{r['uv_out_of_range']} faces outside 0..1" + (" (tiling)" if a.allow_uv_tiling else ""),
            False, warn=a.allow_uv_tiling)
    else:
        row("uv", "in 0..1", True)
    # WARN only: wasted memory, not broken geometry. glTF: same pos+UV+normal stored twice;
    # OBJ: same position written twice (mesh not welded).
    row("duplicate verts", dup_verts, dup_verts == 0, warn=True)

    lo, size = r["min"], r["size"]
    cx, cy = (r["min"][0] + r["max"][0]) / 2, (r["min"][1] + r["max"][1]) / 2
    off = max(abs(lo[2]), abs(cx), abs(cy))
    row("origin", "bottom centre" if off <= a.origin_tol
        else f"off by {off:.3f} m (min Z {lo[2]:.3f}, centre X {cx:.3f} Y {cy:.3f})", off <= a.origin_tol)
    if a.max_size:
        row("size limit", f"{max(size):.2f} / {a.max_size:.2f} m", max(size) <= a.max_size)

    failed = any(s == "FAIL" for _, _, s in rows)
    result = "FAIL" if failed else "PASS"

    if a.json:
        print(json.dumps({
            "file": a.input, "result": result,
            "checks": [{"check": l, "value": str(v), "status": s} for l, v, s in rows],
            "dimensions_m": {"x": round(size[0], 4), "y": round(size[1], 4), "z": round(size[2], 4)},
            "height_vs_player_pct": round(size[2] / PED_HEIGHT * 100, 1),
            "stats": {"duplicate_verts": dup_verts, **{k: r[k] for k in ("tris", "welded_verts", "boundary_edges", "nonmanifold_edges",
                                       "inconsistent_winding_edges", "degenerate", "duplicate_faces")}},
            "meshes": n_meshes,
        }, indent=2))
    else:
        for label, value, status in rows:
            print(f"{(label + ': ' + str(value)):<44} {status}")
        print(f"dimensions (m): {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f}  (X x Y x Z)")
        print(f"vs player ({PED_HEIGHT} m): height {size[2] / PED_HEIGHT * 100:.0f}%")
        print(f"RESULT: {result}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
