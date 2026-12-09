"""Preview the brewing station's particle attach points: Blender particles stand in for the steam at
every ptfx_* empty, rendered with Cycles to numbered PNG frames for a GIF.

    blender -b -P examples/brewing_station/render_ptfx_preview.py -- \
        --input out/brewing_station/brewing_station_ptfx.glb --out out/brewing_station/ptfx_frames
    python examples/brewing_station/make_gif.py out/brewing_station/ptfx_frames examples/brewing_station/preview/ptfx_steam.gif

PREVIEW ONLY: this is Blender's particle system imitating steam to show where and how big the effect
sits. In game the steam is GTA V's own core/ent_amb_steam, started by the generated FiveM resource.
Each point's emitter size, speed and particle size follow its `scale` property.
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
    p.add_argument("--input", required=True, help=".glb with ptfx_* empties (add_ptfx_points.py)")
    p.add_argument("--out", required=True, help="folder for frame_NNN.png")
    p.add_argument("--size", type=int, default=480)
    p.add_argument("--frames", type=int, default=48, help="frames to render (after a warm-up)")
    p.add_argument("--warmup", type=int, default=90, help="simulated frames before the first render")
    p.add_argument("--samples", type=int, default=24)
    return p.parse_args(argv)


def set_engine(scn, samples):
    # Cycles: the steam fades by particle age (Particle Info node), which Eevee does not provide
    scn.render.engine = "CYCLES"
    scn.cycles.samples = samples
    scn.cycles.use_denoising = True
    scn.cycles.max_bounces = 4
    scn.cycles.transparent_max_bounces = 64


def steam_material(tint):
    m = bpy.data.materials.new("preview_steam")
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    info = nt.nodes.new("ShaderNodeParticleInfo")
    div = nt.nodes.new("ShaderNodeMath")
    div.operation = "DIVIDE"
    nt.links.new(info.outputs["Age"], div.inputs[0])
    nt.links.new(info.outputs["Lifetime"], div.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")       # opacity over life: fade in, linger, fade out
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, (0, 0, 0, 1)
    els[1].position, els[1].color = 1.0, (0, 0, 0, 1)
    for pos, v in ((0.15, 0.09), (0.5, 0.05)):
        e = els.new(pos)
        e.color = (v, v, v, 1)
    nt.links.new(div.outputs[0], ramp.inputs[0])
    transp = nt.nodes.new("ShaderNodeBsdfTransparent")
    bsdf = nt.nodes.new("ShaderNodeBsdfDiffuse")
    bsdf.inputs["Color"].default_value = (*tint, 1)
    emit = nt.nodes.new("ShaderNodeEmission")
    emit.inputs["Color"].default_value = (*tint, 1)
    emit.inputs["Strength"].default_value = 0.35
    add = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(bsdf.outputs[0], add.inputs[0])
    nt.links.new(emit.outputs[0], add.inputs[1])
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(transp.outputs[0], mix.inputs[1])
    nt.links.new(add.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, attr, val)
        except (AttributeError, TypeError):
            pass
    try:
        m.use_transparency_overlap = True
    except AttributeError:
        pass
    return m


def emitter(point, scale, puff, mat, seed, last_frame):
    r = 0.25 * scale
    bpy.ops.mesh.primitive_circle_add(vertices=12, radius=r, fill_type="NGON",
                                      location=point.matrix_world.translation)
    em = bpy.context.active_object
    em.name = f"emit_{point.name}"
    em.rotation_euler = point.matrix_world.to_euler()
    em.hide_render = False
    em.show_instancer_for_render = False
    ps = em.modifiers.new("steam", "PARTICLE_SYSTEM").particle_system
    s = ps.settings
    # Blender spreads `count` evenly over frame_start..frame_end: set it from a rate per frame
    s.frame_start, s.frame_end = 1, last_frame
    s.count = int((1.5 + 5 * scale) * last_frame)
    s.lifetime, s.lifetime_random = 60, 0.4
    s.emit_from = "FACE"
    s.normal_factor = 0.4 * scale + 0.05
    s.factor_random = 0.25 * scale + 0.02
    s.brownian_factor = 0.6 * scale + 0.05
    s.effector_weights.gravity = 0.0
    s.drag_factor = 0.15
    s.render_type = "OBJECT"
    s.instance_object = puff
    s.particle_size = 0.35 * scale + 0.02
    s.size_random = 0.5
    s.use_rotations = True
    s.rotation_mode = "NOR"
    s.phase_factor_random = 2.0
    ps.seed = seed
    em.data.materials.append(mat)
    return em


def setup(a):
    scn = bpy.context.scene
    set_engine(scn, a.samples)
    scn.render.resolution_x = scn.render.resolution_y = a.size
    scn.render.film_transparent = False
    try:
        scn.view_settings.view_transform = "AgX"
    except TypeError:
        pass
    world = bpy.data.worlds.new("preview_world")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.32, 0.32, 0.33, 1)
    scn.world = world
    sun = bpy.data.objects.new("key", bpy.data.lights.new("key", "SUN"))
    sun.data.energy = 3.2
    sun.data.angle = math.radians(20)
    sun.rotation_euler = (math.radians(48), 0, math.radians(35))
    scn.collection.objects.link(sun)
    ground = bpy.data.meshes.new("ground")
    ground.from_pydata([(-8, -8, 0), (8, -8, 0), (8, 8, 0), (-8, 8, 0)], [], [(0, 1, 2, 3)])
    gob = bpy.data.objects.new("ground", ground)
    gm = bpy.data.materials.new("ground")
    gm.use_nodes = True
    next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = \
        (0.36, 0.36, 0.37, 1)
    ground.materials.append(gm)
    scn.collection.objects.link(gob)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 50
    target = Vector((0, 0.05, 1.05))
    cam.location = target + Vector((1.25, -2.0, 0.95)).normalized() * 3.3
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    scn.collection.objects.link(cam)
    scn.camera = cam
    return scn


def main():
    a = args()
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.input))
    points = [o for o in bpy.data.objects if o.type == "EMPTY" and o.name.lower().startswith("ptfx")]
    if not points:
        sys.exit("no ptfx_* empties in the input")
    scn = setup(a)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0, location=(0, 0, -50))
    puff = bpy.context.active_object
    puff.name = "steam_puff"
    mat = steam_material((0.93, 0.97, 0.92))
    puff.data.materials.append(mat)
    for i, p in enumerate(sorted(points, key=lambda o: o.name)):
        scale = float(p.get("scale", 1.0))
        emitter(p, scale, puff, mat, seed=7 + i, last_frame=a.warmup + a.frames)
        print(f"emitter at {p.name}: {tuple(round(v, 3) for v in p.matrix_world.translation)} scale {scale}")
    # the source sphere stays renderable (hiding it would hide its particle copies too): it sits
    # under the ground at z = -50, out of the camera's view
    os.makedirs(a.out, exist_ok=True)
    scn.frame_start, scn.frame_end = 1, a.warmup + a.frames
    for f in range(1, a.warmup + 1):      # simulate in order so the particle cache fills
        scn.frame_set(f)
    for k, f in enumerate(range(a.warmup + 1, a.warmup + a.frames + 1)):
        scn.frame_set(f)
        scn.render.filepath = os.path.join(os.path.abspath(a.out), f"frame_{k:03d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"wrote {a.frames} frames to {a.out}")


if __name__ == "__main__":
    main()
