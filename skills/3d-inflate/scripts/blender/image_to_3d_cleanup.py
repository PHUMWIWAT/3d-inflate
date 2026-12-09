"""Make a generated (image-to-3D) model ready for the FiveM pipeline.

Image-to-3D services (Tripo, Hunyuan3D, Hyper3D Rodin, Meshy, ...) return one dense, fused,
textured mesh at an arbitrary scale and facing, often with a messy texture atlas. This script,
run inside Blender, turns that into a game-ready GLB:

1. imports the file (.glb / .gltf / .obj / .fbx), joins every mesh into one object and applies
   all transforms (parents and empties are dropped);
2. rotates it about Z (--rotate-z) so its front faces -Y;
3. welds split vertices, deletes loose geometry and zero-area faces, caps small open holes
   (--fill-holes) and fixes normals;
4. scales it to a real size in metres (--height-m / --width-m / --depth-m) and puts the origin
   at the bottom centre (lowest point at Z = 0, centred in X/Y);
5. lowers the triangle count to --max-tris (collapse decimate), optionally after a voxel
   remesh (--remesh) that makes the shell watertight;
6. textures: either keeps the original UVs and textures (shrunk to --texture-size), or with
   --rebake makes clean new UVs and bakes the original look (base colour, plus a tangent
   normal map unless --no-normal-map) from the dense mesh onto the low one, in Cycles;
7. optionally splits the result: --split loose = one object per disconnected piece; --split groups
   = pieces closer than --group-gap joined into one object each (a weapon whose head and shaft are
   separate pieces stays one object), named <name>_NN from left to right as seen from the front;
8. writes the GLB and prints a summary (add --json for machine-readable output).

A sheet with several objects (a weapon set, a prop collection) is cut first with --extract-groups:
it does steps 1-3, splits into groups and writes one GLB per group, untouched otherwise (original
texture, scale kept, origin at each group's bottom centre). Then clean each file with its own
real size:

    blender -b -P scripts/blender/image_to_3d_cleanup.py -- --input sheet.glb --rotate-z -90 \\
        --extract-groups out/pieces --name weapon

    blender -b -P scripts/blender/image_to_3d_cleanup.py -- --input raw.glb --output prop.glb \\
        --height-m 1.2 [--rotate-z 90] [--max-tris 8000] [--rebake] [--remesh 0.01] \\
        [--texture-size 1024] [--split loose] [--json]

Exit code: 0 = written, 1 = written but still over --max-tris, 2 = error (message on stderr).
Tested with Blender 5.3.
"""
import argparse
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--input", required=True, help="generated model: .glb .gltf .obj .fbx")
    p.add_argument("--output", help="GLB to write (not with --extract-groups)")
    p.add_argument("--name", help="object name (default: output file stem)")
    size = p.add_mutually_exclusive_group()
    size.add_argument("--height-m", type=float, help="real height (Z) in metres")
    size.add_argument("--width-m", type=float, help="real width (X, after --rotate-z) in metres")
    size.add_argument("--depth-m", type=float, help="real depth (Y, after --rotate-z) in metres")
    size.add_argument("--keep-scale", action="store_true", help="the file is already in metres")
    p.add_argument("--rotate-z", type=float, default=0.0,
                   help="degrees to turn about Z so the front faces -Y (look at a render first)")
    p.add_argument("--max-tris", type=int, help="triangle budget (collapse decimate)")
    p.add_argument("--fill-holes", type=int, default=64,
                   help="cap open holes with up to this many edges (generated meshes often have "
                        "small ones); 0 = off")
    p.add_argument("--weld", type=float, default=1e-4,
                   help="merge distance as a fraction of the bounding-box diagonal")
    p.add_argument("--remesh", type=float, default=0.0,
                   help="voxel size in metres for a watertight remesh before decimating; "
                        "0 = off. Needs --rebake (a remesh drops the UVs)")
    p.add_argument("--rebake", action="store_true",
                   help="new UVs + bake the original look onto the low mesh (Cycles)")
    p.add_argument("--no-normal-map", action="store_true",
                   help="with --rebake: bake base colour only, no normal map")
    p.add_argument("--texture-size", type=int, default=1024,
                   help="max texture side; the baked texture size with --rebake")
    p.add_argument("--margin", type=int, default=16, help="bake margin in pixels")
    p.add_argument("--roughness", type=float, default=0.6, help="roughness of a rebaked material")
    p.add_argument("--smooth-angle", type=float, default=60.0,
                   help="shade smooth, sharp above this angle in degrees; 0 = flat shading")
    p.add_argument("--split", choices=["none", "loose", "groups"], default="none",
                   help="loose = one object per disconnected piece; groups = pieces closer than "
                        "--group-gap become one object")
    p.add_argument("--group-gap", type=float, default=0.01,
                   help="pieces this close (fraction of the bounding-box diagonal) are one group")
    p.add_argument("--extract-groups", metavar="DIR",
                   help="write each group as DIR/<name>_NN.glb (original texture and scale) and stop")
    p.add_argument("--json", action="store_true", help="print the summary as JSON")
    a = p.parse_args(argv)
    if a.extract_groups:
        a.output = a.output or os.path.join(a.extract_groups, "groups.glb")
        a.name = a.name or "group"
    else:
        if not a.output or not a.output.lower().endswith(".glb"):
            p.error("--output must be given and end in .glb")
        if not (a.height_m or a.width_m or a.depth_m or a.keep_scale):
            p.error("give one of --height-m, --width-m, --depth-m or --keep-scale")
    if a.remesh > 0 and not a.rebake:
        p.error("--remesh needs --rebake: a voxel remesh drops the UVs")
    a.name = a.name or os.path.splitext(os.path.basename(a.output))[0]
    return a


def fail(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(2)


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def import_any(path):
    ext = os.path.splitext(path)[1].lower()
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    else:
        fail(f"unsupported input type {ext}")


def select_only(objs, active=None):
    bpy.ops.object.select_all(action="DESELECT")
    for ob in objs:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = active or (objs[0] if objs else None)


def join_meshes(name):
    meshes = [ob for ob in bpy.context.scene.objects if ob.type == "MESH"]
    if not meshes:
        fail("no mesh in the input file")
    for ob in meshes:  # bake world transforms into the data, then drop parents
        mw = ob.matrix_world.copy()
        ob.parent = None
        ob.data = ob.data.copy() if ob.data.users > 1 else ob.data
        ob.data.transform(mw)
        ob.matrix_world = Matrix.Identity(4)
    for ob in list(bpy.context.scene.objects):
        if ob.type != "MESH":
            bpy.data.objects.remove(ob, do_unlink=True)
    for ob in meshes:  # shape keys and modifiers would block the join / apply
        if ob.data.shape_keys:
            ob.shape_key_clear()
        ob.modifiers.clear()
    select_only(meshes)
    if len(meshes) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = ob.data.name = name
    return ob


def tri_count(ob):
    return sum(len(p.vertices) - 2 for p in ob.data.polygons)


def bbox(ob):
    vs = [v.co for v in ob.data.vertices]
    lo = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    hi = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    return lo, hi


def _drop_faces(bm, faces):
    bmesh.ops.delete(bm, geom=list(faces), context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")


def close_holes(bm, sides, rounds=4):
    """Make a generated shell closed and orientable without remeshing.

    Generated meshes (seen on Tripo output) have small holes, fins (an edge with 3+ faces) and
    bow-tie vertices where a hole's rim passes the same vertex twice. A cap over a bow-tie rim
    cannot face one way on both sides, so it flips the winding. Each round: drop the smallest
    faces of every fin (flaps first), drop the faces around each non-manifold vertex (the rim becomes one
    simple loop), cap every hole of up to `sides` edges, and widen holes that would not close."""
    for _ in range(rounds):
        for e in [e for e in bm.edges if len(e.link_faces) > 2]:
            if e.is_valid and len(e.link_faces) > 2:
                # a flap (a face hanging off the fin by its open edges) goes first, then the smallest
                key = lambda f: (-sum(x.is_boundary for x in f.edges), f.calc_area())  # noqa: E731
                _drop_faces(bm, sorted(e.link_faces, key=key)[:len(e.link_faces) - 2])
        for _ in range(5):
            bad = [v for v in bm.verts if not v.is_manifold and v.link_faces]
            if not bad:
                break
            _drop_faces(bm, {f for v in bad for f in v.link_faces})
        rim = [e for e in bm.edges if e.is_boundary]
        if not rim:
            return
        caps = bmesh.ops.holes_fill(bm, edges=rim, sides=sides)["faces"]
        bmesh.ops.triangulate(bm, faces=caps, quad_method="BEAUTY", ngon_method="BEAUTY")
        rim = [e for e in bm.edges if e.is_boundary]
        if not rim:
            return
        _drop_faces(bm, {f for e in rim for v in e.verts for f in v.link_faces})


def clean(ob, weld, fill=0):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=weld)
    bmesh.ops.dissolve_degenerate(bm, dist=weld * 0.1, edges=bm.edges[:])
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    if fill:  # last, so no later step collapses a cap triangle into a fin
        close_holes(bm, fill)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4],
                          quad_method="BEAUTY", ngon_method="BEAUTY")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def fit_size(ob, a):
    lo, hi = bbox(ob)
    dims = hi - lo
    if a.keep_scale:
        s = 1.0
    else:
        target, have = ((a.height_m, dims.z) if a.height_m else
                        (a.width_m, dims.x) if a.width_m else (a.depth_m, dims.y))
        if have <= 0:
            fail("the model has no extent along the axis used for sizing")
        s = target / have
    centre = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    ob.data.transform(Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation(-centre))


def apply_modifier(ob, mod):
    select_only([ob])
    bpy.ops.object.modifier_apply(modifier=mod.name)


def decimate(ob, max_tris):
    for _ in range(4):
        n = tri_count(ob)
        if n <= max_tris:
            return
        mod = ob.modifiers.new("decimate", "DECIMATE")
        mod.decimate_type = "COLLAPSE"
        mod.use_collapse_triangulate = True
        mod.ratio = max(0.001, max_tris / n * 0.98)
        apply_modifier(ob, mod)


def remesh(ob, voxel):
    mod = ob.modifiers.new("remesh", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = voxel
    mod.adaptivity = 0.0
    apply_modifier(ob, mod)


def shade(ob, angle):
    me = ob.data
    smooth = angle > 0
    me.polygons.foreach_set("use_smooth", [smooth] * len(me.polygons))
    if smooth and hasattr(me, "set_sharp_from_angle"):
        me.set_sharp_from_angle(angle=math.radians(angle))
    me.update()


def material_images(ob):
    imgs = set()
    for slot in ob.material_slots:
        m = slot.material
        if m and m.node_tree:
            imgs |= {n.image for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
    return imgs


def shrink_textures(ob, size):
    out = []
    for img in material_images(ob):
        w, h = img.size
        if max(w, h) > size:
            f = size / max(w, h)
            img.scale(max(1, int(w * f)), max(1, int(h * f)))
            img.pack()
        out.append(f"{img.name} {img.size[0]}x{img.size[1]}")
    return out


def flatten_metal(ob):
    """Cycles' diffuse colour pass is black on metal: bake from a non-metal copy of the look."""
    for slot in ob.material_slots:
        m = slot.material
        if not (m and m.node_tree):
            continue
        for n in m.node_tree.nodes:
            if n.type != "BSDF_PRINCIPLED":
                continue
            for key in ("Metallic", "Transmission Weight", "Transmission"):
                inp = n.inputs.get(key)
                if inp is not None:
                    for link in list(inp.links):
                        m.node_tree.links.remove(link)
                    inp.default_value = 0.0


def new_image(name, size, data):
    img = bpy.data.images.new(name, size, size, alpha=False, float_buffer=False)
    if data:
        img.colorspace_settings.name = "Non-Color"
    return img


def bake_material(name, base_img, normal_img, roughness):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:  # Blender < 5 needs use_nodes; 5.x materials have nodes already
        m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Metallic"].default_value = 0.0
    bsdf.inputs["Roughness"].default_value = roughness
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = base_img
    tex.location = (-500, 300)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    ntex = None
    if normal_img:  # the Normal Map node is wired to the BSDF only after the bake (link_normal)
        ntex = nt.nodes.new("ShaderNodeTexImage")
        ntex.image = normal_img
        ntex.location = (-700, -200)
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.location = (-350, -200)
        nt.links.new(ntex.outputs["Color"], nmap.inputs["Color"])
    return m, tex, ntex


def link_normal(m):
    """Wire the baked normal map in. Doing it before the bake would bend the low mesh's own
    shading normals by the still-empty image and skew the tangent-space result."""
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    nmap = next((n for n in nt.nodes if n.type == "NORMAL_MAP"), None)
    if nmap:
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])


def unwrap(ob):
    me = ob.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name="UVMap")
    select_only([ob])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
    bpy.ops.object.mode_set(mode="OBJECT")


def rebake(high, a, out_dir):
    high.name = high.data.name = a.name + "_high"
    low = high.copy()
    low.data = high.data.copy()
    low.name = low.data.name = a.name
    bpy.context.collection.objects.link(low)
    if a.remesh > 0:
        remesh(low, a.remesh)
    if a.max_tris:
        decimate(low, a.max_tris)
    unwrap(low)
    flatten_metal(high)

    size = a.texture_size
    base_img = new_image(a.name + "_d", size, False)
    normal_img = None if a.no_normal_map else new_image(a.name + "_n", size, True)
    mat, tex, ntex = bake_material(a.name, base_img, normal_img, a.roughness)
    low.data.materials.clear()
    low.data.materials.append(mat)

    scene = bpy.context.scene
    try:
        scene.render.engine = "CYCLES"
    except TypeError as e:
        fail(f"Cycles is needed to bake: {e}")
    scene.cycles.device = "CPU"
    scene.cycles.samples = 1
    lo, hi = bbox(high)
    diag = (hi - lo).length
    bake = scene.render.bake
    bake.use_selected_to_active = True
    bake.cage_extrusion = diag * 0.01
    bake.max_ray_distance = diag * 0.04
    bake.margin = a.margin

    select_only([high, low], active=low)
    nt = mat.node_tree
    nt.nodes.active = tex
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_selected_to_active=True,
                        cage_extrusion=bake.cage_extrusion, max_ray_distance=bake.max_ray_distance,
                        margin=a.margin)
    saved = [save_png(base_img, out_dir)]
    if ntex:
        nt.nodes.active = ntex
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", use_selected_to_active=True,
                            cage_extrusion=bake.cage_extrusion,
                            max_ray_distance=bake.max_ray_distance, margin=a.margin)
        saved.append(save_png(normal_img, out_dir))
        link_normal(mat)
    bpy.data.objects.remove(high, do_unlink=True)
    return low, saved


def save_png(img, out_dir):
    path = os.path.join(out_dir, img.name + ".png")
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return path


def separate_loose(ob):
    before = set(bpy.context.scene.objects)
    select_only([ob])
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.separate(type="LOOSE")
    bpy.ops.object.mode_set(mode="OBJECT")
    return [ob] + [o for o in bpy.context.scene.objects if o not in before]


def split_loose(ob, name):
    parts = separate_loose(ob)
    parts.sort(key=lambda o: -tri_count(o))
    for i, o in enumerate(parts):
        o.name = o.data.name = f"{name}_part_{i:02d}"
    return parts


def _near(small, big_tree, tol):
    """True when any vertex of `small` lies within tol of the other piece's surface."""
    for v in small.data.vertices:
        hit = big_tree.find_nearest(v.co, tol)
        if hit[0] is not None:
            return True
    return False


def split_groups(ob, name, gap):
    """Split into loose pieces, then join pieces closer than gap x diagonal into one object each,
    named <name>_NN and numbered left to right (-X to +X, as seen from the front)."""
    lo, hi = bbox(ob)
    tol = (hi - lo).length * gap
    pieces = separate_loose(ob)
    boxes = [bbox(o) for o in pieces]
    trees = [BVHTree.FromPolygons([v.co for v in o.data.vertices],
                                  [tuple(p.vertices) for p in o.data.polygons]) for o in pieces]
    root = list(range(len(pieces)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    for i in range(len(pieces)):
        for j in range(i + 1, len(pieces)):
            (l1, h1), (l2, h2) = boxes[i], boxes[j]
            if any(l1[k] > h2[k] + tol or l2[k] > h1[k] + tol for k in range(3)):
                continue
            if find(i) == find(j):
                continue
            small, big = (i, j) if len(pieces[i].data.vertices) < len(pieces[j].data.vertices) else (j, i)
            if _near(pieces[small], trees[big], tol) or _near(pieces[big], trees[small], tol):
                root[find(i)] = find(j)
    groups = {}
    for i, o in enumerate(pieces):
        groups.setdefault(find(i), []).append(o)
    out = []
    for members in groups.values():
        members.sort(key=lambda o: -len(o.data.vertices))
        select_only(members, active=members[0])
        if len(members) > 1:
            bpy.ops.object.join()
        out.append(bpy.context.view_layer.objects.active)
    out.sort(key=lambda o: sum((v.co.x for v in o.data.vertices), 0.0) / max(1, len(o.data.vertices)))
    for i, o in enumerate(out, 1):
        o.name = o.data.name = f"{name}_{i:02d}"
    return out


def extract_groups(ob, a):
    os.makedirs(a.extract_groups, exist_ok=True)
    groups = split_groups(ob, a.name, a.group_gap)
    rows = []
    for g in groups:
        fit_size(g, argparse.Namespace(keep_scale=True))  # own origin at its bottom centre
        path = os.path.abspath(os.path.join(a.extract_groups, g.name + ".glb"))
        select_only([g])
        bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                                  export_apply=True, export_yup=True)
        lo, hi = bbox(g)
        rows.append({"file": path, "tris": tri_count(g), "size": [round(v, 4) for v in hi - lo]})
    if a.json:
        print(json.dumps({"groups": rows}))
    else:
        for r in rows:
            s = r["size"]
            print(f"wrote {r['file']}  tris {r['tris']}  size {s[0]} x {s[1]} x {s[2]} (W x D x H)")
    sys.exit(0)


def main():
    a = parse_args()
    if not os.path.isfile(a.input):
        fail(f"input not found: {a.input}")
    out_dir = os.path.dirname(os.path.abspath(a.output))
    os.makedirs(out_dir, exist_ok=True)

    clear_scene()
    import_any(os.path.abspath(a.input))
    ob = join_meshes(a.name)
    tris_in = tri_count(ob)
    if a.rotate_z:
        ob.data.transform(Matrix.Rotation(math.radians(a.rotate_z), 4, "Z"))
    lo, hi = bbox(ob)
    clean(ob, max((hi - lo).length * a.weld, 1e-7), a.fill_holes)
    if a.extract_groups:
        extract_groups(ob, a)
    fit_size(ob, a)

    if a.rebake:
        ob, textures = rebake(ob, a, out_dir)
    else:
        if a.max_tris:
            decimate(ob, a.max_tris)
        textures = shrink_textures(ob, a.texture_size)
    clean(ob, 1e-6, a.fill_holes)
    fit_size(ob, argparse.Namespace(keep_scale=True))  # decimation can move the lowest point
    shade(ob, a.smooth_angle)

    parts = (split_loose(ob, a.name) if a.split == "loose" else
             split_groups(ob, a.name, a.group_gap) if a.split == "groups" else [ob])
    select_only(parts)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(a.output), export_format="GLB",
                              use_selection=True, export_apply=True, export_yup=True)

    tris_out = sum(tri_count(o) for o in parts)
    los = [bbox(o) for o in parts]
    lo = Vector((min(l.x for l, _ in los), min(l.y for l, _ in los), min(l.z for l, _ in los)))
    hi = Vector((max(h.x for _, h in los), max(h.y for _, h in los), max(h.z for _, h in los)))
    over = bool(a.max_tris and tris_out > a.max_tris)
    r = {"output": os.path.abspath(a.output), "tris_in": tris_in, "tris_out": tris_out,
         "max_tris": a.max_tris, "over_budget": over, "parts": [o.name for o in parts],
         "size_m": [round(v, 4) for v in (hi - lo)], "rebaked": a.rebake,
         "remesh": a.remesh or None, "textures": textures}
    if a.json:
        print(json.dumps(r))
    else:
        budget = f" / {a.max_tris}" if a.max_tris else ""
        print(f"wrote {r['output']}")
        print(f"  tris {tris_in} -> {tris_out}{budget}{'  OVER BUDGET' if over else ''}")
        print(f"  size {r['size_m'][0]} x {r['size_m'][1]} x {r['size_m'][2]} m (W x D x H)")
        print(f"  parts {len(parts)}: {', '.join(r['parts'][:8])}{' ...' if len(parts) > 8 else ''}")
        print(f"  textures: {', '.join(textures) if textures else 'none'}")
    sys.exit(1 if over else 0)


if __name__ == "__main__":
    main()
