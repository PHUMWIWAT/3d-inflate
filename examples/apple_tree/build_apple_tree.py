"""Build a stylised apple tree with glowing apples, taller than the player.

    blender -b -P examples/apple_tree/build_apple_tree.py -- out/apple_tree

Writes <out>/apple_tree.glb and <out>/apple_tree_atlas.png. Z = 0 is the ground, front = -Y.
Parts (origins at their pivots, parented the way they attach):

    apple_tree_base          root, origin at the ground centre: grassy slab with tufts
    apple_tree_trunk         twisted trunk with root flare, origin at its foot, parent: base
    apple_tree_branch_<k>    curved branch, origin where it leaves the trunk, parent: trunk
                             (k = n, e, s, w for the four that lean out, up for the centre one)
    apple_tree_leaves_<k>    leaf clump, origin on the side that faces its branch, parent: branch
    apple_tree_apple_<nn>    one apple (glowing), origin at the top of its stem, parent: clump

Materials: apple_tree_atlas (leaves, bark, grass: one 128x128 gradient atlas) and apple_tree_glow
(red emission on the apples), exported with --emissive auto.
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

RND = random.Random(7)
GLOW = (1.0, 0.16, 0.10)                  # apple red, sRGB

# Atlas: 8 vertical bands, each a vertical gradient (v = 0 -> c0, v = 1 -> c1), sRGB.
BANDS = [
    ((0.22, 0.48, 0.14), (0.56, 0.82, 0.32)),   # 0 leaf A
    ((0.27, 0.52, 0.12), (0.64, 0.86, 0.30)),   # 1 leaf B (yellower)
    ((0.18, 0.43, 0.16), (0.46, 0.74, 0.33)),   # 2 leaf C (cooler)
    ((0.14, 0.33, 0.10), (0.28, 0.52, 0.17)),   # 3 clump core
    ((0.42, 0.23, 0.11), (0.66, 0.41, 0.21)),   # 4 bark (dark foot -> warm top)
    ((0.30, 0.16, 0.07), (0.48, 0.28, 0.13)),   # 5 bark dark (stems, ridges)
    ((0.25, 0.45, 0.14), (0.47, 0.68, 0.25)),   # 6 grass top / tufts
    ((0.26, 0.20, 0.11), (0.32, 0.42, 0.16)),   # 7 soil side
]


def band_u(k, t=0.5):
    """u inside band k (t 0..1 across the band, kept off the edges)."""
    return (k + 0.2 + 0.6 * t) / len(BANDS)


def srgb_to_linear(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def make_atlas(out_dir, size=128):
    rnd = random.Random(3)
    px = []
    bw = size // len(BANDS)
    for y in range(size):
        v = (y + 0.5) / size
        for x in range(size):
            c0, c1 = BANDS[min(len(BANDS) - 1, x // bw)]
            n = 1 + rnd.uniform(-0.05, 0.05)
            px += [*srgb_to_linear(tuple(min(1.0, (a + (b - a) * v) * n) for a, b in zip(c0, c1))), 1.0]
    img = bpy.data.images.new("apple_tree_atlas", size, size)
    img.pixels = px
    img.filepath_raw = os.path.join(out_dir, "apple_tree_atlas.png")
    img.file_format = "PNG"
    img.save()
    return img


def make_materials(out_dir):
    m = bpy.data.materials.new("apple_tree_atlas")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = m.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = make_atlas(out_dir)
    tex.interpolation = "Closest"
    m.node_tree.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    g = bpy.data.materials.new("apple_tree_glow")
    g.use_nodes = True
    b = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin = srgb_to_linear(GLOW)
    b.inputs["Base Color"].default_value = (*lin, 1.0)
    b.inputs["Emission Color"].default_value = (*lin, 1.0)
    b.inputs["Emission Strength"].default_value = 1.6
    b.inputs["Roughness"].default_value = 0.35
    return {"atlas": m, "glow": g}


class Part:
    """One mesh part built in world space. Faces carry a material slot and per-loop UVs."""

    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.slots = ["atlas", "glow"]

    def face(self, verts, uvs, mat="atlas", smooth=True):
        f = self.bm.faces.new(verts)
        f.material_index = self.slots.index(mat)
        f.smooth = smooth
        for lp, uv in zip(f.loops, uvs):
            lp[self.uv].uv = uv
        return f

    def tube(self, rings, band, v0=0.05, v1=0.95, cap=True, mat="atlas"):
        """Join closed rings (same count) bottom -> top; v runs along the tube."""
        vs = [[self.bm.verts.new(p) for p in r] for r in rings]
        n = len(rings[0])
        last = len(rings) - 1
        for k, (a, b) in enumerate(zip(vs, vs[1:])):
            va, vb = v0 + (v1 - v0) * k / last, v0 + (v1 - v0) * (k + 1) / last
            for i in range(n):
                j = (i + 1) % n
                ua, ub = band_u(band, i / n), band_u(band, (i + 1) / n)
                self.face((a[i], a[j], b[j], b[i]), [(ua, va), (ub, va), (ub, vb), (ua, vb)], mat)
        if cap:
            u = band_u(band)
            self.face(list(reversed(vs[0])), [(u, v0)] * n, mat)
            self.face(vs[-1], [(u, v1)] * n, mat)

    def blob(self, center, radii, band, subdiv=2, jitter=0.0, v_range=(0.1, 0.6), mat="atlas"):
        """Ico-sphere, scaled; v follows height (dark underside, lighter top)."""
        tmp = bmesh.new()
        bmesh.ops.create_icosphere(tmp, subdivisions=subdiv, radius=1.0)
        new = {}
        for v in tmp.verts:
            d = v.co.normalized() * (1 + RND.uniform(-jitter, jitter))
            new[v] = self.bm.verts.new(Vector(center) + Vector((d.x * radii[0], d.y * radii[1], d.z * radii[2])))
        for f in tmp.faces:
            vs = [new[v] for v in f.verts]
            uvs = [(band_u(band, 0.3 + 0.4 * RND.random()),
                    v_range[0] + (v_range[1] - v_range[0]) * (v.co.z * 0.5 + 0.5)) for v in f.verts]
            self.face(vs, uvs, mat)
        tmp.free()

    def leaf(self, base, direction, normal, length, width, band, lift=0.045):
        """Pointed leaf with a raised mid-rib on top and a flat back: closed, 6 tris."""
        d = direction.normalized()
        w = normal.cross(d).normalized()
        n = d.cross(w).normalized()
        if n.dot(normal) < 0:
            n = -n
        b = self.bm.verts.new(base)
        t = self.bm.verts.new(base + d * length)
        mid = base + d * length * 0.42
        l = self.bm.verts.new(mid + w * width / 2 - n * 0.01)
        r = self.bm.verts.new(mid - w * width / 2 - n * 0.01)
        top = self.bm.verts.new(mid + n * lift)
        u = band_u(band, RND.random())
        uv = {b: (u, 0.12), t: (u, 0.95), l: (u, 0.5), r: (u, 0.5), top: (u, 0.8)}
        for tri in ((b, l, top), (l, t, top), (t, r, top), (r, b, top), (l, b, t), (t, b, r)):
            self.face(tri, [uv[v] for v in tri], smooth=False)

    def finish(self, name, mats, origin, parent=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        bmesh.ops.translate(self.bm, verts=self.bm.verts, vec=-Vector(origin))
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for key in self.slots:
            me.materials.append(mats[key])
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = origin
        if parent is not None:
            bpy.context.view_layer.update()
            ob.parent = parent
            ob.matrix_parent_inverse = parent.matrix_world.inverted()
        return ob


def polar(r, a, z=0.0):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def frame(t):
    """Two unit vectors perpendicular to the direction t."""
    side = t.cross(Vector((0, 0, 1)))
    if side.length < 1e-4:
        side = Vector((1, 0, 0))
    side.normalize()
    return side, side.cross(t).normalized()


def ring_along(path, radii, sides, wobble=None):
    rings = []
    for k, p in enumerate(path):
        p = Vector(p)
        t = (Vector(path[min(k + 1, len(path) - 1)]) - Vector(path[max(k - 1, 0)])).normalized()
        side, up = frame(t)
        ring = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            r = radii[k] * (wobble(k, a) if wobble else 1.0)
            ring.append(p + (side * math.cos(a) + up * math.sin(a)) * r)
        rings.append(ring)
    return rings


# --------------------------------------------------------------------------- layout

TRUNK_TOP = 1.85
# branch name: (azimuth deg, end point); every branch starts inside the trunk top
BRANCHES = {
    "n": polar(1.00, math.radians(80), 2.75),
    "e": polar(1.05, math.radians(-15), 2.70),
    "s": polar(1.00, math.radians(-100), 2.65),
    "w": polar(1.05, math.radians(170), 2.75),
    "up": Vector((0.10, 0.05, 3.45)),
}
# clump name: (centre, radius); bottom ring, middle ring, crown
CLUMPS = {}
for k in range(6):
    a = math.radians(-90 + 60 * k + 8)
    CLUMPS[f"low{k}"] = (polar(1.38, a, 2.95), 0.82)
for k in range(3):
    a = math.radians(-60 + 120 * k)
    CLUMPS[f"mid{k}"] = (polar(0.72, a, 3.70), 0.86)
CLUMPS["top"] = (Vector((0.05, 0.0, 4.30)), 0.78)
APPLES_PER = {"low0": 2, "low1": 2, "low2": 1, "low3": 2, "low4": 1, "low5": 2,
              "mid0": 2, "mid1": 1, "mid2": 2, "top": 1}


# --------------------------------------------------------------------------- parts

def build_base(mats):
    p = Part()
    n = 14
    outline = [(1.25 + RND.uniform(-0.08, 0.08)) for _ in range(n)]
    rings = []
    for z, s in ((0.0, 1.0), (0.07, 1.0), (0.10, 0.96)):
        rings.append([polar(outline[i] * s, 2 * math.pi * i / n, z) for i in range(n)])
    vs = [[p.bm.verts.new(q) for q in r] for r in rings]
    for k, (a, b) in enumerate(zip(vs, vs[1:])):
        band = 7 if k == 0 else 6
        for i in range(n):
            j = (i + 1) % n
            p.face((a[i], a[j], b[j], b[i]), [(band_u(band, 0.3), 0.2), (band_u(band, 0.7), 0.2),
                                               (band_u(band, 0.7), 0.6), (band_u(band, 0.3), 0.6)])
    p.face(list(reversed(vs[0])), [(band_u(7), 0.1)] * n)
    p.face(vs[-1], [(band_u(6, 0.2 + 0.6 * RND.random()), 0.45) for _ in range(n)])
    # grass tufts: three or four leaning blades each
    for k in range(9):
        a = 2 * math.pi * k / 9 + RND.uniform(-0.2, 0.2)
        c = polar(RND.uniform(0.55, 1.05), a, 0.09)
        for b in range(RND.choice((3, 4))):
            ang = RND.uniform(0, 2 * math.pi)
            lean = polar(RND.uniform(0.04, 0.09), ang)
            h = RND.uniform(0.16, 0.26)
            side = polar(0.025, ang + math.pi / 2)
            base0 = c + polar(0.02, ang)
            v0 = p.bm.verts.new(base0 - side)
            v1 = p.bm.verts.new(base0 + side)
            v2 = p.bm.verts.new(base0 + lean + Vector((0, 0, h)))
            v3 = p.bm.verts.new(base0 - polar(0.03, ang) + Vector((0, 0, 0.02)))
            u = band_u(6, RND.random())
            for tri in ((v0, v1, v2), (v1, v3, v2), (v3, v0, v2), (v0, v3, v1)):
                p.face(tri, [(u, 0.3 if v is not v2 else 0.95) for v in tri], smooth=False)
    return p.finish("apple_tree_base", mats, (0, 0, 0))


def build_trunk(mats, parent):
    p = Part()
    sides = 12
    zs = [0.02, 0.12, 0.30, 0.55, 0.85, 1.20, 1.55, 1.85, TRUNK_TOP + 0.15]
    path = [Vector((0.03 * math.sin(z * 1.7), 0.02 * math.sin(z * 2.3 + 1), z)) for z in zs]
    radii = [0.50, 0.40, 0.33, 0.30, 0.285, 0.275, 0.27, 0.29, 0.31]

    def wobble(k, a):
        flare = max(0.0, 1 - zs[k] / 0.6)                       # five roots at the foot
        twist = zs[k] * 0.9
        lobes = max(0.0, math.cos(5 * (a + twist))) ** 2
        ridge = 0.06 * math.cos(7 * (a + twist * 1.3))          # bark ridges higher up
        return 1 + 0.55 * flare * lobes + ridge * (1 - flare)
    p.tube(ring_along(path, radii, sides, wobble), band=4, v0=0.05, v1=0.95)
    return p.finish("apple_tree_trunk", mats, (0, 0, 0.12), parent)


def branch_path(name):
    end = BRANCHES[name]
    start = Vector((0, 0, TRUNK_TOP - 0.15))
    out = Vector((end.x, end.y, 0))
    mid = start + out * 0.55 + Vector((0, 0, (end.z - start.z) * 0.25))
    pts = []
    for i in range(6):
        t = i / 5
        pts.append(start * (1 - t) ** 2 + mid * 2 * t * (1 - t) + end * t * t)  # quadratic curve
    return pts


def build_branch(mats, parent, name):
    p = Part()
    path = branch_path(name)
    r0 = 0.19 if name != "up" else 0.17
    radii = [r0 * (1 - 0.6 * i / (len(path) - 1)) for i in range(len(path))]
    p.tube(ring_along(path, radii, 8), band=4, v0=0.75, v1=0.95)
    return p.finish(f"apple_tree_branch_{name}", mats, path[0], parent)


def nearest_branch(c):
    return min(BRANCHES, key=lambda b: (BRANCHES[b] - c).length)


def clump_pivot(c, r, branch):
    """Point on the clump's lower side, toward its branch end."""
    to = (BRANCHES[branch] - c)
    to.z = min(to.z, -0.3 * to.length)
    return c + to.normalized() * r * 0.55


def fibonacci(n):
    g = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        rr = math.sqrt(1 - z * z)
        yield Vector((math.cos(g * i) * rr, math.sin(g * i) * rr, z))


def build_clump(mats, parent, name, c, r, branch):
    p = Part()
    sq = 0.82                                       # clumps are a little flatter than round
    p.blob(c, (r * 0.86, r * 0.86, r * 0.86 * sq), band=3, subdiv=2, jitter=0.06)
    count = int(150 * (r / 0.8) ** 2)
    rot = RND.uniform(0, 6.28)
    for d in fibonacci(count):
        d = Matrix.Rotation(rot, 3, "Z") @ d
        if d.z < -0.75:
            continue
        n = Vector((d.x, d.y, d.z / sq)).normalized()
        base = c + Vector((d.x * r * 0.80, d.y * r * 0.80, d.z * r * 0.80 * sq))
        down = Vector((0, 0, -1)) - n * (-n.z)
        if down.length < 0.2:                       # near the top: any direction round the top
            down = polar(1.0, RND.uniform(0, 6.28))
        down.normalize()
        tilt = math.radians(RND.uniform(10, 24))
        direction = down * math.cos(tilt) + n * math.sin(tilt)
        direction = Matrix.Rotation(RND.uniform(-0.35, 0.35), 3, n) @ direction
        s = RND.uniform(0.85, 1.15) * (r / 0.82)
        p.leaf(base, direction, n, 0.33 * s, 0.22 * s, RND.choice((0, 0, 1, 2)))
    return p.finish(f"apple_tree_leaves_{name}", mats, clump_pivot(c, r, branch), parent)


def apple_spots(c, r, k, n):
    """n points on the clump's outer side, spread round it (no tops, no bottoms)."""
    out = Vector((c.x, c.y, 0))
    a0 = math.atan2(out.y, out.x) if out.length > 0.1 else RND.uniform(0, 6.28)
    spots = []
    for i in range(n):
        a = a0 + (i - (n - 1) / 2) * 1.1 + RND.uniform(-0.25, 0.25)
        el = math.radians(RND.uniform(-28, 8))
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        spots.append(c + Vector((d.x * r * 0.93, d.y * r * 0.93, d.z * r * 0.93 * 0.82)))
    return spots


def build_apple(mats, parent, idx, pos):
    """Apple from a lathe profile with a dimple, a stem and a small leaf. Origin = stem top."""
    p = Part()
    R = 0.135
    prof = [(0.0, -0.80), (0.42, -0.86), (0.78, -0.60), (0.98, -0.15), (0.96, 0.30),
            (0.78, 0.68), (0.42, 0.82), (0.16, 0.66), (0.0, 0.58)]
    sides = 12
    rings = []
    for x, z in prof[1:-1]:
        rings.append([pos + Vector((math.cos(2 * math.pi * i / sides) * x * R,
                                    math.sin(2 * math.pi * i / sides) * x * R, z * R)) for i in range(sides)])
    vs = [[p.bm.verts.new(q) for q in rr] for rr in rings]
    bot = p.bm.verts.new(pos + Vector((0, 0, prof[0][1] * R)))
    top = p.bm.verts.new(pos + Vector((0, 0, prof[-1][1] * R)))
    uv = (0.5, 0.5)                                  # glow material: no texture
    for a, b in zip(vs, vs[1:]):
        for i in range(sides):
            j = (i + 1) % sides
            p.face((a[i], a[j], b[j], b[i]), [uv] * 4, mat="glow")
    for i in range(sides):
        j = (i + 1) % sides
        p.face((vs[0][j], vs[0][i], bot), [uv] * 3, mat="glow")
        p.face((vs[-1][i], vs[-1][j], top), [uv] * 3, mat="glow")
    # stem: a thin bent tube from the dimple up
    lean = polar(0.03, RND.uniform(0, 6.28))
    stem_pts = [pos + Vector((0, 0, 0.52 * R)), pos + Vector((0, 0, 0.95 * R)) + lean * 0.5,
                pos + Vector((0, 0, 1.30 * R)) + lean]
    p.tube(ring_along(stem_pts, [0.012, 0.011, 0.009], 5), band=5)
    # a leaf on the stem
    leaf_dir = (lean.normalized() + Vector((0, 0, 0.35))).normalized()
    p.leaf(stem_pts[1], leaf_dir, Vector((0, 0, 1)), 0.11, 0.06, 1, lift=0.012)
    return p.finish(f"apple_tree_apple_{idx:02d}", mats, stem_pts[-1], parent)


def recentre(base):
    """Shift the whole tree so its bounding box is centred on X/Y = 0 and rests on Z = 0
    (the canopy is not quite symmetric). The base keeps its origin at the world origin."""
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ v.co for o in bpy.data.objects if o.type == "MESH" for v in o.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    off = Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))
    kids = [(c, c.matrix_world.copy()) for c in base.children]
    base.data.transform(off)
    for c, mw in kids:
        c.matrix_world = off @ mw
    bpy.context.view_layer.update()


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.abspath(argv[0] if argv else "out/apple_tree")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True)
    mats = make_materials(out)
    base = build_base(mats)
    trunk = build_trunk(mats, base)
    branches = {b: build_branch(mats, trunk, b) for b in BRANCHES}
    idx = 0
    for name, (c, r) in CLUMPS.items():
        b = nearest_branch(c)
        clump = build_clump(mats, branches[b], name, c, r, b)
        for pos in apple_spots(c, r, name, APPLES_PER.get(name, 0)):
            build_apple(mats, clump, idx, pos)
            idx += 1
    recentre(base)
    path = os.path.join(out, "apple_tree.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    tris = sum(len(p.vertices) - 2 for o in meshes for p in o.data.polygons)
    print(f"parts: {len(meshes)}, apples: {idx}, triangles: {tris}")
    print(f"wrote: {path}")


if __name__ == "__main__":
    main()
