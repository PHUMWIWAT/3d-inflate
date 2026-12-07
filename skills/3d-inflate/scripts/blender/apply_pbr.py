"""Put ambientCG PBR materials (downloaded with scripts/textures/ambientcg.py) on parts of a model.

Run with Blender:
    blender -b -P scripts/blender/apply_pbr.py -- --input out/table.glb --output out/table_pbr.glb \
        --pbr "table_top=textures/ambientcg/Planks037A_1K-JPG" \
        --pbr "table_leg_*=textures/ambientcg/Metal064_1K-JPG" --tile-m 0.5

--pbr PATTERN=FOLDER   (repeatable) PATTERN is matched (fnmatch, case-sensitive) against object
                       names first; every matching object gets the material on all its faces. If no
                       object matches, it is matched against material names, and only the faces using
                       those materials change. FOLDER is a folder written by ambientcg.py (it has
                       material.json). Parts that match nothing keep their material (palette, inflate
                       texture), so low-poly flat colours and PBR mix on one model.
                       OBJECT:MATERIAL (e.g. "cauldron_*:brewing_palette") changes only the faces of
                       those materials on those objects (keeps a liquid or glow material on the part).
--uv box               (default) new UVs for the changed faces by box projection in world metres:
                       the texture repeats every --tile-m metres on every side, same texel density
                       on every part. Needed for palette-atlas and Sand3D models (no real UVs).
--uv keep              keep the existing UVs and multiply them by --uv-scale.

Material built per folder (Principled BSDF, glTF-exportable):
    Color -> Base Color (AmbientOcclusion multiplied in unless --ao off, baked into one image so the
    glTF and the FiveM export both keep it), Roughness -> Roughness, Metalness -> Metallic,
    NormalGL -> Normal Map -> Normal (--normal-strength), Opacity -> Alpha (alpha clip).
    Displacement is not used (low-poly: no tessellation).

The output is GLB (or .blend). Objects, names, parents and pivots are kept; only materials and the
UVs of changed faces change. UVs may go outside 0..1 (tiling): check with
    python scripts/validation/check_mesh.py out/table_pbr.glb --allow-uv-tiling
Exit code: 0 = written, 1 = written but a pattern matched nothing, 2 = error.
"""

import argparse
import fnmatch
import json
import os
import sys

import bpy
import numpy as np


def fail(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.stdout.flush()
    sys.exit(code)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="blender -b -P apply_pbr.py --")
    p.add_argument("--input", required=True, help=".glb/.gltf/.obj/.fbx/.blend")
    p.add_argument("--output", required=True, help=".glb or .blend")
    p.add_argument("--pbr", action="append", required=True, metavar="PATTERN=FOLDER")
    p.add_argument("--uv", choices=["box", "keep"], default="box")
    p.add_argument("--tile-m", type=float, default=1.0, help="box: metres covered by one texture repeat")
    p.add_argument("--uv-scale", type=float, default=1.0, help="keep: multiply existing UVs")
    p.add_argument("--normal-strength", type=float, default=1.0)
    p.add_argument("--ao", choices=["multiply", "off"], default="multiply")
    p.add_argument("--max-res", type=int, default=1024, help="downscale maps above this side (FiveM: 1024)")
    a = p.parse_args(argv)
    pairs = []
    for spec in a.pbr:
        if "=" not in spec:
            p.error(f"--pbr {spec}: expected PATTERN=FOLDER")
        pat, folder = spec.split("=", 1)
        meta_path = os.path.join(folder, "material.json")
        if not os.path.isfile(meta_path):
            p.error(f"--pbr {spec}: {meta_path} not found (download with scripts/textures/ambientcg.py get)")
        with open(meta_path, encoding="utf-8") as f:
            pairs.append((pat.strip(), os.path.abspath(folder), json.load(f)))
    a.pairs = pairs
    if a.tile_m <= 0:
        p.error("--tile-m must be > 0")
    return a


def load_model(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
        return
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    else:
        fail(f"unsupported input {ext}")


def load_image(path, non_color, max_res):
    img = bpy.data.images.load(path, check_existing=True)
    if non_color:
        img.colorspace_settings.name = "Non-Color"
    w, h = img.size
    if max(w, h) > max_res:
        s = max_res / max(w, h)
        img.scale(max(1, int(w * s)), max(1, int(h * s)))
    return img


def color_with_ao(color_img, ao_img, name):
    """Bake AO into the colour map (one image), so glTF and the FiveM BC1 export keep it."""
    w, h = color_img.size
    if tuple(ao_img.size) != (w, h):
        ao_img.scale(w, h)
    c = np.empty(w * h * 4, np.float32)
    o = np.empty(w * h * 4, np.float32)
    color_img.pixels.foreach_get(c)
    ao_img.pixels.foreach_get(o)
    c = c.reshape(-1, 4)
    c[:, :3] *= o.reshape(-1, 4)[:, :1]  # AO is grey and Non-Color: linear 0..1 factor
    out = bpy.data.images.new(name, w, h, alpha=False)
    out.colorspace_settings.name = color_img.colorspace_settings.name
    out.pixels.foreach_set(c.ravel())
    out.file_format = "PNG"
    out.pack()
    return out


def build_material(folder, meta, a):
    name = f"pbr_{meta['id']}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    maps = meta["maps"]
    mat = bpy.data.materials.new(name)
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    x = -700

    def tex(key, non_color, y):
        img = load_image(os.path.join(folder, maps[key]), non_color, a.max_res)
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = img
        n.location = (x, y)
        n.label = key
        return n

    color = tex("Color", False, 300)
    if a.ao == "multiply" and "AmbientOcclusion" in maps:
        ao = load_image(os.path.join(folder, maps["AmbientOcclusion"]), True, a.max_res)
        color.image = color_with_ao(color.image, ao, f"{meta['id']}_ColorAO")
        bpy.data.images.remove(ao)
    nt.links.new(color.outputs["Color"], bsdf.inputs["Base Color"])
    if "Roughness" in maps:
        nt.links.new(tex("Roughness", True, 0).outputs["Color"], bsdf.inputs["Roughness"])
    if "Metalness" in maps:
        nt.links.new(tex("Metalness", True, -300).outputs["Color"], bsdf.inputs["Metallic"])
    else:
        bsdf.inputs["Metallic"].default_value = 0.0
    nkey = "NormalGL" if "NormalGL" in maps else ("NormalDX" if "NormalDX" in maps else None)
    if nkey:
        nt_img = tex(nkey, True, -600)
        nm = nt.nodes.new("ShaderNodeNormalMap")
        nm.location = (-300, -600)
        nm.inputs["Strength"].default_value = a.normal_strength
        src = nt_img.outputs["Color"]
        if nkey == "NormalDX":  # flip green for OpenGL convention
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            com = nt.nodes.new("ShaderNodeCombineColor")
            inv = nt.nodes.new("ShaderNodeMath")
            inv.operation = "SUBTRACT"
            inv.inputs[0].default_value = 1.0
            nt.links.new(src, sep.inputs[0])
            nt.links.new(sep.outputs[1], inv.inputs[1])
            nt.links.new(sep.outputs[0], com.inputs[0])
            nt.links.new(inv.outputs[0], com.inputs[1])
            nt.links.new(sep.outputs[2], com.inputs[2])
            src = com.outputs[0]
        nt.links.new(src, nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if "Opacity" in maps:
        nt.links.new(tex("Opacity", True, -900).outputs["Color"], bsdf.inputs["Alpha"])
        if hasattr(mat, "blend_method"):
            try:
                mat.blend_method = "CLIP"
            except TypeError:
                pass
    mat["ambientcg_id"] = meta["id"]
    mat["ambientcg_credit"] = meta.get("credit", "")
    return mat


def ensure_uv(me):
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    return me.uv_layers.active or me.uv_layers[0]


def box_uv(ob, poly_ids, tile_m):
    """Per face: project world-space corners on the plane of the face's dominant axis."""
    me = ob.data
    uv = ensure_uv(me)
    mw = ob.matrix_world
    nmat = mw.to_3x3().inverted_safe().transposed()
    for pi in poly_ids:
        poly = me.polygons[pi]
        n = nmat @ poly.normal
        ax = max(range(3), key=lambda k: abs(n[k]))
        sign = 1.0 if n[ax] >= 0 else -1.0
        for li in poly.loop_indices:
            p = mw @ me.vertices[me.loops[li].vertex_index].co
            if ax == 0:      # side faces along X: (y, z), mirrored on the back so text/grain reads right
                u, v = p.y * sign, p.z
            elif ax == 1:
                u, v = -p.x * sign, p.z
            else:
                u, v = p.x, p.y * sign
            uv.data[li].uv = (u / tile_m, v / tile_m)


def scale_uv(ob, poly_ids, s):
    me = ob.data
    uv = ensure_uv(me)
    for pi in poly_ids:
        for li in me.polygons[pi].loop_indices:
            uv.data[li].uv = (uv.data[li].uv[0] * s, uv.data[li].uv[1] * s)


def assign(ob, mat, poly_ids, a):
    me = ob.data
    if mat.name not in [m.name for m in me.materials if m]:
        me.materials.append(mat)
    slot = [m.name if m else "" for m in me.materials].index(mat.name)
    for pi in poly_ids:
        me.polygons[pi].material_index = slot
    if a.uv == "box":
        box_uv(ob, poly_ids, a.tile_m)
    else:
        scale_uv(ob, poly_ids, a.uv_scale)


def drop_unused_slots(ob):
    me = ob.data
    used = {p.material_index for p in me.polygons}
    for i in reversed(range(len(me.materials))):
        if i not in used:
            me.materials.pop(index=i)  # Blender shifts the face indices above i itself


def main():
    a = parse_args()
    load_model(os.path.abspath(a.input))
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        fail("no meshes in the input")
    for ob in meshes:
        if ob.data.users > 1:  # instanced data: give each part its own copy before changing it
            ob.data = ob.data.copy()

    report, unmatched = [], []
    for pat, folder, meta in a.pairs:
        mat = build_material(folder, meta, a)
        changed = 0
        if ":" in pat:  # OBJECT:MATERIAL -> only those materials' faces on those objects
            opat, mpat = pat.split(":", 1)
            hit = []
            for o in meshes:
                if not fnmatch.fnmatchcase(o.name, opat):
                    continue
                slots = {i for i, m in enumerate(o.data.materials) if m and fnmatch.fnmatchcase(m.name, mpat)}
                ids = [p.index for p in o.data.polygons if p.material_index in slots]
                if ids:
                    assign(o, mat, ids, a)
                    changed += len(ids)
                    hit.append(o.name)
            if hit:
                report.append(f"{pat} -> {meta['id']}: {', '.join(hit)} ({changed} faces)")
            else:
                unmatched.append(pat)
            continue
        objs = [o for o in meshes if fnmatch.fnmatchcase(o.name, pat)]
        if objs:
            for o in objs:
                ids = [p.index for p in o.data.polygons]
                assign(o, mat, ids, a)
                changed += len(ids)
            report.append(f"{pat} -> {meta['id']}: objects {', '.join(o.name for o in objs)} ({changed} faces)")
        else:
            hit = []
            for o in meshes:
                slots = {i for i, m in enumerate(o.data.materials) if m and fnmatch.fnmatchcase(m.name, pat)}
                ids = [p.index for p in o.data.polygons if p.material_index in slots]
                if ids:
                    assign(o, mat, ids, a)
                    changed += len(ids)
                    hit.append(o.name)
            if hit:
                report.append(f"{pat} -> {meta['id']}: material match on {', '.join(hit)} ({changed} faces)")
            else:
                unmatched.append(pat)
    for o in meshes:
        drop_unused_slots(o)

    out = os.path.abspath(a.output)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    if out.lower().endswith(".blend"):
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=out, copy=True)
    else:
        bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=False,
                                  export_image_format="AUTO", export_yup=True)

    print("APPLY PBR")
    print(f"input: {a.input}")
    print(f"uv: {a.uv}" + (f", tile {a.tile_m:g} m" if a.uv == "box" else f", scale {a.uv_scale:g}"))
    for r in report:
        print(r)
    for pat in unmatched:
        names = sorted({o.name for o in meshes}) + sorted({m.name for o in meshes for m in o.data.materials if m})
        print(f"warning: {pat} matched no object or material. Names: {', '.join(names)}")
    credits = sorted({m.get("credit", "") for _, _, m in a.pairs})
    for c in credits:
        print(f"credit (CC0, optional): {c}")
    print(f"wrote: {out} ({os.path.getsize(out):,} bytes)")
    sys.stdout.flush()
    sys.exit(1 if unmatched else 0)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:  # pragma: no cover
        import traceback
        traceback.print_exc()
        fail(f"{type(e).__name__}: {e}")
