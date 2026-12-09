"""Make a Sand3D GLB ready for the FiveM exporter: UVs plus one palette texture.

Sand3D writes plain colours on materials (or on corners with colors="vertex", and for colour
functions) and no UVs. The Sollumz exporter needs a base colour *image*, so a Sand3D prop would
come out white in game. This script, run inside Blender:

1. imports the GLB and welds each part (glTF splits flat-shaded vertices), keeping flat shading
   and every part as its own named object;
2. reads each face's colour: material base colour x mean corner colour (sRGB);
3. snaps colours to a grid and merges near ones until at most --max-colors remain;
4. bakes them into one palette PNG (one swatch per colour, UVs in the middle of the swatch,
   via hardsurface.palette_atlas) and gives every part that one material;
5. keeps glowing materials (emission > 0) as their own materials with clean names, so
   `sollumz_export_ydr.py --emissive auto` can light them;
6. writes the new GLB and prints a summary.

    blender -b -P scripts/blender/sand3d_prepare.py -- --input raw.glb --output prop.glb \
        [--palette prop_palette.png] [--max-colors 64] [--levels 32] [--roughness 0.6]

Tested with sand3d 1.7.0 and Blender 5.3.
"""

import argparse
import os
import re
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hardsurface as hs  # noqa: E402


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--input", required=True, help="GLB written by s3d.export")
    p.add_argument("--output", required=True, help="GLB to write")
    p.add_argument("--palette", help="palette PNG (default: <output stem>_palette.png)")
    p.add_argument("--max-colors", type=int, default=64, help="most swatches in the palette")
    p.add_argument("--levels", type=int, default=32, help="steps per channel when snapping colours")
    p.add_argument("--roughness", type=float, default=0.6, help="roughness of the palette material")
    p.add_argument("--no-weld", action="store_true", help="keep the vertices glTF split")
    return p.parse_args(argv)


def lin_to_srgb(c):
    c = max(0.0, min(1.0, c))
    return c * 12.92 if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def bsdf_of(mat):
    if mat is None or mat.node_tree is None:
        return None
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def base_linear(mat):
    b = bsdf_of(mat)
    if b is None:
        return (0.8, 0.8, 0.8)
    return tuple(b.inputs["Base Color"].default_value[:3])


def glows(mat):
    b = bsdf_of(mat)
    if b is None:
        return False
    strength = b.inputs["Emission Strength"].default_value if "Emission Strength" in b.inputs else 1.0
    col = b.inputs["Emission Color"].default_value[:3] if "Emission Color" in b.inputs else (0, 0, 0)
    return strength > 0 and max(col) > 0


def clean_name(mat):
    """'glass #ffc46b emission=4 roughness=0.1' -> 'glass_ffc46b'."""
    parts = mat.name.split()
    hexes = [w.lstrip("#") for w in parts if w.startswith("#")]
    name = parts[0] + ("_" + hexes[0] if hexes else "")
    return re.sub(r"[^a-z0-9_]", "_", name.lower())


def corner_colours(me):
    """Linear RGB per loop, or None. glTF COLOR_0 imports as a colour attribute."""
    attr = me.color_attributes.active_color or (me.color_attributes[0] if me.color_attributes else None)
    if attr is None:
        return None
    vals = [tuple(d.color[:3]) for d in attr.data]
    if attr.domain == "CORNER":
        return vals
    if attr.domain == "POINT":
        return [vals[lp.vertex_index] for lp in me.loops]
    return None


def snap(rgb, levels):
    return tuple(round(c * (levels - 1)) / (levels - 1) for c in rgb)


def to_hex(rgb):
    return "".join("%02x" % round(c * 255) for c in rgb)


def merge_colours(counts, max_colors):
    """Merge the least used colour into its nearest neighbour until max_colors remain.
    Returns {old: new}."""
    remap = {c: c for c in counts}
    live = dict(counts)
    while len(live) > max_colors:
        c = min(live, key=live.get)
        n = min((o for o in live if o != c), key=lambda o: sum((a - b) ** 2 for a, b in zip(c, o)))
        live[n] += live.pop(c)
        for k, v in remap.items():
            if v == c:
                remap[k] = n
    return remap


def main():
    a = parse_args()
    out = os.path.abspath(a.output)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    png = os.path.abspath(a.palette or os.path.splitext(out)[0] + "_palette.png")
    stem = os.path.splitext(os.path.basename(png))[0]

    bpy.ops.wm.read_homefile(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(a.input))
    objs = [o for o in bpy.data.objects if o.type == "MESH"]
    if not objs:
        sys.exit("no meshes in " + a.input)
    for o in objs:  # copies (s3d.at on frames) share one mesh: give each part its own
        if o.data.users > 1:
            o.data = o.data.copy()
        o.data.name = o.name

    # 1. weld, keep flat shading
    if not a.no_weld:
        for o in objs:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
            bm.to_mesh(o.data)
            bm.free()

    # 2. per-face colours; glow materials kept apart
    glow_mats = {}
    face_cols = {}  # obj name -> list of (srgb tuple or glow material name)
    counts = {}
    for o in objs:
        me = o.data
        corners = corner_colours(me)
        mats = list(me.materials)
        cols = []
        for poly in me.polygons:
            mat = mats[poly.material_index] if mats else None
            if mat is not None and glows(mat):
                gname = glow_mats.setdefault(mat.name, clean_name(mat))
                cols.append(("glow", gname))
                continue
            rgb = base_linear(mat)
            if corners is not None:
                li = poly.loop_indices
                mean = [sum(corners[i][k] for i in li) / len(li) for k in range(3)]
                rgb = tuple(rgb[k] * mean[k] for k in range(3))
            srgb = snap(tuple(lin_to_srgb(c) for c in rgb), a.levels)
            counts[srgb] = counts.get(srgb, 0) + 1
            cols.append(("col", srgb))
        face_cols[o.name] = cols

    # 3. at most --max-colors swatches
    remap = merge_colours(counts, max(1, a.max_colors))
    final = sorted(set(remap.values()))
    swatch = {c: "sw_" + to_hex(c) for c in final}

    # 4. one temporary material per swatch, then palette_atlas turns them into one texture
    tmp = {}
    for c, nm in swatch.items():
        m = bpy.data.materials.new(nm)
        tmp[nm] = m
    for old, new in glow_mats.items():
        bpy.data.materials[old].name = new
    for o in objs:
        me = o.data
        names = sorted({swatch[remap[v]] for k, v in face_cols[o.name] if k == "col"} |
                       {v for k, v in face_cols[o.name] if k == "glow"})
        me.materials.clear()
        for nm in names:
            me.materials.append(tmp.get(nm) or bpy.data.materials[nm])
        idx = [names.index(swatch[remap[v]] if k == "col" else v) for k, v in face_cols[o.name]]
        me.polygons.foreach_set("material_index", idx)
        if not me.uv_layers:
            me.uv_layers.new(name="UVMap")
        me.update()
    colours = {nm: to_hex(c) for c, nm in swatch.items()}
    hs.palette_atlas(objs, colours, png, name=stem, glow=tuple(glow_mats.values()), roughness=a.roughness)
    for m in tmp.values():
        bpy.data.materials.remove(m)

    # 5. drop empty material slots on parts that only had glow or only palette faces
    for o in objs:
        me = o.data
        used = {p.material_index for p in me.polygons}
        for i in reversed(range(len(me.materials))):
            if i not in used and len(me.materials) > 1:
                me.materials.pop(index=i)
                for p in me.polygons:
                    if p.material_index > i:
                        p.material_index -= 1

    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_apply=True)
    tris = sum(len(p.vertices) - 2 for o in objs for p in o.data.polygons)
    print(f"parts: {len(objs)}  triangles: {tris}")
    print(f"palette: {png} ({len(final)} colours, {len(counts)} before merging)")
    print("glow materials: " + (", ".join(glow_mats.values()) or "none"))
    print("wrote: " + out)
    print("RESULT: OK")


if __name__ == "__main__":
    main()
