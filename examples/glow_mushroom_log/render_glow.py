"""Render the rigged mushroom log with Eevee so the glow shows (the workbench previews have none).

    blender -b -P examples/glow_mushroom_log/render_glow.py -- --input out/glow_mushroom_log/mushroom_log_rig.blend \
        --out out/glow_mushroom_log/render [--clip mushroom_idle --step 2] [--light day|dusk] [--size 640]

Without --clip: one still of the rest pose. With --clip: every --step-th frame of that action as
<clip>_NNN.png (join them with ffmpeg into a GIF or video). Preview only: Blender's bloom and the
dusk world are not part of the FiveM export.
"""

import argparse
import math
import os
import sys

import bpy
from mathutils import Vector


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--clip")
    p.add_argument("--step", type=int, default=2)
    p.add_argument("--light", choices=("day", "dusk"), default="dusk")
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
    """Glare (bloom) in the compositor; Blender 5 uses a compositing node group."""
    try:
        tree = bpy.data.node_groups.new("glow_comp", "CompositorNodeTree")
        scn.compositing_node_group = tree
        rl = tree.nodes.new("CompositorNodeRLayers")
        glare = tree.nodes.new("CompositorNodeGlare")
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        for name, val in (("Type", "Bloom"), ("Threshold", 1.0), ("Strength", 0.9), ("Size", 0.55)):
            sock = glare.inputs.get(name)
            if sock is not None:
                sock.default_value = val
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], out.inputs[0])
    except Exception as e:  # older Blender or changed API: render without bloom
        print(f"note: no bloom ({type(e).__name__}: {e})")


def setup(a):
    scn = bpy.context.scene
    set_engine(scn)
    scn.render.resolution_x = scn.render.resolution_y = a.size
    scn.render.film_transparent = False
    try:
        scn.view_settings.view_transform = "AgX"
    except TypeError:
        pass
    world = bpy.data.worlds.new("glow_world")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    dusk = a.light == "dusk"
    bg.inputs["Color"].default_value = (0.035, 0.045, 0.09, 1) if dusk else (0.30, 0.30, 0.30, 1)
    bg.inputs["Strength"].default_value = 1.0
    scn.world = world

    sun = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
    sun.data.energy = 0.6 if dusk else 3.0
    sun.data.color = (0.75, 0.8, 1.0) if dusk else (1.0, 0.97, 0.92)
    sun.data.angle = math.radians(25)
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))
    scn.collection.objects.link(sun)
    fill = bpy.data.objects.new("fill", bpy.data.lights.new("fill", "AREA"))
    fill.data.energy = 25 if dusk else 60
    fill.data.size = 2.0
    fill.data.color = (1.0, 0.75, 0.45) if dusk else (1, 1, 1)
    fill.location = (-1.2, -1.0, 1.4)
    fill.rotation_euler = (Vector((0, 0, 0.4)) - fill.location).to_track_quat("-Z", "Y").to_euler()
    scn.collection.objects.link(fill)
    if dusk:   # warm bounce from the glowing spots onto the log (preview only)
        glow = bpy.data.objects.new("spot_bounce", bpy.data.lights.new("spot_bounce", "POINT"))
        glow.data.energy = 18
        glow.data.color = (1.0, 0.8, 0.4)
        glow.data.shadow_soft_size = 0.4
        glow.location = (-0.1, -0.15, 0.85)
        scn.collection.objects.link(glow)

    ground = bpy.data.meshes.new("ground")
    ground.from_pydata([(-6, -6, 0), (6, -6, 0), (6, 6, 0), (-6, 6, 0)], [], [(0, 1, 2, 3)])
    gob = bpy.data.objects.new("ground", ground)
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    gb = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Base Color"].default_value = (0.05, 0.06, 0.08, 1) if dusk else (0.33, 0.33, 0.33, 1)
    ground.materials.append(gm)
    scn.collection.objects.link(gob)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 50
    target = Vector((0, 0, 0.45))
    cam.location = target + Vector((1.35, -2.1, 0.75)).normalized() * 2.4
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.collection.objects.link(cam)
    scn.camera = cam
    bloom(scn)
    return scn


def main():
    a = args()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.input))
    scn = setup(a)
    os.makedirs(a.out, exist_ok=True)
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    if not a.clip:
        scn.render.filepath = os.path.join(os.path.abspath(a.out), f"still_{a.light}.png")
        bpy.ops.render.render(write_still=True)
        print(f"wrote: {scn.render.filepath}")
        return
    act = bpy.data.actions[a.clip]
    if arm.animation_data is None:
        arm.animation_data_create()
    arm.animation_data.action = act
    end = int(act.frame_range[1])
    for f in range(0, end, a.step):
        scn.frame_set(f)
        scn.render.filepath = os.path.join(os.path.abspath(a.out), f"{a.clip}_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"wrote: {a.clip} frames 0..{end - 1} step {a.step} to {a.out}")


if __name__ == "__main__":
    main()
