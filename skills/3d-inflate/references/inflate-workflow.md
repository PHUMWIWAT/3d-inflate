# Inflate Workflow: PNG → Low-Poly Mesh

Inflate builds a closed 3D mesh from a 2D image: find the silhouette, fill it with triangles, raise the
inside by its distance to the edge (thick middle, thin edge, like a balloon), mirror it for the back,
and project the source image back on as the texture.

The front view matches the image exactly. Sides and back are guessed, so use it for objects that read
from the front: signs, logos, stickers, icons, plushies, food, fruit, pillows, 2D characters, leaves.
For truly 3D objects (cars, chairs) use procedural modeling or image-to-3D (`modeling-techniques.md`).

Why it fits low poly: the edge point count and interior triangle size set the poly count directly,
the result is deterministic, and it runs offline with no GPU or API.

## Pipeline

```
PNG ─► 1.Mask ─► 2.Contour ─► 3.Simplify ─► 4.Triangulate ─► 5.Inflate
     ─► 6.Mirror/Stitch ─► 7.UV ─► 8.Cleanup ─► 9.Validate ─► 10.Export
```

### 1. Mask

- PNG with alpha: `mask = alpha > threshold` (0.5, or 127/255).
- No alpha (white or flat background): key out the colour, or remove the background (e.g. `rembg`).
- Clean with morphological open/close to remove noise and fill small gaps.
- Keep the largest connected component, or every piece above a minimum size when the image has several.

### 2. Contour

- `cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)`
- `RETR_CCOMP` returns outer edges **and holes** (letter "O", donut, wheel). Never use `RETR_EXTERNAL`.

### 3. Simplify — the main poly control

- `cv2.approxPolyDP(contour, epsilon, True)` (Douglas–Peucker).
- `epsilon` ≈ 0.002–0.01 × perimeter. Larger = fewer points = fewer polys, rougher edge.
- Prefer a target edge point count (48–128) and binary-search `epsilon` to reach it.

### 4. Triangulate

- Constrained Delaunay (`triangle` library) with the outline and holes as constraints
  (flags `pQY` + `q20a{max_area}`: min angle 20°, max area, no extra points on the outline).
- Add interior (Steiner) points so the surface can curve; control them with a max triangle area.
- Also add loose points on two rings inset from the outline (8% and 25% of the largest inscribed
  radius): the balloon is steepest near the edge, and without them the surface shows dents there.
- No interior points means no curvature: fine for a flat extrusion (signs, stickers).
- When front and back meet at the outline (no rim), split every edge that joins two outline vertices
  through the inside (common in thin parts) at its midpoint. Otherwise that edge sits at depth 0 on
  both sides and the mesh is non-manifold.

### 5. Inflate

Solve a Poisson equation on the silhouette (∇²h = −4 inside, h = 0 on the edge; multigrid red-black
SOR on a ≤ 512 px grid) and use `q = sqrt(h / h.max())` as the normalized height. For a disk this is an
exact sphere; for a strip it is a rounded tube, so **depth follows the local width** — thin limbs stay
thin. (A plain distance transform makes thin parts as deep as the body and the surface lumpy.)

```python
z_front = r + (T/2 - r) * profile(q)
z_back  = -(r + (T/2 - r) * profile(q) * back_scale)
```

| Profile | Formula of q | Look |
|---------|--------------|------|
| Round (default) | `q` | Balloon (sphere for a disk) |
| Soft | `sqrt(q)` | Fuller, edges drop fast |
| Pillow | `smoothstep(0, 0.6, q)` | Rounded edge, flat middle |
| Flat / Extrude | `1` | Even thickness (signs, coins) |
| Cone | `q²` | Peak in the middle |

- `T` (thickness): total depth in metres. Presets give it either absolute (signs) or relative to the
  natural balloon depth = the diameter of the largest inscribed circle (1.0 = a disk becomes a sphere).
- `r` (rim): half the height of a vertical edge wall, as a fraction of `T`. 0 = front and back meet at
  a sharp edge; 1 = full wall (flat signs).

### 6. Mirror and stitch

- Back = `z → -z` (or a `back_scale` of 0–1 for a shallower back; 0 = flat back for objects lying down).
- Share the edge vertices between front and back so the mesh is closed (manifold).
- With `edge_thickness`, join front and back edges with a quad strip.
- Flip the back's normals so they point outward.

### 7. UVs and texture

- Front: planar projection, `u = x / width`, `v = 1 - y / height`.
- Back: the image mirrored (symmetric objects), a separate back image if given, or a flat/average colour (signs).
- Rim: edge pixel colours, or a thin UV strip.
- One atlas, power-of-two size (see `texture-materials.md`).
- Dilate edge colours 4–8 px outside the alpha so the background never shows at seams.

### 8. Cleanup

- Merge duplicate vertices (`bmesh.ops.remove_doubles`, dist ≈ 1e-5).
- Recalculate normals outward; shade smooth with sharp edges on the rim.
- Over budget: collapse-decimate with the outline locked.
- Origin at bottom centre, scale in metres (real in-game size).

### 9. Validate

```bash
python scripts/validation/check_mesh.py out/logo.glb --type small
```

Flat signs and stickers without a back are open on purpose: add `--allow-open`.
Also render previews with `--with-ped` (see `quality-control.md`).

### 10. Export

GLB/OBJ → Blender + Sollumz → YDR/YTD (`fivem-assets.md`).

## Presets

| Preset | Edge points | Interior max area | Profile | Thickness | Rim | Back | Texture |
|--------|-------------|-------------------|---------|-----------|-----|------|---------|
| `sign` | 128 | none | Flat | 0.03 m | full wall | color | 1024 |
| `sticker` | 72 | none | Flat | 0.005 m | full wall | color | 512 |
| `plush` (default) | 72 | 1/150 of area | Round | 0.8 × natural | none | mirror | 512 |
| `food` | 48 | 1/100 | Round | 0.7 × natural | none | mirror | 512 |
| `pillow` | 48 | 1/100 | Pillow | 0.4 × natural | 0.3 | mirror | 512 |

Every preset value can be overridden with a flag. Typical results: signs 12–700 tris (depends on the
outline), plush/food/pillow 450–1,200 tris.

## The script: `scripts/blender/inflate_from_png.py`

Plain Python 3.8+ — no Blender needed. One-time setup:

```bash
python -m pip install numpy Pillow opencv-python-headless triangle
```

```bash
python scripts/blender/inflate_from_png.py --input in/logo.png --output out/logo.glb --preset sign --width-m 1.2
python scripts/blender/inflate_from_png.py --input in/bear.png --output out/bear.glb --preset plush --height-m 0.5 --max-tris 1200
python scripts/blender/inflate_from_png.py --input in/pizza.png --output out/pizza.glb --preset food --width-m 0.35 --orient flat --back-scale 0
```

| Flag | Default | Effect |
|------|---------|--------|
| `--input` / `--output` | required | Image in; `.glb` (texture embedded) or `.obj` (+ `.mtl` + `_tex.png`) out |
| `--width-m` / `--height-m` | one required | Real size of the object in metres |
| `--preset` | `plush` | `sign`, `sticker`, `plush`, `food`, `pillow` |
| `--thickness` | preset | Total depth in metres |
| `--profile` | preset | `round`, `soft`, `pillow`, `flat`, `cone` |
| `--rim` | preset | Edge wall height as a fraction of the thickness (0–1) |
| `--back` | preset | `mirror` (same image seen from behind), `color` (average colour), `image:path/back.png` (a drawing of the back, same canvas size) |
| `--back-scale` | `1.0` | Back depth vs front; `0` = flat back |
| `--orient` | `upright` | `upright` stands like a sign (front faces −Y); `flat` lies on the ground, image up |
| `--edge-points` | preset | Target total points on all outlines (main detail control) |
| `--interior-area` | preset | Interior max triangle area as a fraction of the silhouette; `0` = none |
| `--max-tris` | none | Budget; edge points and interior density are lowered until it fits |
| `--texture-size` | preset | Max texture side (power of two). `color`/`image` backs share one atlas (front left half, back right half) |
| `--bg` | `auto` | `auto` (alpha, else key out the border colour), `corner`, `none` (whole image as a card), `#rrggbb` |
| `--bg-tol` | `40` | Colour distance for background keying |
| `--alpha-threshold` | `0.5` | Alpha cut-off |
| `--min-component` | `0.002` | Drop pieces smaller than this fraction of the largest (specks) |
| `--debug-dir` | none | Writes `mask.png` and `outline.png` (outlines green, holes red) |
| `--json` | off | JSON result instead of text |

Output (exit `0` = written, `1` = written but still over `--max-tris`, `2` = error on stderr):

```text
INFLATE
mask: alpha
preset: plush  profile: round  orient: upright  back: mirror
outlines: 1  holes: 0  edge points: 72
tris: 828 (front 414, back 414, rim 0)  OK
dimensions (m): 0.400 x 0.322 x 0.400  (X x Y x Z)  thickness 0.323
texture: 512x512
wrote: out/face.glb
RESULT: OK
```

Small images are upscaled to 512 px before tracing, and images above 1024 px are traced at 1024 px.
The mesh is closed (manifold) for every preset and passes `check_mesh.py` without `--allow-open`.

## Tests

```bash
python tests/make_test_images.py      # (source repo only) 18 images: holes, islands, text, thin parts, no alpha, tiny, large, back image
python tests/run_inflate_tests.py     # inflate + check_mesh for each; prints PASS/FAIL per case
```

## Libraries

| Library | Use |
|---------|-----|
| `opencv-python-headless` | mask, contours, approxPolyDP, Poisson grid, sampling |
| `numpy` | math |
| `Pillow` | read/write images |
| `triangle` | constrained triangulation |
| `bpy` | later steps: cleanup, materials, Sollumz export |
| `rembg` (optional) | background removal for photos (not used by the script) |

## Troubleshooting

| Symptom | Cause | Fix |
|---------|-------|-----|
| Jagged, stair-stepped edge | Dense contour, not simplified | Raise epsilon / fewer edge points |
| Spike instead of a dome | Cone profile or too few interior points | Round profile, more interior points |
| Thin parts as deep as the body, lumpy surface | Height from a plain distance transform | Poisson balloon field (step 5) |
| Non-manifold edges / duplicate faces in thin parts | Edges joining two outline vertices at depth 0 | Split them (step 4) |
| Parts read wrong from the side | Inflate guesses depth | Lower `--thickness`, or model that part procedurally |
| White line at texture edges | Background bleeding through alpha | Dilate edge colours before saving |
| Back is black or invisible | Flipped normals | Recalculate normals |
| Holes filled in (solid "O") | `RETR_EXTERNAL` used | `RETR_CCOMP`, pass holes to the triangulator |
