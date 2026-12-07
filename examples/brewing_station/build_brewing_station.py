"""Build a stylised alchemist's brewing station (trestle table with cauldron, book on a lectern,
potion bottles, candle, hourglass, mortar, retort stand, inkwell, quill and papers).

Procedural Blender Python, low poly, every prop its own named part.

Run headless:
    blender -b -P examples/brewing_station/build_brewing_station.py -- out/brewing_station

Writes <out>/brewing_station.blend and <out>/brewing_station.glb (metres, Z up, origin at the
bottom centre, front faces -Y like the scale ped).
"""

import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(ARGV[0] if ARGV else "out/brewing_station")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)

TOP = 0.85  # table surface height (m)


# ---------------------------------------------------------------- materials
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


MATS = {}
HEX = {}


def mat(name, hexcol, rough=0.85, metal=0.0, emit=0.0):
    if name in MATS:
        return MATS[name]
    rgb = tuple(_lin(int(hexcol[i:i + 2], 16) / 255) for i in (0, 2, 4))
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    MATS[name] = m
    HEX[m.name] = hexcol
    return m


WOOD = mat("wood_table", "8a5530")
WOOD_B = mat("wood_table_b", "7a4826")
WOOD_C = mat("wood_table_c", "93603a")
WOOD_DARK = mat("wood_dark", "5e3820")
IRON = mat("iron", "2e2c2b", 0.6, 0.6)
COPPER = mat("copper_pot", "7a4128", 0.55, 0.4)
PATINA = mat("copper_patina", "4f6b45", 0.8)
BREW = mat("brew_green", "7fbf3a", 0.3, emit=0.6)
PARCHMENT = mat("parchment", "e6d3a8")
INK = mat("ink", "3a2a1e")
LEATHER = mat("book_cover", "6b2e22")
RIBBON = mat("ribbon_purple", "7b4fa6")
GLASS = mat("glass_pale", "c9d6d4", 0.15)
POTION_PURPLE = mat("potion_purple", "a457c9", 0.3)
POTION_BLUE = mat("potion_blue", "3f6fd6", 0.3)
POTION_GREEN = mat("potion_green", "9cc44a", 0.3)
POTION_AMBER = mat("potion_amber", "d08a2c", 0.3)
CORK = mat("cork", "a77a4a")
WAX = mat("candle_wax", "efe2bd")
FLAME = mat("candle_flame", "ffb43c", 0.5, emit=8.0)
SAND = mat("sand", "e0b86a")
STONE = mat("stone_mortar", "5b5753", 0.9)
FEATHER = mat("feather", "f2eee6")


# ---------------------------------------------------------------- mesh builder
class Part:
    """Collects shapes in one bmesh; becomes one named object (one part)."""

    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.mats = []

    def _mi(self, m):
        if m not in self.mats:
            self.mats.append(m)
        return self.mats.index(m)

    @staticmethod
    def _xf(loc, rot):
        return Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4()

    def box(self, size, loc=(0, 0, 0), rot=(0, 0, 0), m=WOOD):
        verts = bmesh.ops.create_cube(self.bm, size=1.0)["verts"]
        M = self._xf(loc, rot) @ Matrix.Diagonal((*size, 1))
        bmesh.ops.transform(self.bm, matrix=M, verts=verts)
        i = self._mi(m)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = i
            f.smooth = False

    def cyl(self, r1, r2, h, segs=10, loc=(0, 0, 0), rot=(0, 0, 0), m=WOOD, smooth=True):
        """Cylinder / cone, base at loc, axis along local +Z."""
        verts = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segs,
                                      radius1=r1, radius2=r2, depth=h)["verts"]
        M = self._xf(loc, rot) @ Matrix.Translation((0, 0, h / 2))
        bmesh.ops.transform(self.bm, matrix=M, verts=verts)
        i = self._mi(m)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = i
            f.smooth = smooth and len(f.verts) == 4

    def rod(self, p0, p1, r, segs=6, m=IRON):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        q = Vector((0, 0, 1)).rotation_difference(d.normalized())
        verts = bmesh.ops.create_cone(self.bm, cap_ends=True, segments=segs,
                                      radius1=r, radius2=r, depth=d.length)["verts"]
        M = Matrix.Translation(p0) @ q.to_matrix().to_4x4() @ Matrix.Translation((0, 0, d.length / 2))
        bmesh.ops.transform(self.bm, matrix=M, verts=verts)
        i = self._mi(m)
        for f in {f for v in verts for f in v.link_faces}:
            f.material_index = i
            f.smooth = len(f.verts) == 4

    def lathe(self, prof, segs=12, loc=(0, 0, 0), rot=(0, 0, 0), m=WOOD, mat_of=None, smooth=True):
        """Revolve a (radius, z) profile around Z. r == 0 makes a pole.
        mat_of(z_mid) -> material for that band (optional)."""
        M = self._xf(loc, rot)
        rings = []
        for r, z in prof:
            if r <= 1e-6:
                rings.append([self.bm.verts.new(M @ Vector((0, 0, z)))])
            else:
                rings.append([self.bm.verts.new(M @ Vector((r * math.cos(2 * math.pi * k / segs),
                                                             r * math.sin(2 * math.pi * k / segs), z)))
                              for k in range(segs)])
        for a in range(len(rings) - 1):
            A, B = rings[a], rings[a + 1]
            zmid = (prof[a][1] + prof[a + 1][1]) / 2
            mm = mat_of(zmid) if mat_of else m
            flat = abs(prof[a][1] - prof[a + 1][1]) < 1e-6
            for k in range(segs):
                k2 = (k + 1) % segs
                if len(A) == 1:
                    vs = (A[0], B[k], B[k2])
                elif len(B) == 1:
                    vs = (A[k], A[k2], B[0])
                else:
                    vs = (A[k], A[k2], B[k2], B[k])
                f = self.bm.faces.new(vs)
                f.material_index = self._mi(mm)
                f.smooth = smooth and not flat

    def torus(self, R, r, segs=16, rsegs=6, loc=(0, 0, 0), rot=(0, 0, 0), m=IRON):
        M = self._xf(loc, rot)
        grid = []
        for i in range(segs):
            u = 2 * math.pi * i / segs
            row = []
            for j in range(rsegs):
                v = 2 * math.pi * j / rsegs
                p = Vector(((R + r * math.cos(v)) * math.cos(u),
                            (R + r * math.cos(v)) * math.sin(u), r * math.sin(v)))
                row.append(self.bm.verts.new(M @ p))
            grid.append(row)
        mi = self._mi(m)
        for i in range(segs):
            for j in range(rsegs):
                f = self.bm.faces.new((grid[i][j], grid[(i + 1) % segs][j],
                                       grid[(i + 1) % segs][(j + 1) % rsegs], grid[i][(j + 1) % rsegs]))
                f.material_index = mi
                f.smooth = True

    def build(self, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, bevel=0.0):
        bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces)
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = loc
        ob.rotation_euler = rot
        if bevel:
            md = ob.modifiers.new("bevel", "BEVEL")
            md.width = bevel
            md.segments = 1
            md.limit_method = "ANGLE"
            md.angle_limit = math.radians(50)
            md.harden_normals = False
        bpy.context.view_layer.update()
        if parent is not None:
            ob.parent = parent
            ob.matrix_parent_inverse = parent.matrix_world.inverted()
        return ob


# ---------------------------------------------------------------- table
p = Part("table_top")
plank_w = [0.27, 0.255, 0.265]
mats = [WOOD, WOOD_B, WOOD_C]
y = -0.4
for k, w in enumerate(plank_w):
    cy = y + w / 2
    p.box((1.6 - 0.02 * k, w - 0.006, 0.07), (0.01 * (k - 1), cy, TOP - 0.035 - 0.003 * (k == 1)),
          (0, 0, math.radians((-0.6, 0.4, -0.3)[k])), m=mats[k])
    y += w
table_top = p.build(bevel=0.012)

ROOT = table_top
LEG_X = 0.62
for sx, xs in ((-1, "l"), (1, "r")):
    for sy, ys in ((-1, "f"), (1, "b")):
        top = Vector((sx * LEG_X, sy * 0.21, TOP - 0.06))
        bot = Vector((sx * LEG_X, sy * 0.31, 0.0))
        d = top - bot
        ang = math.atan2(-d.y, d.z)
        p = Part(f"table_leg_{ys}{xs}")
        # leg built around its top joint (pivot where it meets the apron)
        p.box((0.09, 0.09, d.length + 0.02), (0, 0, -(d.length + 0.02) / 2 + 0.01), m=WOOD_B)
        p.build(loc=top, rot=(ang, 0, 0), parent=ROOT, bevel=0.012)
    p = Part(f"table_apron_{xs}")
    p.box((0.075, 0.6, 0.09), (0, 0, 0), m=WOOD_C)
    p.build(loc=(sx * LEG_X, 0, TOP - 0.115), parent=ROOT, bevel=0.01)
    p = Part(f"table_rail_{xs}")
    p.box((0.08, 0.72, 0.075), (0, 0, 0), m=WOOD)
    p.build(loc=(sx * LEG_X, 0, 0.2), parent=ROOT, bevel=0.01)

p = Part("table_stretcher")
p.box((1.42, 0.075, 0.085), (0, 0, 0), m=WOOD_C)
p.box((0.03, 0.03, 0.11), (-0.69, 0, 0.02), m=WOOD_DARK)  # wedge pegs
p.box((0.03, 0.03, 0.11), (0.69, 0, 0.02), m=WOOD_DARK)
p.build(loc=(0, 0, 0.28), parent=ROOT, bevel=0.01)

# ---------------------------------------------------------------- cauldron on iron stand
CX, CY = -0.02, 0.12
p = Part("cauldron_stand")
p.torus(0.212, 0.013, 20, 6, (0, 0, 0.22))
p.torus(0.235, 0.01, 20, 6, (0, 0, 0.06))
for k in range(4):
    a = math.pi / 4 + k * math.pi / 2
    p.rod((0.212 * math.cos(a), 0.212 * math.sin(a), 0.23),
          (0.25 * math.cos(a), 0.25 * math.sin(a), 0.0), 0.013, 6)
    p.box((0.05, 0.05, 0.012), (0.25 * math.cos(a), 0.25 * math.sin(a), 0.006), (0, 0, a), m=IRON)
stand = p.build(loc=(CX, CY, TOP), parent=ROOT)

pot_prof = [(0, 0), (0.1, 0), (0.165, 0.035), (0.2, 0.1), (0.205, 0.15), (0.19, 0.22),
            (0.165, 0.27), (0.158, 0.3), (0.185, 0.312), (0.185, 0.335), (0.15, 0.335),
            (0.142, 0.31), (0.152, 0.265), (0, 0.265)]


def pot_mat(z):
    if z < 0.07:
        return PATINA
    if z > 0.3:
        return IRON
    if z < 0.27 and z > 0.264:
        return BREW
    return COPPER


p = Part("cauldron_pot")
p.lathe(pot_prof, 16, m=COPPER, mat_of=pot_mat)
for s in (-1, 1):
    p.torus(0.035, 0.008, 10, 5, (s * 0.19, 0, 0.28), (math.pi / 2, 0, 0), m=IRON)
# brew bubbles
for bx, by, br in ((0.05, 0.02, 0.025), (-0.06, -0.04, 0.018), (0.0, 0.07, 0.015)):
    p.lathe([(0, -br * 0.3), (br, br * 0.3), (br * 0.6, br * 0.9), (0, br)], 8, (bx, by, 0.265), m=BREW)
pot = p.build(loc=(CX, CY, TOP + 0.085), parent=stand)
pot.rotation_euler = (0, 0, 0)

# ---------------------------------------------------------------- lectern + open book
LX, LY = 0.47, 0.2
TILT = 0.42
p = Part("lectern")
p.box((0.44, 0.3, 0.02), (0, 0.01, 0.01), m=WOOD_DARK)
p.box((0.4, 0.035, 0.16), (0, 0.13, 0.095), m=WOOD_DARK)
p.box((0.03, 0.26, 0.05), (-0.2, 0.0, 0.04), m=WOOD_DARK)
p.box((0.03, 0.26, 0.05), (0.2, 0.0, 0.04), m=WOOD_DARK)
p.box((0.46, 0.33, 0.022), (0, 0, 0.125), (TILT, 0, 0), m=WOOD)
p.box((0.46, 0.025, 0.035), (0, -0.155 * math.cos(TILT) - 0.005, 0.125 - 0.155 * math.sin(TILT) + 0.012),
      (TILT, 0, 0), m=WOOD_DARK)
lectern = p.build(loc=(LX, LY, TOP), parent=ROOT, bevel=0.005)

p = Part("book")
p.box((0.42, 0.29, 0.012), (0, 0, 0.006), m=LEATHER)
for s in (-1, 1):
    p.box((0.195, 0.27, 0.026), (s * 0.1, 0, 0.025), (0, s * math.radians(-5), 0), m=PARCHMENT)
    for j, ln in enumerate((0.12, 0.15, 0.09, 0.13, 0.06)):
        p.box((ln, 0.008, 0.002), (s * 0.1, 0.09 - j * 0.035, 0.039),
              (0, s * math.radians(-5), 0), m=INK)
    # little sketch block on each page
    p.box((0.06, 0.05, 0.002), (s * 0.1, -0.09, 0.039), (0, s * math.radians(-5), 0), m=INK)
p.box((0.014, 0.2, 0.003), (0.035, -0.05, 0.04), m=RIBBON)
off = Vector((0, 0, 0.125)) + Euler((TILT, 0, 0)).to_matrix() @ Vector((0, 0.01, 0.011))
book = p.build(loc=Vector((LX, LY, TOP)) + off, rot=(TILT, 0, 0), parent=lectern)

# ---------------------------------------------------------------- bottles
def bottle(name, prof, liquid_z, liquid, loc, cork_r, cork_z, segs=12):
    p = Part(name)
    p.lathe(prof, segs, mat_of=lambda z: liquid if z < liquid_z else GLASS)
    p.cyl(cork_r, cork_r * 1.15, 0.035, 8, (0, 0, cork_z), m=CORK)
    return p.build(loc=(loc[0], loc[1], TOP), parent=ROOT)


bottle("potion_flask_purple",
       [(0, 0), (0.06, 0.004), (0.092, 0.045), (0.095, 0.09), (0.07, 0.135), (0.028, 0.16),
        (0.024, 0.2), (0.03, 0.205), (0, 0.205)],
       0.115, POTION_PURPLE, (-0.66, 0.02), 0.02, 0.19, 14)
bottle("potion_bottle_green",
       [(0, 0), (0.036, 0), (0.04, 0.02), (0.04, 0.085), (0.02, 0.112), (0.013, 0.118),
        (0.013, 0.15), (0.017, 0.153), (0, 0.153)],
       0.07, POTION_GREEN, (-0.27, 0.05), 0.012, 0.14, 10)

p = Part("potion_bottle_blue")
p.box((0.1, 0.1, 0.085), (0, 0, 0.0425), m=POTION_BLUE)
p.box((0.098, 0.098, 0.04), (0, 0, 0.106), m=GLASS)
p.lathe([(0, 0.124), (0.045, 0.124), (0.02, 0.14), (0.018, 0.17), (0.023, 0.175), (0, 0.175)], 8, m=GLASS)
p.cyl(0.016, 0.019, 0.035, 8, (0, 0, 0.16), m=CORK)
p.build(loc=(0.7, 0.07, TOP), rot=(0, 0, 0.35), parent=ROOT, bevel=0.006)

# ---------------------------------------------------------------- candle stick
p = Part("candle_holder")
p.cyl(0.06, 0.045, 0.02, 10, (0, 0, 0), m=IRON)
p.cyl(0.012, 0.012, 0.19, 6, (0, 0, 0.02), m=IRON)
p.lathe([(0, 0.08), (0.02, 0.09), (0.02, 0.11), (0, 0.12)], 6, m=IRON)
p.cyl(0.02, 0.04, 0.018, 10, (0, 0, 0.205), m=IRON)
holder = p.build(loc=(-0.5, 0.22, TOP), parent=ROOT)
p = Part("candle")
p.cyl(0.022, 0.02, 0.075, 10, (0, 0, 0), m=WAX)
p.lathe([(0, 0.0), (0.028, 0.004), (0.025, 0.012), (0, 0.012)], 10, (0, 0, 0.0), m=WAX)  # wax pool
p.lathe([(0, 0.06), (0.024, 0.062), (0.024, 0.074), (0, 0.076)], 10, (0.004, 0, -0.03), m=WAX)  # drip
p.cyl(0.002, 0.002, 0.015, 4, (0, 0, 0.075), m=INK)
candle = p.build(loc=(-0.5, 0.22, TOP + 0.223), parent=holder)
p = Part("candle_flame")
p.lathe([(0, 0), (0.011, 0.012), (0.009, 0.03), (0, 0.05)], 8, m=FLAME)
p.build(loc=(-0.5, 0.22, TOP + 0.223 + 0.082), parent=candle)

# ---------------------------------------------------------------- hourglass
p = Part("hourglass")
for z in (0, 0.15):
    p.cyl(0.048, 0.048, 0.016, 10, (0, 0, z), m=WOOD_DARK, smooth=False)
for k in range(3):
    a = k * 2 * math.pi / 3 + 0.3
    p.cyl(0.006, 0.006, 0.136, 6, (0.04 * math.cos(a), 0.04 * math.sin(a), 0.015), m=WOOD_DARK)
p.lathe([(0, 0.016), (0.03, 0.017), (0.033, 0.04), (0.006, 0.083), (0.033, 0.126),
         (0.03, 0.149), (0, 0.15)], 10, mat_of=lambda z: SAND if z < 0.04 or 0.115 < z < 0.13 else GLASS)
p.build(loc=(-0.22, -0.2, TOP), rot=(0, 0, 0.4), parent=ROOT)

# ---------------------------------------------------------------- mortar + pestle
p = Part("mortar")
p.lathe([(0, 0), (0.055, 0), (0.075, 0.04), (0.08, 0.075), (0.065, 0.075), (0.055, 0.035), (0, 0.03)],
        12, m=STONE)
mortar = p.build(loc=(0.22, -0.08, TOP), parent=ROOT)
p = Part("pestle")
p.lathe([(0, 0), (0.02, 0.008), (0.018, 0.03), (0.011, 0.06), (0.012, 0.14), (0.0, 0.145)], 8, m=STONE)
p.build(loc=(0.21, -0.07, TOP + 0.035), rot=(0.25, -0.75, 0.3), parent=mortar)

# ---------------------------------------------------------------- retort stand with amber flask
RX, RY = -0.42, -0.02
p = Part("retort_stand")
p.box((0.12, 0.09, 0.015), (0, 0, 0.0075), m=IRON)
p.cyl(0.008, 0.008, 0.36, 6, (-0.035, 0, 0.015), m=IRON)
p.rod((-0.035, 0, 0.27), (0.03, 0, 0.27), 0.007)
p.torus(0.038, 0.007, 12, 5, (0.03, 0, 0.27), m=IRON)
p.rod((-0.035, 0, 0.36), (-0.035, 0.09, 0.4), 0.006)  # crooked top arm
stand2 = p.build(loc=(RX, RY, TOP), parent=ROOT)
p = Part("retort_flask")
p.lathe([(0, 0.2), (0.035, 0.205), (0.05, 0.235), (0.045, 0.27), (0.018, 0.3), (0.011, 0.31),
         (0.011, 0.34), (0, 0.34)], 10, mat_of=lambda z: POTION_AMBER if z < 0.25 else GLASS)
p.rod((0, 0, 0.335), (-0.17, 0.0, 0.23), 0.006, 6, m=GLASS)  # spout bending toward the purple flask
p.build(loc=(RX + 0.03, RY, TOP), parent=stand2)

# ---------------------------------------------------------------- papers, scroll, inkwell, quill
p = Part("paper_sheet_l")
p.box((0.21, 0.28, 0.003), (0, 0, 0.0015), m=PARCHMENT)
for j in range(4):
    p.box((0.14 - 0.02 * (j % 2), 0.006, 0.001), (-0.01, 0.08 - j * 0.04, 0.0035), m=INK)
paper_l = p.build(loc=(-0.5, -0.27, TOP), rot=(0, 0, 0.25), parent=ROOT)

p = Part("scroll")
p.box((0.26, 0.16, 0.003), (0, -0.02, 0.0015), m=PARCHMENT)
p.cyl(0.02, 0.02, 0.26, 10, (-0.13, 0.07, 0.02), (0, math.pi / 2, 0), m=PARCHMENT)
p.cyl(0.014, 0.014, 0.26, 10, (-0.13, -0.1, 0.014), (0, math.pi / 2, 0), m=PARCHMENT)
p.box((0.12, 0.01, 0.001), (0, -0.01, 0.0035), m=INK)
p.box((0.09, 0.01, 0.001), (-0.02, -0.04, 0.0035), m=INK)
p.build(loc=(-0.25, -0.3, TOP), rot=(0, 0, -0.12), parent=ROOT)

p = Part("paper_sheet_r")
p.box((0.24, 0.17, 0.003), (0, 0, 0.0015), m=PARCHMENT)
p.cyl(0.015, 0.015, 0.17, 8, (0.125, -0.085, 0.015), (-math.pi / 2, 0, 0), m=PARCHMENT)
for j in range(3):
    p.box((0.15, 0.006, 0.001), (-0.02, 0.05 - j * 0.035, 0.0035), m=INK)
p.build(loc=(0.48, -0.2, TOP), rot=(0, 0, -0.2), parent=ROOT)

p = Part("inkwell")
p.lathe([(0, 0), (0.03, 0), (0.033, 0.03), (0.015, 0.045), (0.015, 0.055), (0, 0.055)], 10, m=INK)
ink = p.build(loc=(-0.55, -0.3, TOP + 0.003), parent=paper_l)
p = Part("quill")
p.rod((0, 0, 0), (0, 0, 0.2), 0.0025, 4, m=FEATHER)
p.lathe([(0, 0.06), (0.012, 0.1), (0.016, 0.16), (0.008, 0.21), (0, 0.23)], 6, m=FEATHER, smooth=False)
q = p.build(loc=(-0.55, -0.3, TOP + 0.04), rot=(0.35, -0.3, 0), parent=ink)
q.scale = (1, 0.35, 1)  # flatten the vane

# ---------------------------------------------------------------- finish: apply, UVs, save, export
bpy.context.view_layer.update()
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
for o in meshes:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    for md in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=md.name)
    if o.scale != Vector((1, 1, 1)):
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True,
                                       isolate_users=True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-5)
    bpy.ops.object.mode_set(mode="OBJECT")

# ---- palette atlas: one 64x64 texture of colour swatches, every face's UVs on its swatch.
# One material + one texture for the game; the glowing flame and brew stay separate materials
# so the exporter can give them an emissive shader (--emissive candle_flame,brew_green).
GLOW = {FLAME.name, BREW.name}  # compare by name: bpy wrappers are not reliably hashable
cells = [m for m in MATS.values() if m.name not in GLOW]
N, PX = 8, 8
img = bpy.data.images.new("brewing_palette", N * PX, N * PX)
pix = [1.0] * (N * PX * N * PX * 4)
for idx, m in enumerate(cells):
    h = HEX[m.name]
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    cx, cy = idx % N, idx // N
    for yy in range(cy * PX, cy * PX + PX):
        for xx in range(cx * PX, cx * PX + PX):
            o = (yy * N * PX + xx) * 4
            pix[o:o + 3] = rgb
img.pixels = pix
img.filepath_raw = os.path.join(OUT, "brewing_palette.png")
img.file_format = "PNG"
img.save()
img.pack()

pal = bpy.data.materials.new("brewing_palette")
pal.use_nodes = True
nt = pal.node_tree
bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
bsdf.inputs["Roughness"].default_value = 0.8
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = img
tex.interpolation = "Closest"
nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])

D = 0.2 / N
OFFS = [(-D, -D), (D, -D), (D, D), (-D, D)]
for o in meshes:
    me = o.data
    old_mats = list(me.materials)
    new_mats = [pal] + [m for m in old_mats if m.name in GLOW]
    uv = me.uv_layers.new(name="UVMap") if not me.uv_layers else me.uv_layers[0]
    new_index = []
    for poly in me.polygons:
        m = old_mats[poly.material_index]
        if m.name in GLOW:
            centre = (0.5, 0.5)
            new_index.append([x.name for x in new_mats].index(m.name))
        else:
            idx = [c.name for c in cells].index(m.name)
            centre = ((idx % N + 0.5) / N, (idx // N + 0.5) / N)
            new_index.append(0)
        for k, li in enumerate(poly.loop_indices):
            du, dv = OFFS[k % 4]
            uv.data[li].uv = (centre[0] + du, centre[1] + dv)
    me.materials.clear()  # this resets every face to slot 0, so set the indices afterwards
    for m in new_mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", new_index)
    me.update()

# the tilted legs dip below 0 and the props shift the centre: put the bounding box's bottom
# centre at the origin (everything hangs off table_top, so moving it moves the whole set)
bpy.context.view_layer.update()
pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
ROOT.location -= Vector(((min(p.x for p in pts) + max(p.x for p in pts)) / 2,
                         (min(p.y for p in pts) + max(p.y for p in pts)) / 2,
                         min(p.z for p in pts)))
bpy.context.view_layer.update()
tris = sum(sum(len(pl.vertices) - 2 for pl in o.data.polygons) for o in meshes)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "brewing_station.blend"))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "brewing_station.glb"), export_format="GLB",
                          use_selection=False)
print(f"RESULT: {len(meshes)} parts, {tris} tris -> {OUT}")
