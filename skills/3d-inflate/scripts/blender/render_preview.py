"""Render multi-angle preview images of a model (Blender headless).

Usage:
    blender -b -P scripts/blender/render_preview.py -- --input out/logo.glb --out out/preview/
    blender -b -P scripts/blender/render_preview.py -- --input out/chair.glb --out out/preview/ --with-ped
    blender -b -P scripts/blender/render_preview.py -- --input out/chair.glb --out out/turntable/ --turntable 8

--turntable N is the 360-degree check: N views evenly around the model plus a top view, to catch a
model that looks right from the front but is flat, hollow or unfinished from the side, back or top.

Writes one PNG per view (default: front.png, three_quarter.png, side.png, back.png) and prints a
short summary (size in metres, and with --with-ped the size relative to the player).

Input: .glb / .gltf / .obj / .fbx / .stl / .blend (a .blend is opened as is; every visible mesh counts).

--with-ped appends references/scale/player_ped_ref.blend (a 1.818 m player) beside the prop for every
view: on the camera's right, on the same ground (the prop's lowest point), facing the camera. The ped
exists only in this preview run; nothing is saved back to the input file.

Exit code: 0 = rendered, 1 = error (message on stderr).
"""

import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PED = os.path.normpath(os.path.join(SCRIPT_DIR, "..", "..", "references", "scale", "player_ped_ref.blend"))
PED_OBJECT = "player_ped_ref"
PED_HEIGHT = 1.818

# View name -> direction from the target towards the camera (Blender: front is -Y, Z up).
VIEWS = {
    "front": Vector((0, -1, 0.15)),
    "three_quarter": Vector((1, -1, 0.6)),
    "side": Vector((1, 0, 0.15)),
    "back": Vector((0, 1, 0.15)),
    "top": Vector((0, -0.001, 1)),
}


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="render_preview.py")
    p.add_argument("--input", required=True, help="model file (.glb/.gltf/.obj/.fbx/.stl/.blend)")
    p.add_argument("--out", required=True, help="output folder for the PNGs")
    p.add_argument("--views", default="front,three_quarter,side,back",
                   help=f"comma list from: {', '.join(VIEWS)}")
    p.add_argument("--turntable", type=int, default=0, metavar="N",
                   help="360-degree check: render N views evenly around the model "
                        "(turn_000.png, turn_045.png, ...) plus top.png, instead of --views; 8 is usual")
    p.add_argument("--size", type=int, default=768, help="longest image side in pixels")
    p.add_argument("--engine", choices=["workbench", "eevee"], default="workbench",
                   help="workbench = fast, no GPU needed; eevee = materials/textures as in the viewport")
    p.add_argument("--with-ped", action="store_true", help="add the life-size player beside the prop")
    p.add_argument("--ped-path", default=DEFAULT_PED, help="path to player_ped_ref.blend")
    p.add_argument("--ped-gap", type=float, default=0.4, help="metres between prop and ped")
    p.add_argument("--no-ground", action="store_true", help="do not draw the ground plane")
    return p.parse_args(argv)


def load_input(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".stl":
        bpy.ops.wm.stl_import(filepath=path)
    else:
        fail(f"unsupported input type: {ext}")


def mesh_objects():
    return [o for o in bpy.context.scene.objects
            if o.type == "MESH" and o.visible_get() and not o.hide_render]


def world_bounds(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi, pts


def append_ped(path):
    if not os.path.isfile(path):
        fail(f"ped reference not found: {path}")
    with bpy.data.libraries.load(path) as (src, dst):
        if PED_OBJECT not in src.objects:
            fail(f"object '{PED_OBJECT}' not in {path}")
        dst.objects = [PED_OBJECT]
    ped = dst.objects[0]
    bpy.context.scene.collection.objects.link(ped)
    return ped


def camera_basis(direction):
    """Return (forward, right, up) for a camera looking along -direction."""
    d = direction.normalized()
    fwd = -d
    right = fwd.cross(Vector((0, 0, 1)))
    if right.length < 1e-6:  # straight down
        right = Vector((1, 0, 0))
    right.normalize()
    up = right.cross(fwd).normalized()
    return fwd, right, up


def place_ped(ped, prop_pts, ground_z, right, gap):
    """Stand the ped on the camera's right side of the prop, facing the camera."""
    ped.rotation_euler = (0, 0, 0)
    ped.location = (0, 0, 0)
    flat_right = Vector((right.x, right.y, 0))
    if flat_right.length < 1e-6:
        flat_right = Vector((1, 0, 0))
    flat_right.normalize()
    # Ped faces -Y; turn it so it faces the camera (camera direction projected on the ground).
    yaw = math.atan2(flat_right.y, flat_right.x)
    ped.rotation_euler = (0, 0, yaw)
    bpy.context.view_layer.update()
    prop_extent = max(p.dot(flat_right) for p in prop_pts)
    ped_pts = [ped.matrix_world @ Vector(c) for c in ped.bound_box]
    ped_half = -min(p.dot(flat_right) for p in ped_pts)
    centre = sum(prop_pts, Vector()) / len(prop_pts)
    depth_axis = Vector((-flat_right.y, flat_right.x, 0))
    pos = flat_right * (prop_extent + gap + ped_half) + depth_axis * centre.dot(depth_axis)
    ped.location = (pos.x, pos.y, ground_z)
    bpy.context.view_layer.update()


def sync_viewport_colors():
    """Workbench draws material.diffuse_color; importers only set the shader node. Copy it across."""
    for mat in bpy.data.materials:
        tree = mat.node_tree
        if not tree:
            continue
        bsdf = next((n for n in tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf and not bsdf.inputs["Base Color"].is_linked:
            mat.diffuse_color = bsdf.inputs["Base Color"].default_value


def setup_render(engine, size):
    scn = bpy.context.scene
    if scn.world is None:
        scn.world = bpy.data.worlds.new("preview_world")
    scn.world.color = (0.16, 0.16, 0.18)
    if engine == "workbench":
        sync_viewport_colors()
        scn.render.engine = "BLENDER_WORKBENCH"
        sh = scn.display.shading
        sh.light = "STUDIO"
        sh.color_type = "MATERIAL"
        sh.show_shadows = True
        sh.show_cavity = True
        sh.cavity_type = "BOTH"
        sh.show_object_outline = True
    else:
        for name in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
            try:
                scn.render.engine = name
                break
            except TypeError:
                continue
        sun = bpy.data.objects.new("preview_sun", bpy.data.lights.new("preview_sun", "SUN"))
        sun.data.energy = 3.0
        sun.rotation_euler = (math.radians(50), 0, math.radians(30))
        scn.collection.objects.link(sun)
    scn.render.resolution_x = size
    scn.render.resolution_y = size
    scn.render.resolution_percentage = 100
    scn.render.film_transparent = False
    scn.render.image_settings.file_format = "PNG"
    try:
        scn.view_settings.view_transform = "Standard"
    except TypeError:
        pass


def add_ground(ground_z, span):
    bpy.ops.mesh.primitive_plane_add(size=span, location=(0, 0, ground_z - 0.001))
    g = bpy.context.active_object
    g.name = "preview_ground"
    mat = bpy.data.materials.new("preview_ground_mat")
    mat.diffuse_color = (0.42, 0.42, 0.44, 1)
    if mat.node_tree is None:
        mat.use_nodes = True
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (0.42, 0.42, 0.44, 1)
    g.data.materials.append(mat)
    return g


def frame_camera(cam, direction, pts):
    fwd, right, up = camera_basis(direction)
    centre = sum(pts, Vector()) / len(pts)
    xs = [(p - centre).dot(right) for p in pts]
    ys = [(p - centre).dot(up) for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    mid = centre + right * ((max(xs) + min(xs)) / 2) + up * ((max(ys) + min(ys)) / 2)
    radius = max((p - centre).length for p in pts)
    cam.location = mid - fwd * (radius * 3 + 1)
    cam.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = max(w, h, 0.01) * 1.12
    cam.data.clip_end = radius * 10 + 10


def main():
    args = parse_args()
    if not os.path.isfile(args.input):
        fail(f"input not found: {args.input}")
    if args.turntable < 0:
        fail("--turntable must be 0 or more")
    if args.turntable:
        # Clockwise seen from above, starting at the front (-Y): 90 = side (+X), 180 = back (+Y).
        for i in range(args.turntable):
            deg = round(360 * i / args.turntable)
            a = math.radians(deg)
            VIEWS[f"turn_{deg:03d}"] = Vector((math.sin(a), -math.cos(a), 0.3))
        views = [n for n in VIEWS if n.startswith("turn_")] + ["top"]
    else:
        views = [v.strip() for v in args.views.split(",") if v.strip()]
    bad = [v for v in views if v not in VIEWS]
    if bad:
        fail(f"unknown view(s): {', '.join(bad)}")
    os.makedirs(args.out, exist_ok=True)

    load_input(os.path.abspath(args.input))
    props = mesh_objects()
    if not props:
        fail("no visible mesh in the input")
    lo, hi, prop_pts = world_bounds(props)
    size = hi - lo
    ground_z = lo.z

    ped = append_ped(args.ped_path) if args.with_ped else None
    setup_render(args.engine, args.size)

    span = max(size.x, size.y, size.z, PED_HEIGHT if ped else 0) * 8 + 4
    ground = None if args.no_ground else add_ground(ground_z, span)

    cam = bpy.data.objects.new("preview_cam", bpy.data.cameras.new("preview_cam"))
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam

    written = []
    for name in views:
        direction = VIEWS[name]
        _, right, _ = camera_basis(direction)
        frame_pts = list(prop_pts)
        if ped:
            place_ped(ped, prop_pts, ground_z, right, args.ped_gap)
            frame_pts += [ped.matrix_world @ Vector(c) for c in ped.bound_box]
        frame_camera(cam, direction, frame_pts)
        path = os.path.join(os.path.abspath(args.out), f"{name}.png")
        bpy.context.scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        written.append(path)

    print("PREVIEW")
    print(f"input: {args.input}")
    print(f"meshes: {len(props)}")
    print(f"dimensions (m): {size.x:.3f} x {size.y:.3f} x {size.z:.3f}  (X x Y x Z)")
    if ped:
        print(f"vs player ({PED_HEIGHT} m): height {size.z / PED_HEIGHT * 100:.0f}% of the player")
    dims = sorted((size.x, size.y, size.z))
    if dims[2] > 0 and dims[0] / dims[2] < 0.15:
        print(f"warning: thinnest side is {dims[0] / dims[2] * 100:.0f}% of the largest - the model may be "
              "flat; check the side and top views (fine only for signs, cards and stickers)")
    if abs(ground_z) > 0.01:
        print(f"note: lowest point is Z={ground_z:.3f}, not 0 (origin should be at the bottom centre)")
    for p in written:
        print(f"wrote: {p}")
    print("RESULT: OK")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # report a clean error for agents
        fail(f"{type(exc).__name__}: {exc}")
