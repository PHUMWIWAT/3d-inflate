"""Render the rigged apple tree with Eevee and bloom so the apple glow shows.

    blender -b -P examples/apple_tree/render_tree.py -- --input out/apple_tree/apple_tree_rig.blend \
        --out out/apple_tree/render [--light day|dusk] [--clip tree_idle --step 4] [--size 640]

Without --clip: one still of the rest pose (still_<light>.png). With --clip: every --step-th frame as
<clip>_NNN.png. Small red point lights on the apple bones stand in for the in-game Sollumz lights
(preview only); they swing with the apples.
"""

import argparse
import os
import sys

import bpy
from mathutils import Vector

RED = (1.0, 0.25, 0.15)
APPLE_DROP = 0.22         # apple centre below the stem top (bone head), metres


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--light", choices=("day", "dusk"), default="dusk")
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


def bloom(scn, strength):
    try:
        tree = bpy.data.node_groups.new("glow_comp", "CompositorNodeTree")
        scn.compositing_node_group = tree
        rl = tree.nodes.new("CompositorNodeRLayers")
        glare = tree.nodes.new("CompositorNodeGlare")
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        for name, val in (("Type", "Bloom"), ("Threshold", 1.0), ("Strength", strength), ("Size", 0.6)):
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
    elif kind != "SUN":
        ob.data.shadow_soft_size = size
    ob.location = loc
    if aim is not None:
        ob.rotation_euler = (Vector(aim) - ob.location).to_track_quat("-Z", "Y").to_euler()
    scn.collection.objects.link(ob)
    return ob


def apple_lights(scn, arm, energy):
    """A point light at every apple, parented to the apple's bone so it swings with it."""
    for b in arm.data.bones:
        if "_apple_" not in b.name:
            continue
        head = arm.matrix_world @ b.head_local
        ob = light(scn, f"glow_{b.name}", "POINT", energy, RED, head - Vector((0, 0, APPLE_DROP)), 0.1)
        ob.data.use_shadow = False        # it sits inside the apple; the game light has no shadow either
        want = ob.matrix_world.copy()
        ob.parent = arm
        ob.parent_type = "BONE"
        ob.parent_bone = b.name
        bpy.context.view_layer.update()
        ob.matrix_world = want


def setup(a):
    scn = bpy.context.scene
    set_engine(scn)
    scn.render.resolution_x = scn.render.resolution_y = a.size
    try:
        scn.view_settings.view_transform = "AgX"
    except TypeError:
        pass
    world = bpy.data.worlds.new("tree_world")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if a.light == "day":
        bg.inputs["Color"].default_value = (0.55, 0.56, 0.58, 1)
        bg.inputs["Strength"].default_value = 0.9
        light(scn, "sun", "SUN", 3.5, (1.0, 0.96, 0.9), (0, 0, 10), aim=(-3, 4, 0))
        apple_lights(scn, arm, 5)
        ground_col, strength = (0.55, 0.56, 0.58, 1), 0.4
    else:
        bg.inputs["Color"].default_value = (0.03, 0.035, 0.07, 1)
        light(scn, "moon", "AREA", 260, (0.55, 0.65, 1.0), (-4.0, -4.5, 7.0), 5.0, (0, 0, 2.5))
        light(scn, "rim", "AREA", 160, (0.5, 0.55, 0.9), (4.5, 4.0, 5.0), 4.0, (0, 0, 2.8))
        apple_lights(scn, arm, 18)
        ground_col, strength = (0.05, 0.06, 0.08, 1), 1.0
    scn.world = world

    ground = bpy.data.meshes.new("ground")
    ground.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
    gob = bpy.data.objects.new("ground", ground)
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = ground_col
    ground.materials.append(gm)
    scn.collection.objects.link(gob)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 50
    target = Vector((0, 0, 2.35))
    cam.location = target + Vector((0.55, -1.6, 0.35)).normalized() * 11.5
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.collection.objects.link(cam)
    scn.camera = cam
    bloom(scn, strength)
    return scn, arm


def main():
    a = args()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.input))
    scn, arm = setup(a)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    if not a.clip:
        scn.render.filepath = os.path.join(out, f"still_{a.light}.png")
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
