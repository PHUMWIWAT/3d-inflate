"""Night preview of the lantern post (Eevee): the glass glows with bloom, a warm flickering point light
rides on the lantern bone, and fireflies drift and blink around the lantern while it sways.

    blender -b -P examples/lantern_post/render_lantern.py -- --input out/lantern_post_build/lantern_post_rig.blend \
        --out out/lantern_post_build/night                      # one still
    blender -b -P examples/lantern_post/render_lantern.py -- --input out/lantern_post_build/lantern_post_rig.blend \
        --out out/lantern_post_build/frames --clip lantern_sway --step 2

Preview only. The bloom, the moonlit world and the fireflies here are Blender stand-ins: in game the
glow is the emissive shader plus the Sollumz light, and the fireflies are the lantern_fx particle effect.
Every firefly path and blink has a whole number of cycles per clip, so the GIF loops without a seam.
"""

import argparse
import math
import os
import random
import sys

import bpy
from mathutils import Vector

FIREFLIES = 18


def args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--clip")
    p.add_argument("--step", type=int, default=2)
    p.add_argument("--width", type=int, default=540)
    p.add_argument("--height", type=int, default=720)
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
        tree = bpy.data.node_groups.new("lantern_comp", "CompositorNodeTree")
        scn.compositing_node_group = tree
        rl = tree.nodes.new("CompositorNodeRLayers")
        glare = tree.nodes.new("CompositorNodeGlare")
        out = tree.nodes.new("NodeGroupOutput")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        for name, val in (("Type", "Bloom"), ("Threshold", 0.9), ("Strength", 1.0), ("Size", 0.6)):
            sock = glare.inputs.get(name)
            if sock is not None:
                sock.default_value = val
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], out.inputs[0])
    except Exception as e:
        print(f"note: no bloom ({type(e).__name__}: {e})")


def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, em


def setup(a, arm, bone):
    scn = bpy.context.scene
    set_engine(scn)
    scn.render.resolution_x, scn.render.resolution_y = a.width, a.height
    scn.render.film_transparent = False
    try:
        scn.view_settings.view_transform = "AgX"
        scn.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    world = bpy.data.worlds.new("night")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.022, 0.03, 0.075, 1)
    scn.world = world

    moon = bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN"))
    moon.data.energy = 0.35
    moon.data.color = (0.62, 0.72, 1.0)
    moon.data.angle = math.radians(8)
    moon.rotation_euler = (math.radians(55), 0, math.radians(-35))
    scn.collection.objects.link(moon)

    rim = bpy.data.objects.new("rim", bpy.data.lights.new("rim", "AREA"))
    rim.data.energy = 30
    rim.data.size = 3
    rim.data.color = (0.45, 0.55, 1.0)
    rim.location = (1.5, 3.0, 3.2)
    rim.rotation_euler = (Vector((0, 0, 1.2)) - rim.location).to_track_quat("-Z", "Y").to_euler()
    scn.collection.objects.link(rim)

    # the lantern's own light, on the swinging bone, a gentle candle flicker
    lamp = bpy.data.objects.new("lantern_light", bpy.data.lights.new("lantern_light", "POINT"))
    lamp.data.color = (1.0, 0.6, 0.24)
    lamp.data.shadow_soft_size = 0.06
    lamp.data.use_shadow = False   # it sits inside the closed glass; a game light has no shadow either
    scn.collection.objects.link(lamp)
    pb = arm.pose.bones[bone]
    glass = bpy.data.objects.get("lantern_post_glass")
    centre = (sum((glass.matrix_world @ Vector(c) for c in glass.bound_box), Vector()) / 8) if glass else \
        arm.matrix_world @ pb.head + Vector((0, 0, -0.5))
    lamp.parent = arm
    lamp.parent_type = "BONE"
    lamp.parent_bone = bone
    bpy.context.view_layer.update()
    lamp.matrix_world.translation = centre
    end = 240
    for f in range(0, end + 1, 2):
        t = f / end
        lamp.data.energy = 160 * (1 + 0.07 * math.sin(2 * math.pi * 23 * t) + 0.05 * math.sin(2 * math.pi * 37 * t + 1.1))
        lamp.data.keyframe_insert("energy", frame=f)

    ground = bpy.data.meshes.new("ground")
    ground.from_pydata([(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)])
    gob = bpy.data.objects.new("ground", ground)
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    gb = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Base Color"].default_value = (0.025, 0.03, 0.05, 1)
    gb.inputs["Roughness"].default_value = 0.9
    ground.materials.append(gm)
    scn.collection.objects.link(gob)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 50
    target = Vector((-0.12, 0, 1.5))
    cam.location = target + Vector((1.1, -3.0, 0.25)).normalized() * 5.6
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.collection.objects.link(cam)
    scn.camera = cam
    bloom(scn)
    return scn, centre


def fireflies(centre, end):
    """Small glowing points on looping Lissajous paths round the lantern, each blinking on its own."""
    rnd = random.Random(11)
    for i in range(FIREFLIES):
        mat, em = emit_mat(f"firefly_{i}", (0.78, 1.0, 0.28), 0.0)
        me = bpy.data.meshes.new(f"firefly_{i}")
        import bmesh
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.013)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(mat)
        ob = bpy.data.objects.new(f"firefly_{i}", me)
        bpy.context.scene.collection.objects.link(ob)
        rx, ry, rz = rnd.uniform(0.3, 0.95), rnd.uniform(0.3, 0.9), rnd.uniform(0.15, 0.55)
        fx, fy, fz = rnd.choice((1, 1, 2)), rnd.choice((1, 2)), rnd.choice((1, 2, 3))
        px, py, pz = (rnd.uniform(0, 2 * math.pi) for _ in range(3))
        sgn = rnd.choice((-1, 1))
        blink_n, blink_p = rnd.choice((2, 3, 4, 5)), rnd.uniform(0, 2 * math.pi)
        dz = rnd.uniform(-0.45, 0.3)
        for f in range(0, end + 1, 2):
            t = f / end
            ob.location = centre + Vector((rx * math.cos(sgn * 2 * math.pi * fx * t + px),
                                           ry * math.sin(sgn * 2 * math.pi * fy * t + py),
                                           dz + rz * math.sin(2 * math.pi * fz * t + pz)))
            ob.keyframe_insert("location", frame=f)
            pulse = max(0.0, math.sin(2 * math.pi * blink_n * t + blink_p)) ** 3
            em.inputs["Strength"].default_value = 1.5 + 40 * pulse
            em.inputs["Strength"].keyframe_insert("default_value", frame=f)


def main():
    a = args()
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.input))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    bone = next(b.name for b in arm.data.bones if b.name.endswith("_lantern"))
    scn, centre = setup(a, arm, bone)
    fireflies(centre, 240)
    os.makedirs(a.out, exist_ok=True)
    if not a.clip:
        scn.frame_set(36)
        scn.render.filepath = os.path.join(os.path.abspath(a.out), "still_night.png")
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
