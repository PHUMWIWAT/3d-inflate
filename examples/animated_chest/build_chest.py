"""Build a low-poly treasure chest as separate parts for the rigging + animation route.

    blender -b -P examples/animated_chest/build_chest.py -- out/animated_chest

Writes <out>/treasure_chest.glb. Parts (origins at their pivots, Z = 0 is the ground, front = -Y):
    chest_body   root, origin at bottom centre
    chest_lid    origin on the back hinge line, parented to chest_body
    chest_latch  origin at its top pin on the lid front, parented to chest_lid
Size 0.81 x 0.53 x 0.57 m, 144 triangles, one material with a 32x16 two-swatch palette
(wood, iron) written next to the GLB as chest_palette.png.
"""

import os
import math
import sys

import bpy
import bmesh
from mathutils import Vector

W, D = 0.80, 0.50          # width (X), depth (Y)
BODY_H = 0.36              # body height
LID_H = 0.20               # lid height at the crown (half-round, 6 facets)
GAP = 0.002                # lid sits this far above the body: no coincident faces
SWATCH_UV = {0: (0.25, 0.5), 1: (0.75, 0.5)}  # material_index 0 = wood, 1 = iron
WOOD, IRON = (0.36, 0.20, 0.09), (0.18, 0.18, 0.20)


def palette_material(out_dir):
    img = bpy.data.images.new("chest_palette", 32, 16)
    px = []
    for _y in range(16):
        for x in range(32):
            px += [*(WOOD if x < 16 else IRON), 1.0]
    img.pixels = px
    img.filepath_raw = os.path.join(out_dir, "chest_palette.png")
    img.file_format = "PNG"
    img.save()
    m = bpy.data.materials.new("chest_palette")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = img
    tex.interpolation = "Closest"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.7
    return m


def new_obj(name, bm, mat, origin=(0, 0, 0), parent=None):
    """bm is built in world space; the object origin goes to `origin`."""
    bmesh.ops.translate(bm, verts=bm.verts, vec=-Vector(origin))
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:  # every face samples the middle of its swatch
        for loop in f.loops:
            loop[uv].uv = SWATCH_UV[f.material_index]
        f.material_index = 0
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = origin
    if parent is not None:
        bpy.context.view_layer.update()  # parent.matrix_world must be current
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def box(bm, lo, hi, mat_index=0):
    r = bmesh.ops.create_cube(bm, size=1.0)
    vs = r["verts"]
    lo, hi = Vector(lo), Vector(hi)
    for v in vs:
        v.co = Vector((lo.x if v.co.x < 0 else hi.x, lo.y if v.co.y < 0 else hi.y, lo.z if v.co.z < 0 else hi.z))
    for f in {f for v in vs for f in v.link_faces}:
        f.material_index = mat_index


def body():
    bm = bmesh.new()
    box(bm, (-W / 2, -D / 2, 0), (W / 2, D / 2, BODY_H), 0)            # wooden box
    for x in (-W / 2 - 0.005, W / 2 - 0.035):                           # iron corner bands
        box(bm, (x, -D / 2 - 0.005, 0), (x + 0.04, D / 2 + 0.005, BODY_H), 1)
    box(bm, (-W / 2 - 0.004, -D / 2 - 0.004, 0.02), (W / 2 + 0.004, D / 2 + 0.004, 0.06), 1)  # bottom band
    box(bm, (-0.05, -D / 2 - 0.012, BODY_H - 0.09), (0.05, -D / 2, BODY_H - 0.01), 1)        # lock plate
    return bm


def lid():
    """Faceted half-barrel lid, hinge along the back top edge."""
    bm = bmesh.new()
    half_barrel(bm, -W / 2, W / 2, 0.0, 0)
    for x in (-W / 2 - 0.005, W / 2 - 0.035):                         # iron bands over the lid
        half_barrel(bm, x, x + 0.04, 0.006, 1)
    return bm


def half_barrel(bm, x0, x1, grow, mat_index, seg=6):
    """Closed faceted half-cylinder along X, flat side down on the body top."""
    ring = []
    for i in range(seg + 1):
        a = math.pi * i / seg                       # 0 = front, pi = back
        ring.append((-math.cos(a) * (D / 2 + grow), BODY_H + GAP + math.sin(a) * (LID_H + grow)))
    left = [bm.verts.new((x0, y, z)) for y, z in ring]
    right = [bm.verts.new((x1, y, z)) for y, z in ring]
    faces = [bm.faces.new((left[i], right[i], right[i + 1], left[i + 1])) for i in range(seg)]
    faces += [bm.faces.new(left), bm.faces.new(list(reversed(right))),
              bm.faces.new((left[0], left[-1], right[-1], right[0]))]  # flat underside
    bmesh.ops.recalc_face_normals(bm, faces=faces)
    for f in faces:
        f.material_index = mat_index


def latch():
    bm = bmesh.new()
    box(bm, (-0.03, -D / 2 - 0.02, BODY_H - 0.07), (0.03, -D / 2 - 0.006, BODY_H + 0.02), 1)
    return bm


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out = os.path.abspath(argv[0] if argv else "out/animated_chest")
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.read_homefile(use_empty=True)
    mat = palette_material(out)

    b = new_obj("chest_body", body(), mat, origin=(0, 0, 0))
    l = new_obj("chest_lid", lid(), mat, origin=(0, D / 2, BODY_H), parent=b)
    new_obj("chest_latch", latch(), mat, origin=(0, -D / 2 - 0.013, BODY_H + 0.02), parent=l)

    path = os.path.join(out, "treasure_chest.glb")
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_apply=True)
    print(f"wrote: {path}")


if __name__ == "__main__":
    main()
