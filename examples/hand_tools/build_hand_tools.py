"""Build four hand-held hard-surface props with the skill's hardsurface helpers:
a fixed-blade knife, a claw hammer, a combination wrench and a generic (unbranded) pistol.

Shows the weapon/tool recipe: trace side-view outlines -> extrude (or grind a blade, revolve,
sweep) -> boolean holes and slots -> chamfer + smooth-by-angle + weighted normals -> palette atlas.

Run headless:
    blender -b -P examples/hand_tools/build_hand_tools.py -- out/hand_tools

Writes, into <out>:
    <tool>.glb for each tool, lying flat on the ground (origin at the bottom centre, metres, Z up)
    hand_tools_lineup.glb with all four side by side, hand_tools.blend, hand_tools_palette.png
The grip point of each tool (where the hand holds it), in the exported file's coordinates, is
printed so it can be used as the offset for AttachEntityToEntity.
"""

import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "skills", "3d-inflate", "scripts", "blender"))
import hardsurface as hs  # noqa: E402

ARGV = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = os.path.abspath(ARGV[0] if ARGV else "out/hand_tools")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)


# ---------------------------------------------------------------- materials
def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


COLOURS = {}


def mat(name, hexcol, rough=0.6, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    rgb = tuple(_lin(int(hexcol[i:i + 2], 16) / 255) for i in (0, 2, 4))
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    m.diffuse_color = (*rgb, 1)
    COLOURS[m.name] = hexcol
    return m


BLADE = mat("steel_bright", "b9bec4", 0.3, 1.0)
STEEL = mat("steel_dark", "55595e", 0.45, 1.0)
CHROME = mat("chrome", "d4d8dc", 0.2, 1.0)
POLYMER = mat("polymer_black", "26282b", 0.7)
RUBBER = mat("rubber_red", "a3342b", 0.9)
WOOD = mat("wood_hickory", "b27c4a", 0.8)
CORD = mat("paracord_olive", "5b6345", 0.9)

TOOLS = {}  # name -> (parts, grip point in build coordinates)


def tool(name, parts, grip):
    root = parts[0]
    for p in parts[1:]:
        p.parent = root
    TOOLS[name] = (parts, Vector(grip))


# ================================================================ knife
# Side view: blade points +X, spine up (+Z), the guard sits at x = 0.
blade_pts = [(0.000, -0.016), (0.060, -0.019), (0.118, -0.017), (0.150, -0.010), (0.172, 0.004),
             (0.152, 0.009), (0.122, 0.013), (0.000, 0.013)]
k_blade = hs.blade("knife_blade", blade_pts, spine=0.0045, edge_idx=[0, 1, 2, 3, 4, 5], grind=0.008,
                   mat=BLADE)
hs.finish(k_blade, bevel=0.0004, angle=35)

k_guard = hs.profile_prism("knife_guard", hs.rounded_rect_pts(-0.009, -0.024, 0.0, 0.020, 0.003, 2),
                           0.020, mat=STEEL)
hs.finish(k_guard, bevel=0.0012, segments=2)

handle_pts = [(-0.009, -0.016), (-0.025, -0.019), (-0.036, -0.015), (-0.048, -0.019), (-0.060, -0.015),
              (-0.072, -0.019), (-0.084, -0.015), (-0.100, -0.017), (-0.116, -0.018), (-0.126, -0.014),
              (-0.126, 0.012), (-0.112, 0.015), (-0.070, 0.013), (-0.030, 0.012), (-0.009, 0.012)]
k_handle = hs.profile_prism("knife_handle", handle_pts, 0.024, mat=CORD)
hs.finish(k_handle, bevel=0.006, segments=3, angle=20)

k_pommel = hs.profile_prism("knife_pommel", hs.rounded_rect_pts(-0.138, -0.018, -0.124, 0.016, 0.004, 2),
                            0.022, mat=STEEL)
lanyard = hs.lathe("lanyard_hole", [(0.0045, -0.02), (0.0045, 0.02)], 10,
                   matrix=Matrix.Translation((-0.131, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
hs.boolean(k_pommel, lanyard)
hs.finish(k_pommel, bevel=0.0015, segments=2)
tool("knife", [k_handle, k_blade, k_guard, k_pommel], grip=(-0.065, 0, 0))


# ================================================================ claw hammer
# Side view: handle along +Z, striking face points +X, claw points -X.
# Round-ish handles: revolve the width profile, then squash it to an oval (Y scale 0.72).
OVAL = Matrix.Diagonal((1.0, 0.72, 1.0, 1.0))
h_handle = hs.lathe("hammer_handle", [(0.0, 0.0), (0.0150, 0.0), (0.0172, 0.006), (0.0175, 0.05),
                                      (0.0145, 0.15), (0.0115, 0.25), (0.0125, 0.300), (0.0, 0.300)],
                    12, mat=WOOD, matrix=OVAL)
hs.finish(h_handle, bevel=0.0, angle=40)

h_grip = hs.lathe("hammer_grip", [(0.0, -0.004), (0.0170, -0.004), (0.0195, 0.003), (0.0200, 0.05),
                                  (0.0182, 0.105), (0.0160, 0.118), (0.0, 0.118)],
                  12, mat=RUBBER, matrix=OVAL)
hs.finish(h_grip, bevel=0.0, angle=40)

head_pts = [(0.036, 0.294), (0.036, 0.330), (0.012, 0.335), (-0.015, 0.337), (-0.036, 0.333),
            (-0.056, 0.320), (-0.072, 0.302), (-0.083, 0.284), (-0.069, 0.289), (-0.050, 0.299),
            (-0.032, 0.302), (-0.014, 0.296), (0.012, 0.292)]
h_head = hs.profile_prism("hammer_head", head_pts, 0.024, mat=STEEL)
claw_v = hs.profile_prism("claw_split", [(-0.035, 0.30), (-0.090, 0.27), (-0.090, 0.345), (-0.055, 0.345)],
                          0.006)
hs.boolean(h_head, claw_v)
hs.finish(h_head, bevel=0.0018, segments=1)

h_face = hs.lathe("hammer_face", [(0.0, 0.0), (0.0125, 0.0), (0.0148, 0.003), (0.0148, 0.020),
                                  (0.0130, 0.026), (0.0, 0.0265)], 16, mat=CHROME,
                  matrix=Matrix.Translation((0.033, 0, 0.313)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
hs.finish(h_face, bevel=0.0, angle=40)
tool("claw_hammer", [h_handle, h_grip, h_head, h_face], grip=(0, 0, 0.06))


# ================================================================ combination wrench
# Side view (flat face towards the camera): ring end at -X, open end at +X.
w_body = hs.profile_prism("wrench", [(-0.080, -0.0085), (0.080, -0.0085), (0.080, 0.0085), (-0.080, 0.0085)],
                          0.0065, mat=CHROME)
ring = hs.profile_prism("ring_end", hs.circle_pts(0.0165, 24, cx=-0.088), 0.0085)
jaw = hs.profile_prism("open_end", hs.circle_pts(0.0195, 24, cx=0.090), 0.0075)
hs.boolean(w_body, ring, "UNION")
hs.boolean(w_body, jaw, "UNION")
hs.boolean(w_body, hs.profile_prism("ring_hole", hs.circle_pts(0.0095, 12, cx=-0.088, start=math.pi / 12),
                                    0.02))
# open jaw: a parallel slot (flat-to-flat 13 mm) from the jaw centre outwards, tilted 15 degrees,
# with a round throat. Rotate around the jaw centre, not the slot's own centre.
JAW = Vector((0.090, 0, 0.0))
TILT = Matrix.Rotation(math.radians(-15), 4, "Y")
slot = hs.box("jaw_slot", (0.040, 0.02, 0.0130), loc=JAW + TILT @ Vector((0.020, 0, 0)), rot=TILT)
hs.boolean(w_body, slot)
hs.boolean(w_body, hs.profile_prism("jaw_throat", hs.circle_pts(0.0068, 16, cx=JAW.x, cz=JAW.z), 0.02))
hs.finish(w_body, bevel=0.0010, segments=1)
tool("wrench", [w_body], grip=(-0.02, 0, 0))


# ================================================================ pistol (generic, no real model)
# Side view: muzzle points +X, slide on top.
p_slide = hs.profile_prism("pistol_slide",
                           [(-0.090, 0.095), (0.095, 0.095), (0.095, 0.118), (0.088, 0.125),
                            (-0.085, 0.125), (-0.090, 0.120)], 0.024, mat=STEEL)
serr = []
for i in range(7):
    x = -0.080 + i * 0.0055
    for side in (-1, 1):
        serr.append(hs.box("serration", (0.0022, 0.004, 0.024), loc=(x, side * 0.0125, 0.111)))
hs.boolean(p_slide, hs.join("serrations", serr))
hs.boolean(p_slide, hs.box("ejection_port", (0.034, 0.010, 0.012), loc=(0.020, 0.010, 0.121)))
hs.boolean(p_slide, hs.lathe("bore", [(0.0048, 0.07), (0.0048, 0.11)], 12,
                             matrix=Matrix.Translation((0, 0, 0.108)) @ Matrix.Rotation(math.pi / 2, 4, "Y")))
hs.finish(p_slide, bevel=0.0012, segments=2)

p_frame = hs.profile_prism("pistol_frame",
                           [(0.088, 0.0955), (0.088, 0.083), (0.030, 0.081), (0.032, 0.060), (0.024, 0.050),
                            (-0.012, 0.050), (-0.020, 0.035), (-0.034, -0.020), (-0.036, -0.028),
                            (-0.074, -0.028), (-0.077, -0.020), (-0.068, 0.040), (-0.072, 0.070),
                            (-0.088, 0.086), (-0.090, 0.0955)], 0.022, mat=POLYMER)
guard_hole = hs.profile_prism("guard_hole", [(0.0245, 0.0765), (0.026, 0.063), (0.019, 0.0565),
                                             (-0.006, 0.0565), (-0.0125, 0.064), (-0.012, 0.0765)], 0.04)
hs.boolean(p_frame, guard_hole)
hs.finish(p_frame, bevel=0.0015, segments=2)

p_grip = hs.profile_prism("pistol_grip_panel", [(-0.022, 0.034), (-0.0345, -0.017), (-0.0715, -0.017),
                                                 (-0.0645, 0.040), (-0.030, 0.045)], 0.026, mat=RUBBER)
hs.finish(p_grip, bevel=0.003, segments=2)
p_trigger = hs.profile_prism("pistol_trigger", [(0.004, 0.0805), (0.0085, 0.070), (0.0065, 0.062),
                                                (0.000, 0.058), (0.0025, 0.066), (-0.001, 0.0785)],
                             0.006, mat=STEEL)
hs.finish(p_trigger, bevel=0.0008)
p_mag = hs.box("pistol_mag_base", (0.044, 0.025, 0.006), loc=(-0.0555, 0, -0.030), mat=POLYMER)
hs.finish(p_mag, bevel=0.0015, segments=2)
# sights sink 1 mm into the slide so the chamfer never leaves a gap
p_front = hs.box("pistol_sight_front", (0.005, 0.004, 0.0055), loc=(0.084, 0, 0.1262), mat=STEEL)
p_rear = hs.box("pistol_sight_rear", (0.007, 0.018, 0.0055), loc=(-0.080, 0, 0.1262), mat=STEEL)
hs.boolean(p_rear, hs.box("rear_notch", (0.01, 0.0035, 0.004), loc=(-0.080, 0, 0.1292)))
for s in (p_front, p_rear):
    hs.finish(s, bevel=0.0007)
tool("pistol", [p_frame, p_slide, p_grip, p_trigger, p_mag, p_front, p_rear], grip=(-0.052, 0, 0.02))


# ================================================================ lay flat, atlas, export
LAY = Matrix.Rotation(math.pi / 2, 4, "X")  # side view -> lying on its side (thickness becomes Z)
all_parts = [p for parts, _ in TOOLS.values() for p in parts]
hs.palette_atlas(all_parts, COLOURS, os.path.join(OUT, "hand_tools_palette.png"), name="hand_tools_palette")

# ---- weapon pose (for add-on weapons, see references/fivem-weapons.md): origin at the grip point,
# pointing +X, working side (blade edge, hammer face) towards -Z. Exported as <tool>_weapon.glb.
POSE = {"claw_hammer": Matrix.Rotation(math.pi / 2, 4, "Y")}  # handle +Z -> +X, face +X -> -Z
for name, (parts, grip) in TOOLS.items():
    m = POSE.get(name, Matrix.Identity(4)) @ Matrix.Translation(-grip)
    hs.transform(parts, m)
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + "_weapon.glb"), export_format="GLB",
                              use_selection=True)
    hs.transform(parts, m.inverted())

report = []
for name, (parts, grip) in TOOLS.items():
    hs.transform(parts, LAY)
    pts = [v.co for p in parts for v in p.data.vertices]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    shift = Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z))
    hs.transform(parts, shift)
    g = shift @ LAY @ grip
    report.append((name, hi - lo, hs.tris(parts), g))
    bpy.ops.object.select_all(action="DESELECT")
    for p in parts:
        p.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, name + ".glb"), export_format="GLB",
                              use_selection=True)

x = 0.0
for name, (parts, _) in TOOLS.items():
    size = next(r[1] for r in report if r[0] == name)
    parts[0].location.y = x + size.y / 2
    x += size.y + 0.06
bpy.context.view_layer.update()
mid = x / 2 - 0.03
for parts, _ in TOOLS.values():
    parts[0].location.y -= mid
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "hand_tools_lineup.glb"), export_format="GLB",
                          use_selection=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "hand_tools.blend"))

for name, size, t, g in report:
    print(f"RESULT {name}: {size.x:.3f} x {size.y:.3f} x {size.z:.3f} m, {t} tris, "
          f"grip ({g.x:.3f}, {g.y:.3f}, {g.z:.3f})")
print("RESULT: OK ->", OUT)
