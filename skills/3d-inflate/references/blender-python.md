# Blender Python

## Running headless

```bash
blender -b -P path/to/script.py -- --input in.glb --output out.glb
blender -b scene.blend -P path/to/script.py -- ...   # open a .blend first
```

- Arguments after `--` belong to the script: `argv = sys.argv[sys.argv.index("--") + 1:]`.
- Exit with `sys.exit(1)` on error and print the reason to stderr, so any agent can read the result.
- Start from an empty scene: `bpy.ops.wm.read_factory_settings(use_empty=True)`.

## Import / export

```python
bpy.ops.import_scene.gltf(filepath="in.glb")
bpy.ops.wm.obj_import(filepath="in.obj")            # Blender 3.3+ / 4.x
bpy.ops.export_scene.gltf(filepath="out.glb", export_format="GLB", use_selection=True)
bpy.ops.wm.obj_export(filepath="out.obj", export_selected_objects=True)
```

glTF is Y-up on disk; Blender converts it to Z-up on import and back on export.

## Common snippets

Apply transforms and put the origin at the bottom centre:

```python
import bpy
from mathutils import Matrix, Vector

ob = bpy.context.active_object
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
min_z = min(c.z for c in corners)
cx = (min(c.x for c in corners) + max(c.x for c in corners)) / 2
cy = (min(c.y for c in corners) + max(c.y for c in corners)) / 2
ob.data.transform(Matrix.Translation((-cx, -cy, -min_z)))
ob.location = (0, 0, 0)
```

Merge duplicates and fix normals:

```python
import bmesh
bm = bmesh.new(); bm.from_mesh(ob.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.to_mesh(ob.data); bm.free()
```

Decimate to a triangle budget:

```python
tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
mod = ob.modifiers.new("Decimate", "DECIMATE")
mod.ratio = min(1.0, budget / tris)
bpy.ops.object.modifier_apply(modifier=mod.name)
```

Triangle count:

```python
tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
```

## Scale reference

Append the 1.818 m player beside a prop (never export it):

```python
path = "references/scale/player_ped_ref.blend"
with bpy.data.libraries.load(path) as (src, dst):
    dst.objects = ["player_ped_ref"]
for o in dst.objects:
    bpy.context.scene.collection.objects.link(o)
    o.location.x = 1.5
# remove before export:
# bpy.data.objects.remove(bpy.data.objects["player_ped_ref"])
```

Or use `scripts/blender/render_preview.py --with-ped`, which does this for you.

## Pitfalls

- Operators (`bpy.ops`) need the right context: select the object and make it active first.
- Look up shader nodes by type, not by name (names are localized).
- `material.diffuse_color` only affects the viewport; set colours on shader node inputs.
- Operator names change between Blender versions (e.g. OBJ import/export); check the installed version.
- Auto Smooth was removed in 4.1: use `mesh.set_sharp_from_angle(angle)` plus smooth faces. Bevel
  weights and sharp edges are edge attributes (`bevel_weight_edge`, `sharp_edge`). Details and
  hard-surface helpers: `hard-surface.md`.
