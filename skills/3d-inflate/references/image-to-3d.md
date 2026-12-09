# Image-to-3D: Reference Image → Generated Model → FiveM

Use this route when the model must **look like the reference image** and neither Inflate nor
procedural modeling can get there: characters, creatures, statues, sculpted or organic props,
detailed objects whose shape is hard to write as code. An AI service builds a dense, textured mesh
from the image; `scripts/blender/image_to_3d_cleanup.py` turns it into a game-ready GLB that the
rest of the pipeline (check, preview, Sollumz export) takes as is.

| | Image-to-3D | Procedural / Inflate |
|-|-------------|----------------------|
| Likeness to the reference | High (shape and colours come from the image) | Medium (rebuilt by hand) |
| Back and hidden sides | Guessed by the AI | Designed (procedural) / mirrored (Inflate) |
| Parts for animation | One fused mesh | Separate named parts |
| Repeatable | No: each run differs | Yes |
| Cost | Usually credits or a paid API | Free, offline |

## 1. Prepare the image

- One object, whole and uncropped, on a plain background; no other objects or text around it.
- A front or three-quarter view with even light gives the best depth guess. Hard shadows and
  strong perspective end up baked into the shape and texture.
- More views help: Hyper3D Rodin takes a folder of up to 5 images of the same object.

## 2. Generate

**With MCP for Blender** (Blender open, add-on server running): call `get_addon_status` to see
which generators are on, then `generate_3d` with `image` = an absolute file path or an http(s)
URL. It imports one textured object into the live scene; generation takes 1-3 minutes and can cost
the user credits, so generate once and reuse the file. Save it as a GLB before cleanup:

```python
import bpy
ob = bpy.data.objects["<generated name>"]
bpy.ops.object.select_all(action="DESELECT")
ob.select_set(True)
for c in ob.children_recursive:
    c.select_set(True)
bpy.ops.export_scene.gltf(filepath=r"C:\path\out\raw.glb", export_format="GLB", use_selection=True)
```

**Without MCP**: download a GLB (or OBJ/FBX with textures) from any image-to-3D service's own site
and use that file. Check the service's terms for commercial use of its output.

## 3. Clean up

```bash
blender -b -P scripts/blender/image_to_3d_cleanup.py -- --input out/raw.glb --output out/statue.glb \
    --height-m 1.8 --rotate-z 0 --max-tris 8000 --rebake
```

| Option | Default | Meaning |
|--------|---------|---------|
| `--height-m` / `--width-m` / `--depth-m` / `--keep-scale` | required | Real size in metres along one axis; the others follow |
| `--rotate-z` | 0 | Degrees about Z so the front faces −Y. Render once, look, then set it |
| `--max-tris` | none | Collapse-decimate to this budget |
| `--rebake` | off | New clean UVs + bake the original colours (and a normal map) onto the low mesh in Cycles |
| `--no-normal-map` | off | With `--rebake`: colour only |
| `--remesh` | 0 (off) | Voxel size in metres for a watertight remesh first; needs `--rebake` |
| `--texture-size` | 1024 | Baked texture size, or the most a kept texture may be |
| `--smooth-angle` | 60 | Smooth shading, sharp above this angle; 0 = flat |
| `--split` | none | `loose` = one object per disconnected piece, `<name>_part_NN` |
| `--json` | off | Print the summary as JSON |

What it does every time: joins all meshes, applies transforms, welds, removes loose and
zero-area geometry, fixes normals, sizes in metres, origin at the bottom centre.

**Which mode:**

- **Keep UVs** (no `--rebake`): fastest. Fine when the budget is not far below the input and the
  texture still looks right after decimation. Textures are only shrunk to `--texture-size`.
- **`--rebake`**: the default choice for a big cut (100k → 5k). Fine detail lost from the mesh comes
  back as the normal map; the colour lands on clean UVs. Metal is baked as its base colour (the
  diffuse pass would be black on metal), so the result has roughness `--roughness` and no metalness;
  add PBR afterwards (`pbr-ambientcg.md`) if a part needs to shine.
- **`--rebake --remesh <voxel>`**: when `check_mesh.py` reports open or non-manifold edges, which is
  common for generated meshes. Pick the voxel at about 1/150 of the object's size (0.01 for a 1.5 m
  object). The remesh closes holes but fuses pieces closer than about one voxel and rounds sharp
  edges, so look at thin parts afterwards.

**Triangle budget:** no fixed number (`low-poly-standards.md`). Generated models carry their
likeness in the silhouette, so give them more than a procedural prop of the same size: a few
thousand for a hand-held object, 5-15k for a statue or a large hero prop. Watch the silhouette in
the preview and raise the budget if it turns blocky; GTA's limit is 65,535 vertices per geometry.

## 4. Check against the reference

1. `python scripts/validation/check_mesh.py out/statue.glb --max-tris 8000`: must PASS.
2. `blender -b -P scripts/blender/render_preview.py -- --input out/statue.glb --out out/preview/ --engine eevee --with-ped`:
   put `front.png` next to the reference image and compare silhouette, proportions and colours. If
   the facing is wrong, fix `--rotate-z` and run the cleanup again (not the generation).
3. The 360° check from `SKILL.md` (`--turntable 8`). The back is the AI's guess: if it is wrong or
   empty, generate again with more views, or rebuild that side.

## 5. Export

Same as every other route (`fivem-assets.md`):

```bash
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/statue.glb --name my_statue --out out/fivem
```

A rebaked model exports with its normal map (`normal.sps`, BumpSampler + DiffuseSampler).

## Parts and animation

A generated model is one fused mesh, the one exception to Separate Parts in `SKILL.md`. Say so in
the report. If it must move:

- pieces that are physically apart split with `--split loose`;
- pieces that are fused (an arm on a body, a lid on a box) must be cut in Blender, or that part
  built procedurally and placed on the generated body (a hybrid: generated body, procedural lid).

## Limits

- Hidden sides are guessed and may not match the real object.
- Results differ every run; keep the raw GLB so the cleanup can be repeated.
- Lighting baked into the generated texture (shadows, highlights) stays in the colour map.
- Thin parts (wires, straps, fingers) often come out fused or broken; remesh makes it worse.
- The script is tested on synthetic dense textured meshes (66k tris, several materials, metal,
  parents, wrong scale and facing) through `sollumz_export_ydr.py`; not yet on every provider's output.
