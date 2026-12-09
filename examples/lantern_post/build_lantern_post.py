"""Build a realistic hanging lantern post: a hewn wooden post on a stone plinth and a cobbled pad,
an arm with a diagonal brace, iron collar and studs, and an iron carriage lantern with glowing glass
that hangs from a hook on two chain links (it is its own part, pivoting on the hook, so it can sway).

Procedural Blender Python. Materials are CC0 PBR sets from ambientCG (download them first):

    python skills/3d-inflate/scripts/textures/ambientcg.py get Wood049 --out skills/3d-inflate/textures/ambientcg
    python skills/3d-inflate/scripts/textures/ambientcg.py get Metal063 --out skills/3d-inflate/textures/ambientcg
    python skills/3d-inflate/scripts/textures/ambientcg.py get PavingStones138 --out skills/3d-inflate/textures/ambientcg
    python skills/3d-inflate/scripts/textures/ambientcg.py get Rock064 --out skills/3d-inflate/textures/ambientcg

Run headless:
    blender -b -P examples/lantern_post/build_lantern_post.py -- out/lantern_post_build

Writes <out>/lantern_post.blend and <out>/lantern_post.glb (metres, Z up, origin at the bottom centre
of the post, front faces -Y like the scale ped, lantern hangs on the -X side). UVs are made per part
in its own axes, so the wood grain runs along every beam. The glb carries the attach point
ptfx_fireflies (glTF extras) at the lantern's centre for the firefly particles.
"""

import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ROOT_DIR = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SKILL = os.path.join(ROOT_DIR, "skills", "3d-inflate")
sys.path.insert(0, os.path.join(SKILL, "scripts", "blender"))
import apply_pbr  # noqa: E402  (ambientCG material builder)
import ptfx_points  # noqa: E402

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(ARGV[0] if ARGV else os.path.join(ROOT_DIR, "out", "lantern_post_build"))
TEX = os.path.join(SKILL, "textures", "ambientcg")
os.makedirs(OUT, exist_ok=True)
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)

# ---------------------------------------------------------------- dimensions (metres)
POST_W = 0.17            # square post section
H = 2.75                 # underside of the arm = top of the post
ARM_W, ARM_H = 0.13, 0.15
ARM_X0, ARM_X1 = 0.14, -1.06   # arm runs along -X past the post
LX = -0.88               # lantern hangs here (x)
PIVOT = Vector((LX, 0.0, H - 0.05))   # top of the hook ring: the lantern swings about this point
BODY_TOP, BODY_BOT = H - 0.385, H - 0.69
HW_TOP, HW_BOT = 0.125, 0.10           # lantern body half-widths (tapers down like the reference)


# ---------------------------------------------------------------- materials
class Args:  # what apply_pbr.build_material reads
    ao = "multiply"
    normal_strength = 1.0
    max_res = 1024


def pbr(asset, name, darken=None):
    folder = os.path.join(TEX, f"{asset}_1K-JPG")
    meta_path = os.path.join(folder, "material.json")
    if not os.path.isfile(meta_path):
        sys.exit(f"ERROR: {folder} missing: python skills/3d-inflate/scripts/textures/ambientcg.py get {asset} "
                 f"--out skills/3d-inflate/textures/ambientcg")
    import json
    with open(meta_path, encoding="utf-8") as f:
        meta = json.load(f)
    mat = apply_pbr.build_material(folder, meta, Args)
    mat.name = name
    if darken is not None:   # blackened iron from a bright steel scan: scale the colour image
        tex = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.label == "Color")
        src = tex.image
        img = bpy.data.images.new(f"{name}_color", src.size[0], src.size[1])
        px = list(src.pixels[:])
        for i in range(0, len(px), 4):
            px[i] *= darken[0]
            px[i + 1] *= darken[1]
            px[i + 2] *= darken[2]
        img.pixels[:] = px
        img.pack()
        tex.image = img
    return mat


def glass_mat():
    m = bpy.data.materials.new("lantern_post_glass")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    col = (1.0, 0.5, 0.13, 1.0)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = 0.35
    for key in ("Emission Color", "Emission"):
        if key in b.inputs:
            b.inputs[key].default_value = col
            break
    b.inputs["Emission Strength"].default_value = 2.5
    return m


MAT = {
    "wood": pbr("Wood049", "lantern_post_wood"),
    "iron": pbr("Metal063", "lantern_post_iron", darken=(0.34, 0.31, 0.29)),
    "cobble": pbr("PavingStones138", "lantern_post_cobble"),
    "stone": pbr("Rock064", "lantern_post_stone"),
    "glass": glass_mat(),
}
TILE = {"wood": 0.9, "iron": 0.5, "cobble": 1.1, "stone": 0.6, "glass": 1.0}


# ---------------------------------------------------------------- mesh pieces
def uv_local(bm, tile):
    """Per face: project on the plane of its main normal axis, in the piece's own axes, with the
    piece's long axis (local Z) along U, so wood grain follows the beam. Then 1 UV = tile metres."""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for lp in f.loops:
            x, y, z = lp.vert.co
            u, v = ((z, y) if ax == 0 else (z, x) if ax == 1 else (x, y))
            lp[uv].uv = (u / tile, v / tile)


def bevel(bm, width, segments=2):
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=width, segments=segments, profile=0.5,
                    affect="EDGES", clamp_overlap=True)


def piece_box(size, bev=0.0, jitter=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((size[0], size[1], size[2], 1.0)))
    if bev > 0:
        bevel(bm, bev)
    if jitter > 0:   # hand-hewn: small random dents on the long faces
        for v in bm.verts:
            v.co.x += random.uniform(-jitter, jitter)
            v.co.y += random.uniform(-jitter, jitter)
    return bm


def piece_frustum(hw0, hw1, z0, z1, sides=4, rot=math.pi / 4, cap=True):
    """Square (or n-sided) frustum from half-width hw0 at z0 to hw1 at z1."""
    bm = bmesh.new()
    r0, r1 = hw0 * math.sqrt(2) if sides == 4 else hw0, hw1 * math.sqrt(2) if sides == 4 else hw1
    ring0 = [bm.verts.new((r0 * math.cos(rot + 2 * math.pi * i / sides),
                           r0 * math.sin(rot + 2 * math.pi * i / sides), z0)) for i in range(sides)]
    ring1 = [bm.verts.new((r1 * math.cos(rot + 2 * math.pi * i / sides),
                           r1 * math.sin(rot + 2 * math.pi * i / sides), z1)) for i in range(sides)]
    for i in range(sides):
        j = (i + 1) % sides
        bm.faces.new((ring0[i], ring0[j], ring1[j], ring1[i]))
    if cap:
        bm.faces.new(list(reversed(ring0)))
        if hw1 > 1e-5:
            bm.faces.new(ring1)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def piece_ring(hw_in, hw_out, z0, z1):
    """Square frame band (a rail round the lantern or the collar round the post)."""
    bm = bmesh.new()
    pts = lambda hw, z: [bm.verts.new((sx * hw, sy * hw, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    oi, oo, ti, to = pts(hw_in, z0), pts(hw_out, z0), pts(hw_in, z1), pts(hw_out, z1)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((oo[i], oo[j], to[j], to[i]))      # outside
        bm.faces.new((ti[i], ti[j], oi[j], oi[i]))      # inside
        bm.faces.new((to[i], to[j], ti[j], ti[i]))      # top
        bm.faces.new((oi[i], oi[j], oo[j], oo[i]))      # bottom
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def piece_torus(major, minor, seg=16, mseg=6, stretch=1.0):
    """Torus in the XZ plane (a ring hanging from above); stretch > 1 makes a chain link oval."""
    bm = bmesh.new()
    rings = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c = Vector((major * math.cos(a), 0.0, major * math.sin(a) * stretch))
        out = Vector((math.cos(a), 0.0, math.sin(a))).normalized()
        ring = []
        for k in range(mseg):
            b = 2 * math.pi * k / mseg
            ring.append(bm.verts.new(c + out * (minor * math.cos(b)) + Vector((0, minor * math.sin(b), 0))))
        rings.append(ring)
    for i in range(seg):
        for k in range(mseg):
            i2, k2 = (i + 1) % seg, (k + 1) % mseg
            bm.faces.new((rings[i][k], rings[i2][k], rings[i2][k2], rings[i][k2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def piece_sphere(r):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r)
    return bm


def piece_cyl(r, h, seg=12):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    return bm


def bar_matrix(p0, p1):
    """Matrix that puts a piece built along local Z (centred) between p0 and p1."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    rot = d.normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    return Matrix.Translation((p0 + p1) / 2) @ rot, d.length


class Part:
    """One named part: pieces in world space, one material, origin at its pivot."""

    def __init__(self, name, mat):
        self.name, self.mat, self.bm = name, mat, bmesh.new()
        self.bm.loops.layers.uv.verify()

    def add(self, bm, matrix=Matrix.Identity(4), uv=True):
        if uv:
            uv_local(bm, TILE[self.mat])
        bm.transform(matrix)
        me = bpy.data.meshes.new("tmp")
        bm.to_mesh(me)
        bm.free()
        self.bm.from_mesh(me)
        bpy.data.meshes.remove(me)
        return self

    def bar(self, p0, p1, w, d=None, bev=0.0, jitter=0.0):
        m, length = bar_matrix(p0, p1)
        return self.add(piece_box((w, d or w, length), bev, jitter), m)

    def build(self, pivot=(0, 0, 0), parent=None, smooth_angle=35.0):
        pivot = Vector(pivot)
        self.bm.transform(Matrix.Translation(-pivot))
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        me.materials.append(MAT[self.mat])
        for p in me.polygons:
            p.use_smooth = True
        try:
            me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        except AttributeError:
            pass
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = pivot
        if parent is not None:
            ob.parent = parent
            ob.matrix_parent_inverse = parent.matrix_world.inverted()
        bpy.context.view_layer.update()
        return ob


# ---------------------------------------------------------------- ground: cobbled pad and plinth
base = Part("lantern_post_base", "cobble")
base.add(piece_box((1.3, 1.3, 0.07), bev=0.02), Matrix.Translation((0, 0, 0.035)))
ROOT = base.build()

plinth = Part("lantern_post_plinth", "stone")
plinth.add(piece_frustum(0.215, 0.185, 0.06, 0.30), uv=True)
plinth.add(piece_frustum(0.178, 0.15, 0.30, 0.34))   # chamfered cap, inset so no edge is shared
PLINTH = plinth.build(pivot=(0, 0, 0.06), parent=ROOT)

# ---------------------------------------------------------------- wood: post, arm, brace
post = Part("lantern_post_post", "wood")
post.bar((0, 0, 0.28), (0, 0, H + 0.005), POST_W, bev=0.012, jitter=0.002)
POST = post.build(pivot=(0, 0, 0.30), parent=PLINTH)

arm = Part("lantern_post_arm", "wood")
arm.bar((ARM_X0, 0, H + ARM_H / 2), (ARM_X1, 0, H + ARM_H / 2), ARM_W, ARM_H, bev=0.012, jitter=0.002)
ARM = arm.build(pivot=(0, 0, H), parent=POST)

brace = Part("lantern_post_brace", "wood")
B0, B1 = Vector((-POST_W / 2 + 0.03, 0, H - 0.62)), Vector((-0.62, 0, H + 0.03))
brace.bar(B0, B1, 0.1, 0.11, bev=0.01, jitter=0.0015)
BRACE = brace.build(pivot=B0, parent=POST)

# ---------------------------------------------------------------- iron fittings on the post
iron = Part("lantern_post_iron", "iron")
CZ = 1.32
iron.add(piece_ring(POST_W / 2 - 0.004, POST_W / 2 + 0.012, CZ - 0.08, CZ + 0.08))
stud_spots = [(CZ + 0.0, 0.045), (CZ + 0.0, -0.045)]
studs = []
for z, off in stud_spots:            # two pyramid studs on every face of the collar
    for ang in range(4):
        rot = Matrix.Rotation(ang * math.pi / 2, 4, "Z")
        studs.append(rot @ Vector((off, -(POST_W / 2 + 0.012), z)))
for z, x in ((H - 0.20, 0.0), (H - 1.0, 0.0)):   # loose studs down the front of the post
    studs.append(Vector((x, -POST_W / 2, z)))
studs.append(Vector((-0.42, -ARM_W / 2, H + ARM_H / 2)))          # one on the arm
studs.append(Vector(((B0.x + B1.x) / 2, -0.055, (B0.z + B1.z) / 2)))  # and on the brace
for s in studs:
    face_dir = Vector((s.x, s.y, 0)).normalized() if abs(s.y) < 0.01 else Vector((0, -1 if s.y < 0 else 1, 0))
    m, _ = bar_matrix(s - face_dir * 0.004, s + face_dir * 0.016)
    iron.add(piece_frustum(0.016, 0.0, -0.01, 0.01, cap=True), m, uv=True)
# strap over the post top where the arm sits, and a plate under the hook
iron.add(piece_box((POST_W + 0.03, 0.006, 0.34)), Matrix.Translation((0, -ARM_W / 2 - 0.003, H + 0.01)))
iron.add(piece_box((POST_W + 0.03, 0.006, 0.34)), Matrix.Translation((0, ARM_W / 2 + 0.003, H + 0.01)))
iron.add(piece_box((0.09, 0.07, 0.008)), Matrix.Translation((LX, 0, H - 0.004)))
iron.add(piece_cyl(0.007, 0.04), Matrix.Translation((LX, 0, H - 0.024)))
iron.add(piece_torus(0.02, 0.0055), Matrix.Translation((LX, 0, H - 0.066)))  # hook ring
IRON = iron.build(pivot=(0, 0, CZ), parent=POST)

# ---------------------------------------------------------------- the lantern (moves as one bone)
lan = Part("lantern_post_lantern", "iron")
# two chain links, alternating planes, then the lantern's own top ring
lan.add(piece_torus(0.016, 0.0048, stretch=1.7), Matrix.Translation((LX, 0, H - 0.107)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
lan.add(piece_torus(0.016, 0.0048, stretch=1.7), Matrix.Translation((LX, 0, H - 0.152)))
lan.add(piece_torus(0.022, 0.006), Matrix.Translation((LX, 0, H - 0.197)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
# chimney, cap and roof
T = Matrix.Translation((LX, 0, 0))
lan.add(piece_frustum(0.012, 0.045, H - 0.215, H - 0.245, sides=12, rot=0), T)
lan.add(piece_cyl(0.034, 0.055, seg=12), Matrix.Translation((LX, 0, H - 0.27)))
lan.add(piece_frustum(0.165, 0.04, H - 0.37, H - 0.29), T)               # roof
lan.add(piece_box((0.33, 0.33, 0.016), bev=0.004), Matrix.Translation((LX, 0, H - 0.378)))  # eave
# frame: corner posts along the taper and three rails
for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
    lan.bar((LX + sx * HW_BOT, sy * HW_BOT, BODY_BOT - 0.005), (LX + sx * HW_TOP, sy * HW_TOP, BODY_TOP + 0.005), 0.018)
for z0, z1 in ((BODY_BOT, BODY_BOT + 0.024), (H - 0.555, H - 0.535), (BODY_TOP - 0.022, BODY_TOP)):
    t = ((z0 + z1) / 2 - BODY_BOT) / (BODY_TOP - BODY_BOT)
    hw = HW_BOT + (HW_TOP - HW_BOT) * t
    lan.add(piece_ring(hw - 0.004, hw + 0.008, z0, z1), T)
# diamond studs on the middle rail (as on the reference)
for ang in range(4):
    t = ((H - 0.545) - BODY_BOT) / (BODY_TOP - BODY_BOT)
    hw = HW_BOT + (HW_TOP - HW_BOT) * t + 0.008
    rot = Matrix.Rotation(ang * math.pi / 2, 4, "Z")
    c = rot @ Vector((0, -hw, 0))
    m, _ = bar_matrix(Vector((LX, 0, H - 0.545)) + c * 0.98, Vector((LX, 0, H - 0.545)) + c * 1.12)
    lan.add(piece_frustum(0.012, 0.0, -0.008, 0.008), m)
# base plate, skirt and finial
lan.add(piece_box((0.235, 0.235, 0.03), bev=0.005), Matrix.Translation((LX, 0, BODY_BOT - 0.015)))
lan.add(piece_frustum(0.03, 0.095, H - 0.77, BODY_BOT - 0.03), T)
lan.add(piece_sphere(0.019), Matrix.Translation((LX, 0, H - 0.785)))
LANTERN = lan.build(pivot=PIVOT, parent=ARM)

glass = Part("lantern_post_glass", "glass")
glass.add(piece_frustum(HW_BOT - 0.004, HW_TOP - 0.004, BODY_BOT + 0.002, BODY_TOP - 0.002), T)
GLASS = glass.build(pivot=(LX, 0, (BODY_BOT + BODY_TOP) / 2), parent=LANTERN)

# ---------------------------------------------------------------- origin at the bottom centre
# The lantern overhangs on -X, so the post sits a little +X of the model's centre.
bpy.context.view_layer.update()
xs = [(o.matrix_world @ Vector(c)).x for o in bpy.data.objects if o.type == "MESH" for c in o.bound_box]
SHIFT = -(min(xs) + max(xs)) / 2
ROOT.location.x += SHIFT
bpy.context.view_layer.update()
print(f"post at x = {SHIFT:+.3f} m from the origin")

# ---------------------------------------------------------------- firefly attach point (static)
FX = (LX + SHIFT, 0.0, (BODY_BOT + BODY_TOP) / 2)
ptfx_points.add_point("fireflies", FX, effect="lantern_fireflies", dict_name="lantern_fx", scale=1.0, range=60)

# ---------------------------------------------------------------- save
meshes = [o for o in bpy.data.objects if o.type == "MESH"]
tris = 0
for o in meshes:
    o.data.calc_loop_triangles()
    tris += len(o.data.loop_triangles)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "lantern_post.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "lantern_post.glb"), export_format="GLB",
                          use_selection=False, export_extras=True)
lo = [min(v) for v in zip(*[o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box])]
hi = [max(v) for v in zip(*[o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box])]
print(f"size: {hi[0] - lo[0]:.2f} x {hi[1] - lo[1]:.2f} x {hi[2] - lo[2]:.2f} m")
print(f"RESULT: {len(meshes)} parts, {tris} tris -> {OUT}")
