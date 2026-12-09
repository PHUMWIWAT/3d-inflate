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

**A sheet of several objects** (a weapon set, a prop collection, a character turnaround with
extras) is cut into one GLB per object first. Pieces closer than `--group-gap` (default 1 % of the
whole sheet) join one group, so a mace whose head and shaft came out as separate pieces stays one
mace. Files are numbered left to right as seen from the front, each with its origin at its own
bottom centre, original texture and scale kept:

```bash
blender -b -P scripts/blender/image_to_3d_cleanup.py -- --input out/raw.glb --rotate-z -90 \
    --extract-groups out/pieces --name weapon
```

Look at the printed sizes (or render the pieces) to tell which file is which, then clean each one
with its own real size.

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
| `--fill-holes` | 64 | Close the shell: drop fins and flap faces, open bow-tie rims, cap holes up to this many edges; 0 = off |
| `--split` | none | `loose` = one object per disconnected piece, `<name>_part_NN`; `groups` = pieces closer than `--group-gap` joined, `<name>_NN` |
| `--group-gap` | 0.01 | Distance that joins pieces into one group, as a fraction of the bounding-box diagonal |
| `--extract-groups DIR` | off | Write each group as `DIR/<name>_NN.glb` (original texture and scale) and stop |
| `--json` | off | Print the summary as JSON |

What it does every time: joins all meshes, applies transforms, welds, removes loose and
zero-area geometry, closes small holes, fixes normals, sizes in metres, origin at the bottom centre.

Generated shells are rarely closed. Tripo output had in every object: small holes (4-70 open
edges), the odd fin (an edge with three faces, usually a stray flap triangle) and bow-tie vertices
where a hole's rim passes the same vertex twice. A plain hole fill over a bow-tie rim cannot face
one way on both sides and flips the winding, so `--fill-holes` first removes flaps and the faces
around bow-tie vertices, then caps, and runs again after decimation. It keeps the shape, unlike
`--remesh`.

**Which mode:**

- **Keep UVs** (no `--rebake`): fastest. Fine when the budget is not far below the input and the
  texture still looks right after decimation. Textures are only shrunk to `--texture-size`.
- **`--rebake`**: the default choice for a big cut (100k → 5k). Fine detail lost from the mesh comes
  back as the normal map; the colour lands on clean UVs. Metal is baked as its base colour (the
  diffuse pass would be black on metal), so the result has roughness `--roughness` and no metalness;
  add PBR afterwards (`pbr-ambientcg.md`) if a part needs to shine.
- **`--rebake --remesh <voxel>`**: when `check_mesh.py` still reports open or non-manifold edges
  after the default hole fill (badly broken shells). Pick the voxel at about 1/150 of the object's size (0.01 for a 1.5 m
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
- Thin bands of texture (inlaid lines, engravings) can smudge a little in the rebake at 1024 px on
  a busy object; raise `--texture-size` to 2048 for a hero prop.
- Tested on a real Tripo sheet (six weapons, 31.6k tris, 8192 px texture): extracted into six
  groups, each rebaked to 1.5-3k tris, all passing `check_mesh.py` and exported through
  `sollumz_export_ydr.py` with read-back OK; and on synthetic meshes (`tests/run_image_to_3d_tests.py`).
  Not yet on Hunyuan3D, Rodin or Meshy output, and not spawn-tested in game.
- Weapons made this way are props (`.ydr`) until posed: `scripts/blender/weapon_pose.py` puts the
  origin at the grip (head along +Z, wide side along X), `sollumz_export_ydr.py
  --weapon-skeleton` adds the weapon bones, then `fivem_addon_weapon.py` builds the add-on
  weapon (`fivem-weapons.md`). The Tripo weapon sheet went this way into six add-on weapon
  resources (BAT, NIGHTSTICK, DAGGER, MACHETE, BATTLEAXE, POOLCUE templates); not tested in game.
