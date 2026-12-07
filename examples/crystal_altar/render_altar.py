"""Render the rigged crystal altar with Eevee and bloom so the purple glow shows.

    blender -b -P examples/crystal_altar/render_altar.py -- --input out/crystal_altar/crystal_altar_rig.blend \
        --out out/crystal_altar/render [--clip altar_spin --step 4] [--size 640]

Without --clip: one still of the rest pose. With --clip: every --step-th frame as <clip>_NNN.png.
A purple point light at the crystal stands in for the in-game Sollumz light (preview only).
"""

import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

PURPLE = (0.70, 0.25, 1.0)


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--clip")
    p.add_argument("--step", type=int, default=4)
    p.add_argument("--size", type=int, default=640)
    return p.parse_args(argv)


def set_engine(scn):
    for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        try:
            scn.render.engine = eng
            return
        except TypeError:
            continue


def bloom(scn):
    try:
        tree = bpy.data.node_groups.new("glow_comp", "CompositorNodeTree")
        scn.compositing_node_group = tree
        rl = tree.nodes.new("CompositorNodeRLayers")
        glare = tree.nodes.new("CompositorNodeGlare")
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        for name, val in (("Type", "Bloom"), ("Threshold", 1.0), ("Strength", 1.0), ("Size", 0.6)):
            sock = glare.inputs.get(name)
            if sock is not None:
                sock.default_value = val
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], out.inputs[0])
    except Exception as e:
        print(f"note: no bloom ({type(e).__name__}: {e})")


def light(scn, name, kind, energy, color, loc, size=1.0, aim=None):
    ob = bpy.data.objects.new(name, bpy.data.lights.new(name, kind))
    ob.data.energy = energy
    ob.data.color = color
    if kind == "AREA":
        ob.data.size = size
    else:
        ob.data.shadow_soft_size = size
    ob.location = loc
    if aim is not None:
        ob.rotation_euler = (Vector(aim) - ob.location).to_track_quat("-Z", "Y").to_euler()
    scn.collection.objects.link(ob)
    return ob


def setup(a):
    scn = bpy.context.scene
    set_engine(scn)
    scn.render.resolution_x = scn.render.resolution_y = a.size
    try:
        scn.view_settings.view_transform = "AgX"
    except TypeError:
        pass
    world = bpy.data.worlds.new("altar_world")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.05, 0.035, 0.09, 1)
    scn.world = world
    light(scn, "key", "AREA", 120, (0.85, 0.85, 1.0), (-2.0, -2.2, 3.2), 3.0, (0, 0, 0.8))
    light(scn, "rim", "AREA", 80, (0.7, 0.55, 1.0), (2.2, 2.0, 2.5), 2.0, (0, 0, 0.9))
    light(scn, "crystal_glow", "POINT", 120, PURPLE, (0, 0, 1.6), 0.15)
    for k in range(4):   # skull-eye bounce on the plinth (preview only)
        a = math.pi / 4 + k * math.pi / 2
        light(scn, f"eye_{k}", "POINT", 4, PURPLE, (math.cos(a) * 0.84, math.sin(a) * 0.84, 0.13), 0.05)

    ground = bpy.data.meshes.new("ground")
    ground.from_pydata([(-8, -8, 0), (8, -8, 0), (8, 8, 0), (-8, 8, 0)], [], [(0, 1, 2, 3)])
    gob = bpy.data.objects.new("ground", ground)
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = \
        (0.06, 0.05, 0.08, 1)
    ground.materials.append(gm)
    scn.collection.objects.link(gob)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 50
    target = Vector((0, 0, 0.85))
    cam.location = target + Vector((1.0, -1.6, 1.0)).normalized() * 5.2
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.collection.objects.link(cam)
    scn.camera = cam
    bloom(scn)
    return scn


def main():
    a = args()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.input))
    scn = setup(a)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if not a.clip:
        scn.render.filepath = os.path.join(out, "still.png")
        bpy.ops.render.render(write_still=True)
        print(f"wrote: {scn.render.filepath}")
        return
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = bpy.data.actions[a.clip]
    end = int(bpy.data.actions[a.clip].frame_range[1])
    for f in range(0, end, a.step):
        scn.frame_set(f)
        scn.render.filepath = os.path.join(out, f"{a.clip}_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"wrote: {a.clip} frames 0..{end - 1} step {a.step} to {out}")


if __name__ == "__main__":
    main()
