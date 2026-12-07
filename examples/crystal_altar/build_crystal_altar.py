"""Build a stylised dark-stone altar with a floating glowing crystal and a floating rune ring.

    blender -b -P examples/crystal_altar/build_crystal_altar.py -- out/crystal_altar

Writes <out>/crystal_altar.glb. Z = 0 is the ground, front = -Y. Parts (origins at their pivots):

    crystal_altar_base      root, origin at bottom centre: stepped round plinth, skulls with
                            glowing eyes, rim spikes, four curved horns
    crystal_altar_pillar    tapered square pillar, origin at its foot, parent: base
    crystal_altar_bowl      spiked, riveted stone bowl, origin at its underside, parent: pillar
    crystal_altar_crystal   floating crystal, origin at its centre, parent: bowl
    crystal_altar_ring      floating rune ring, origin at its centre, parent: bowl

Materials: crystal_altar_stone_dark, _stone_light, _metal, _bone (flat colours) and
crystal_altar_glow (purple emission: crystal, rune ring, skull eyes, socket), exported with
--emissive auto.
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

GLOW = (0.78, 0.22, 1.0)
MATS = {  # name: (base colour sRGB, roughness, metallic)
    "stone_dark": ((0.20, 0.19, 0.26), 0.85, 0.0),
    "stone_light": ((0.52, 0.51, 0.60), 0.8, 0.0),
    "metal": ((0.72, 0.71, 0.78), 0.35, 0.6),
    "bone": ((0.86, 0.84, 0.88), 0.6, 0.0),
}
SCALE = 0.85              # whole prop, applied to every part at finish()
BOWL_Z = 1.15             # underside of the bowl (before SCALE)
RING_Z, CRYSTAL_Z = BOWL_Z + 0.42, BOWL_Z + 0.70


def srgb_to_linear(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mottled(name, col, out_dir, size=64, amount=0.12):
    """Small tileable texture: the colour with soft blotches, so GTA's default.sps has a diffuse map
    (an untextured material would export without one) and the stone does not look plastic."""
    rnd = random.Random(name)
    waves = [(rnd.randint(1, 4), rnd.randint(1, 4), rnd.uniform(0, 6.28)) for _ in range(5)]
    px = []
    for y in range(size):
        for x in range(size):
            u, v = x / size, y / size
            n = sum(math.sin(2 * math.pi * (a * u + b * v) + ph) for a, b, ph in waves) / len(waves)
            n += rnd.uniform(-0.25, 0.25)
            px += [*srgb_to_linear(tuple(min(1.0, max(0.0, c * (1 + amount * n))) for c in col)), 1.0]
    img = bpy.data.images.new(name, size, size)
    img.pixels = px
    img.filepath_raw = os.path.join(out_dir, f"{name}.png")
    img.file_format = "PNG"
    img.save()
    return img


def make_materials(out_dir):
    out = {}
    for key, (col, rough, metal) in MATS.items():
        m = bpy.data.materials.new(f"crystal_altar_{key}")
        m.use_nodes = True
        b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = mottled(f"crystal_altar_{key}", col, out_dir)
        m.node_tree.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough
        b.inputs["Metallic"].default_value = metal
        out[key] = m
    g = bpy.data.materials.new("crystal_altar_glow")
    g.use_nodes = True
    b = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    lin = srgb_to_linear(GLOW)
    b.inputs["Base Color"].default_value = (*lin, 1.0)
    b.inputs["Emission Color"].default_value = (*lin, 1.0)
    b.inputs["Emission Strength"].default_value = 3.0
    b.inputs["Roughness"].default_value = 0.2
    out["glow"] = g
    return out


class Part:
    """One mesh part built from closed primitives in world space; each face gets a material slot."""

    def __init__(self, slots):
        self.bm = bmesh.new()
        self.slots = slots          # list of material keys, index = slot
        self.flat = set()

    def _tag(self, verts, mat, flat=True):
        idx = self.slots.index(mat)
        faces = {f for v in verts for f in v.link_faces}
        for f in faces:
            f.material_index = idx
            f.smooth = not flat
        return faces

    def cyl(self, r0, r1, z0, z1, mat, sides=16, rot=0.0, cx=0.0, cy=0.0, flat=True):
        m = Matrix.Translation((cx, cy, (z0 + z1) / 2)) @ Matrix.Rotation(rot, 4, "Z")
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=sides, radius1=r0, radius2=r1,
                                    depth=z1 - z0, matrix=m)
        return self._tag(res["verts"], mat, flat)

    def cone(self, base, tip, r, mat, sides=6):
        base, tip = Vector(base), Vector(tip)
        d = tip - base
        q = d.normalized().to_track_quat("Z", "Y")
        m = Matrix.Translation((base + tip) / 2) @ q.to_matrix().to_4x4()
        res = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=sides, radius1=r, radius2=0.0,
                                    depth=d.length, matrix=m)
        return self._tag(res["verts"], mat)

    def ico(self, center, scale, mat, subdiv=1, flat=False):
        m = Matrix.Translation(center) @ Matrix.Diagonal((*scale, 1.0))
        res = bmesh.ops.create_icosphere(self.bm, subdivisions=subdiv, radius=1.0, matrix=m)
        return self._tag(res["verts"], mat, flat)

    def prism(self, outline, z0, z1, mat, flat=True):
        """Extrude a closed 2D outline (counter-clockwise, list of (x, y)) from z0 to z1."""
        bot = [self.bm.verts.new((x, y, z0)) for x, y in outline]
        top = [self.bm.verts.new((x, y, z1)) for x, y in outline]
        n = len(outline)
        self.bm.faces.new(list(reversed(bot)))
        self.bm.faces.new(top)
        for i in range(n):
            j = (i + 1) % n
            self.bm.faces.new((bot[i], bot[j], top[j], top[i]))
        return self._tag(bot + top, mat, flat)

    def loft(self, rings, mat, flat=True):
        """Join closed rings of points (same count) bottom -> top, capped."""
        vs = [[self.bm.verts.new(p) for p in r] for r in rings]
        n = len(rings[0])
        self.bm.faces.new(list(reversed(vs[0])))
        self.bm.faces.new(vs[-1])
        for a, b in zip(vs, vs[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.bm.faces.new((a[i], a[j], b[j], b[i]))
        return self._tag([v for r in vs for v in r], mat, flat)

    def horn(self, path, r0, mat, sides=6):
        """Tapered curved tube along `path` (list of points) ending in a sharp tip."""
        rings = []
        for k, p in enumerate(path[:-1]):
            p = Vector(p)
            nxt = Vector(path[k + 1])
            t = (nxt - p).normalized()
            side = t.cross(Vector((0, 0, 1)))
            if side.length < 1e-4:
                side = Vector((1, 0, 0))
            side.normalize()
            up = side.cross(t).normalized()
            r = r0 * (1 - k / (len(path) - 1))
            rings.append([p + (side * math.cos(a) + up * math.sin(a)) * r
                          for a in (2 * math.pi * i / sides for i in range(sides))])
        vs = [[self.bm.verts.new(p) for p in r] for r in rings]
        tip = self.bm.verts.new(path[-1])
        self.bm.faces.new(list(reversed(vs[0])))
        for a, b in zip(vs, vs[1:]):
            for i in range(sides):
                j = (i + 1) % sides
                self.bm.faces.new((a[i], a[j], b[j], b[i]))
        for i in range(sides):
            self.bm.faces.new((vs[-1][i], vs[-1][(i + 1) % sides], tip))
        return self._tag([v for r in vs for v in r] + [tip], mat, flat=False)

    def finish(self, name, mats, origin, parent=None):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        bmesh.ops.scale(self.bm, vec=(SCALE,) * 3, verts=self.bm.verts)
        origin = Vector(origin) * SCALE
        bmesh.ops.translate(self.bm, verts=self.bm.verts, vec=-Vector(origin))
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        for key in self.slots:
            me.materials.append(mats[key])
        uv = me.uv_layers.new(name="UVMap")          # flat colours: a planar map is enough
        for lp in me.loops:
            co = me.vertices[lp.vertex_index].co
            w = co + Vector(origin)
            uv.data[lp.index].uv = (min(0.99, max(0.01, w.x * 0.22 + 0.5)),
                                    min(0.99, max(0.01, (w.y * 0.22 + w.z * 0.25) * 0.8 + 0.3)))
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


# --------------------------------------------------------------------------- parts

def build_base(mats):
    p = Part(["stone_dark", "stone_light", "bone", "glow"])
    p.cyl(0.95, 0.92, 0.0, 0.13, "stone_dark", sides=12, rot=math.pi / 12)
    p.cyl(0.88, 0.86, 0.13, 0.17, "stone_light", sides=12, rot=math.pi / 12)
    p.cyl(0.78, 0.76, 0.17, 0.21, "stone_dark", sides=12, rot=math.pi / 12)
    p.cyl(0.50, 0.48, 0.21, 0.27, "stone_light", sides=8, rot=math.pi / 8)
    # flat wedge spikes on the rim (front, back, sides) pointing outward
    for k in range(4):
        a = k * math.pi / 2 - math.pi / 2
        p.cone(polar(0.84, a, 0.17), polar(1.10, a, 0.13), 0.06, "bone", sides=4)
    # skulls on the diagonals with glowing eyes
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        c = polar(0.90, a, 0.16)
        out = polar(1.0, a)
        side = Vector((-out.y, out.x, 0))
        p.ico(c, (0.085, 0.085, 0.075), "bone", subdiv=2)                         # cranium
        p.ico(c + out * 0.045 - Vector((0, 0, 0.055)), (0.05, 0.05, 0.03), "bone", subdiv=1)  # jaw
        for s in (-1, 1):
            p.ico(c + out * 0.07 + side * 0.03 * s - Vector((0, 0, 0.005)), (0.018, 0.018, 0.016),
                  "glow", subdiv=1)
    # four curved horns rising round the pillar foot, bending inward
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        path = [polar(0.44, a, 0.20), polar(0.50, a, 0.40), polar(0.48, a, 0.58),
                polar(0.40, a, 0.74), polar(0.30, a, 0.84)]
        p.horn(path, 0.085, "bone")
    return p.finish("crystal_altar_base", mats, (0, 0, 0))


def build_pillar(mats, parent):
    p = Part(["stone_dark", "stone_light", "bone"])

    def sq(h, z):
        return [(h, -h, z), (h, h, z), (-h, h, z), (-h, -h, z)]
    p.loft([sq(0.27, 0.27), sq(0.27, 0.33), sq(0.21, 0.36), sq(0.15, 0.80), sq(0.15, 0.92),
            sq(0.21, BOWL_Z - 0.04), sq(0.21, BOWL_Z + 0.02)], "stone_dark")
    p.prism([(0.30, -0.30), (0.30, 0.30), (-0.30, 0.30), (-0.30, -0.30)], 0.27, 0.31, "stone_light")
    # small triangular studs on each face
    for k in range(4):
        a = k * math.pi / 2
        for z, h in ((0.58, 0.18), (1.00, 0.17)):
            p.cone(polar(h - 0.02, a, z), polar(h + 0.05, a, z + 0.02), 0.028, "bone", sides=3)
    return p.finish("crystal_altar_pillar", mats, (0, 0, 0.27), parent)


def build_bowl(mats, parent):
    p = Part(["stone_dark", "stone_light", "metal", "bone", "glow"])
    d = BOWL_Z - 1.0
    p.cyl(0.24, 0.62, d + 1.00, d + 1.10, "stone_dark", sides=16)                 # underside
    p.cyl(0.74, 0.74, d + 1.10, d + 1.26, "metal", sides=24)                      # riveted band
    p.cyl(0.70, 0.66, d + 1.26, d + 1.30, "stone_light", sides=24)                # top stone face
    p.cyl(0.24, 0.20, d + 1.30, d + 1.35, "stone_dark", sides=12)                 # crystal socket
    p.cyl(0.13, 0.12, d + 1.35, d + 1.365, "glow", sides=12)
    for k in range(16):                                                   # rivets
        a = 2 * math.pi * k / 16 + math.pi / 16
        p.ico(polar(0.745, a, d + 1.18), (0.022, 0.022, 0.022), "metal", subdiv=1)
    for k in range(10):                                                   # radial spikes
        a = 2 * math.pi * k / 10
        p.cone(polar(0.70, a, d + 1.18), polar(0.98, a, d + 1.18), 0.04, "bone", sides=6)
    for k in range(5):                                                    # downward fangs
        a = 2 * math.pi * k / 5 + math.pi / 5
        p.cone(polar(0.66, a, d + 1.12), polar(0.60, a, d + 0.94), 0.04, "bone", sides=5)
    return p.finish("crystal_altar_bowl", mats, (0, 0, BOWL_Z), parent)


def build_crystal(mats, parent):
    p = Part(["glow"])
    r, n = 0.12, 6
    ring = lambda z, rr: [tuple(polar(rr, 2 * math.pi * i / n + 0.3, z)) for i in range(n)]
    vs_bot = p.bm.verts.new((0, 0, CRYSTAL_Z - 0.26))
    vs_top = p.bm.verts.new((0, 0, CRYSTAL_Z + 0.36))
    a = [p.bm.verts.new(v) for v in ring(CRYSTAL_Z - 0.10, r)]
    b = [p.bm.verts.new(v) for v in ring(CRYSTAL_Z + 0.14, r * 0.9)]
    for i in range(n):
        j = (i + 1) % n
        p.bm.faces.new((a[j], a[i], vs_bot))
        p.bm.faces.new((a[i], a[j], b[j], b[i]))
        p.bm.faces.new((b[i], b[j], vs_top))
    p._tag(a + b, "glow")
    return p.finish("crystal_altar_crystal", mats, (0, 0, CRYSTAL_Z), parent)


def build_ring(mats, parent):
    p = Part(["glow"])
    z0, z1 = RING_Z - 0.006, RING_Z + 0.006

    def band(r_in, r_out, segs=64):
        """One closed loop with a rectangular section (a flat torus)."""
        sec = [(r_in, z0), (r_out, z0), (r_out, z1), (r_in, z1)]
        loops = [[p.bm.verts.new(polar(r, 2 * math.pi * i / segs, z)) for r, z in sec] for i in range(segs)]
        for i in range(segs):
            a, b = loops[i], loops[(i + 1) % segs]
            for k in range(4):
                m = (k + 1) % 4
                p.bm.faces.new((a[k], a[m], b[m], b[k]))
        p._tag([v for lp in loops for v in lp], "glow")
    band(1.00, 1.03)
    band(0.82, 0.835)

    def place(shape, a, rc=0.915, size=0.045):
        c, t = polar(rc, a), polar(1.0, a + math.pi / 2)
        rad = polar(1.0, a)
        return [tuple((c + rad * x * size + t * y * size).to_tuple()[:2]) for x, y in shape]

    # glyph outlines in a local frame (x = outward, y = along the ring), counter-clockwise
    diamond = [(-1, 0), (0, -0.6), (1, 0), (0, 0.6)]
    bar = [(-1, -0.2), (1, -0.2), (1, 0.2), (-1, 0.2)]
    tri = [(-0.8, -0.8), (0.9, 0), (-0.8, 0.8)]
    glyphs = 14
    for k in range(glyphs):
        a = 2 * math.pi * k / glyphs
        kind = k % 4
        if kind == 0:                      # rune circle: a small ring of 8 bits
            for i in range(8):
                b0, b1 = 2 * math.pi * i / 8, 2 * math.pi * (i + 0.8) / 8
                seg = [(0.75 * math.cos(b0), 0.75 * math.sin(b0)), (1.0 * math.cos(b0), 1.0 * math.sin(b0)),
                       (1.0 * math.cos(b1), 1.0 * math.sin(b1)), (0.75 * math.cos(b1), 0.75 * math.sin(b1))]
                p.prism(place(seg, a), z0, z1, "glow")
        elif kind == 1:
            p.prism(place(diamond, a), z0, z1, "glow")
            p.prism(place(bar, a + 0.06, size=0.03), z0, z1, "glow")
        elif kind == 2:
            p.prism(place(tri, a), z0, z1, "glow")
        else:
            p.prism(place(bar, a - 0.03), z0, z1, "glow")
            p.prism(place(bar, a + 0.03), z0, z1, "glow")
            p.prism(place([(x * 0.5, y * 2.2) for x, y in bar], a, rc=0.94), z0, z1, "glow")
    return p.finish("crystal_altar_ring", mats, (0, 0, RING_Z), parent)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.abspath(argv[0] if argv else "out/crystal_altar")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True)
    mats = make_materials(out)
    base = build_base(mats)
    pillar = build_pillar(mats, base)
    bowl = build_bowl(mats, pillar)
    build_crystal(mats, bowl)
    build_ring(mats, bowl)
    path = os.path.join(out, "crystal_altar.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True)
    tris = sum(len(p.vertices) - 2 for o in bpy.data.objects if o.type == "MESH" for p in o.data.polygons)
    print(f"parts: {len([o for o in bpy.data.objects if o.type == 'MESH'])}, triangles: {tris}")
    print(f"wrote: {path}")


if __name__ == "__main__":
    main()
