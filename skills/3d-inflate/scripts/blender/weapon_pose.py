"""Put an upright model into the FiveM melee weapon pose (references/fivem-weapons.md).

Input: a GLB standing upright (Z up), as image_to_3d_cleanup.py or render-ready props write it.
Output: the same model in the pose of working add-on melee weapons (measured from their .blend
files, which use the Gun_Root / Gun_GripR / Gun_Main_Bone skeleton):
  - the head or tip along +Z (handle below, head above),
  - the wide side (blade width, axe bit, hammer head) along X; the working side towards --edge-to,
  - the handle's axis at x = 0, y = --handle-y (0.023 m in those weapons), the origin at the grip
    height, about 0.1-0.2 m above the butt.
Export it with sollumz_export_ydr.py --weapon-skeleton.

The grip is given as a height above the model's lowest point; its X/Y centre is measured from the
mesh: the middle of the vertices in a thin slab at that height, so the hand lands on the handle's
axis even when the handle is off centre.

    blender -b -P scripts/blender/weapon_pose.py -- --input sword.glb --output sword_weapon.glb \\
        --grip 0.86 --head down --edge none

    --head up|down   which way the head points in the input (+Z or -Z)
    --edge none|+x|-x|+y|-y
                     the input axis the working side faces; it ends up at --edge-to. none =
                     symmetric about the handle (mace, spear, two-edged sword): the input's wide
                     axis (X or Y, whichever is wider at the head) becomes X
    --edge-to +x|-x  where the working side ends (default +x; flip it if a single-edged weapon
                     cuts with its back in game)
    --handle-y       y of the handle axis in the output, metres (default 0.023)
    --slab           half height of the slab that measures the grip centre, metres (default 0.02)

Find the grip height and the head side from a width-by-height profile or a front render: the
handle is the long narrow run; the grip is its middle, or nearer the pommel on a long weapon.
Exit code: 0 = written, 2 = error.
"""
import argparse
import json
import os
import sys

import bpy
from mathutils import Matrix, Vector


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    p.add_argument("--grip", type=float, required=True,
                   help="grip height above the lowest point, metres")
    p.add_argument("--head", choices=["up", "down"], required=True)
    p.add_argument("--edge", choices=["none", "+x", "-x", "+y", "-y"], default="none")
    p.add_argument("--edge-to", choices=["+x", "-x"], default="+x")
    p.add_argument("--handle-y", type=float, default=0.023)
    p.add_argument("--slab", type=float, default=0.02)
    p.add_argument("--json", action="store_true")
    return p.parse_args(argv)


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(2)


AXES = {"+x": Vector((1, 0, 0)), "-x": Vector((-1, 0, 0)),
        "+y": Vector((0, 1, 0)), "-y": Vector((0, -1, 0))}


def main():
    a = parse_args()
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.input))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if not meshes:
        fail("no mesh in the input")
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    zmin = min(p.z for p in pts)
    zmax = max(p.z for p in pts)
    gz = zmin + a.grip
    if not zmin < gz < zmax:
        fail(f"--grip {a.grip} is outside the model (height {zmax - zmin:.3f} m)")
    slab = [p for p in pts if abs(p.z - gz) <= a.slab]
    if not slab:
        fail("no vertices at the grip height; raise --slab")
    grip = Vector(((min(p.x for p in slab) + max(p.x for p in slab)) / 2,
                   (min(p.y for p in slab) + max(p.y for p in slab)) / 2, gz))

    head = Vector((0, 0, 1 if a.head == "up" else -1))
    if a.edge == "none":
        # the wide axis at the head half becomes Z (blade edges up and down)
        far = [p for p in pts if (p.z - gz) * head.z > 0]
        wx = max(p.x for p in far) - min(p.x for p in far)
        wy = max(p.y for p in far) - min(p.y for p in far)
        edge = Vector((1, 0, 0)) if wx >= wy else Vector((0, 1, 0))
    else:
        edge = AXES[a.edge]
    third = head.cross(edge)
    src = Matrix((head, edge, third)).transposed()  # columns: head, edge, head x edge
    ex = Vector((1 if a.edge_to == "+x" else -1, 0, 0))
    up = Vector((0, 0, 1))
    dst = Matrix((up, ex, up.cross(ex))).transposed()  # head -> +Z, edge -> +-X
    rot = (dst @ src.inverted()).to_4x4()
    m = Matrix.Translation((0, a.handle_y, 0)) @ rot @ Matrix.Translation(-grip)
    for o in meshes:
        mw = o.matrix_world.copy()
        o.parent = None
        o.data.transform(m @ mw)
        o.matrix_world = Matrix.Identity(4)
        o.data.update()

    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(a.output), export_format="GLB",
                              use_selection=True, export_yup=True)
    new = [m @ p for p in pts]
    lo = [round(min(p[i] for p in new), 4) for i in range(3)]
    hi = [round(max(p[i] for p in new), 4) for i in range(3)]
    r = {"output": os.path.abspath(a.output), "grip_in_input": [round(v, 4) for v in grip],
         "bounds_min": lo, "bounds_max": hi,
         "reach_m": hi[2], "behind_hand_m": round(-lo[2], 4)}
    if a.json:
        print(json.dumps(r))
    else:
        print(f"wrote {r['output']}")
        print(f"  grip (input coords) {r['grip_in_input']}")
        print(f"  head reaches {r['reach_m']} m along +Z, butt {r['behind_hand_m']} m below the grip")
        print(f"  bounds {lo} .. {hi}")


if __name__ == "__main__":
    main()
