# 04 — The Inflate Technique: PNG → Low-Poly Mesh

> **Agent version:** the skill reads `references/inflate-workflow.md`. This doc is the design record; update the reference when the rules change.

> The original chat only stated the brief: "sculpt 3D models from PNG with the Inflate principle, low poly,
> can copy anything that is an image" (the first answer with the details failed to load). This file fills in
> the technical details.

## What is Inflate?

**Inflate** (also *balloon / sketch-based inflation*) builds a 3D model from a 2D image by:

1. Finding the object's **silhouette** (outline) in the image
2. Creating a flat surface inside the outline
3. **"Inflating"** the surface along the depth axis — thick in the middle, thin at the edges, like blowing up a balloon
4. Mirroring it to make the back, giving a fully closed shape
5. Projecting the original image back on as the texture

The result is a model that **looks exactly like the image from the front** and has rounded thickness when rotated.
Good for: signs, logos, stickers, icons, toys, plushies, fruit, food, 2D cartoon characters, leaves, decorations.

## Why Inflate fits "low poly, copy any image"

| Property | Reason |
|----------|--------|
| **Copies any image** | Needs only the alpha/silhouette; it doesn't need to understand what the image is |
| **Low poly** | Edge point count + interior grid density are directly controllable |
| **Sharp texture** | Uses the source image as the texture directly; nothing is regenerated |
| **Deterministic** | Same image + same settings = same model every time (repeatable/editable) |
| **No GPU/API needed** | Runs locally in Python/Blender |

Limitation: it does not create side/back detail that isn't in the image. Truly 3D objects (cars, chairs)
should use procedural modeling (Sand3D/bpy) or image-to-3D instead (see [06](06-modeling-techniques.md)).

---

## Step-by-step pipeline

```
PNG ─► 1.Mask ─► 2.Contour ─► 3.Simplify ─► 4.Triangulate ─► 5.Inflate
     ─► 6.Mirror/Stitch ─► 7.UV ─► 8.Cleanup ─► 9.Validate ─► 10.Export
```

### 1. Build a mask from the image

- PNG **with alpha**: `mask = alpha > threshold` (usually 0.5 or 127/255)
- PNG **without alpha** (white/flat background): key out the colour or use a background-removal model (e.g. rembg)
- Clean up: morphological open/close to remove noise and fill small gaps
- Keep only the large connected component (or every piece above a minimum size if the image has several)

### 2. Find the outline (contour)

- `cv2.findContours(mask, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)`
- `RETR_CCOMP` returns both outer edges **and holes** — essential for images like the letter "O", donuts, steering wheels

### 3. Reduce points (simplify) — the main poly control

- `cv2.approxPolyDP(contour, epsilon, True)` (Douglas–Peucker)
- `epsilon` = a fraction of the perimeter, e.g. 0.002–0.01 × perimeter
- Larger epsilon → fewer points → fewer polys, but rougher edges
- Recommended: set a **target edge point count** (e.g. 48–128) and binary-search epsilon

### 4. Triangulate inside the silhouette

- Use **Constrained Delaunay Triangulation** (e.g. the `triangle` library or `mapbox_earcut`)
- Pass the outline + holes as constraints
- Add **interior points** (Steiner points) so the surface can curve — controlled by max area
  - `triangle` flags such as `"pq30a{max_area}"` (q = minimum angle 30°, a = maximum area)
- No interior points = cannot inflate (flat like a sign plate) — fine if plain extrusion is wanted

### 5. Inflate (raise the height)

Compute each point's height `z` from its **distance to the edge** (distance transform):

```python
dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)   # distance to edge (px)
d = dist[y, x] / dist.max()                           # normalize 0..1
z = thickness * profile(d)
```

The **profile** defines the look:

| Profile | Formula | Look |
|---------|---------|------|
| Round (balloon) | `sqrt(1 - (1-d)**2)` | Circular rounded — recommended default |
| Soft | `d ** 0.5` | Soft, edges slope quickly |
| Pillow | `smoothstep(0, 0.3, d)` | Rounded edges, flat middle (pillows, signs) |
| Flat / Extrude | `1` | Uniform thickness (signs, coins) |
| Cone | `d` | Pointed peak in the middle |

Parameters:

- `thickness` — total thickness (game metres), e.g. signs 0.02–0.05 m, plushies 0.3–0.5 × width
- `edge_thickness` — minimum edge thickness (so it isn't knife-thin) → builds a vertical rim strip
- Advanced option: solve a **Poisson / Laplace** equation on the mesh (∇²z = −c, z = 0 on the edge) for a smoother surface than the distance transform

### 6. Mirror and stitch

- Build the back with `z → -z` (or unequal thickness: back_scale 0.3–1.0)
- **Share edge vertices** between front and back → closed mesh (watertight / manifold)
- With `edge_thickness`: build a quad strip joining the front and back edges
- Flip the back's normals so they point outward

### 7. UVs and texture

- **Front**: planar projection — `u = x / width`, `v = 1 - y / height` → pixel-exact source image
- **Back** (choose one):
  - The same image mirrored — simple, good for symmetric objects
  - A separate back image (if the user provides one)
  - A flat/average colour of the image — good for signs
- **Edge (rim)**: colour from the edge pixels, or a thin UV strip
- Texture in a single atlas, power-of-two size (256/512/1024) — see [08](08-low-poly-and-qc.md)
- Dilate/bleed edge colours 4–8 px outside the alpha so background colour doesn't show at seams

### 8. Cleanup

- Merge duplicate vertices (`bmesh.ops.remove_doubles`, distance ~1e-5)
- Recalculate normals to point outward
- Shade smooth + **Auto Smooth / sharp edges** at the rim
- (If over budget) Collapse decimate with the outline locked
- Put the **origin** at the bottom centre (important for props placed on the ground)
- Scale to **metres** so it matches real in-game size

### 9. Validate

- Triangle count ≤ budget
- Manifold / no open edges
- No zero-area faces, no flipped normals
- UVs within 0–1, no unintended overlaps

### 10. Export

- GLB/OBJ for preview → Blender + Sollumz → YDR/YTD (see [07](07-fivem-redm-pipeline.md))

---

## Recommended presets

| Preset | Edge points | Max area (fraction) | Profile | Thickness | Approx. tris |
|--------|-------------|---------------------|---------|-----------|--------------|
| `sign` (signs/logos) | 64–160 | no interior points | Flat + rim | 0.02–0.05 m | 200–700 |
| `sticker` (decals) | 48–96 | no interior points | Flat | 0.005 m | 100–400 |
| `plush` (plushies/soft things) | 48–96 | 1/150 of area | Round | 0.4 × width | 600–1,500 |
| `food` (food/fruit) | 32–64 | 1/100 | Round/Soft | 0.6 × width | 400–1,000 |
| `pillow` (pillows/cushions) | 32–64 | 1/100 | Pillow | 0.25 × width | 400–1,000 |

## Example CLI the script should have

```bash
python scripts/blender/inflate_from_png.py \
  --input input/logo.png \
  --output out/logo.glb \
  --preset sign \
  --width-m 1.2 \
  --edge-points 96 \
  --max-tris 800 \
  --back mirror        # mirror | color | image:path/back.png
```

Or run through Blender headless:

```bash
blender -b -P scripts/blender/inflate_from_png.py -- --input input/logo.png --output out/logo.blend
```

## Python libraries

| Library | Used for |
|---------|----------|
| `opencv-python` | mask, contours, approxPolyDP, distance transform |
| `numpy` | math |
| `Pillow` | read/write PNG, resize textures |
| `triangle` or `mapbox_earcut` | Constrained Delaunay / triangulation |
| `trimesh` | assemble the mesh, watertight check, export GLB/OBJ |
| `bpy` (Blender) | cleanup, UVs, materials, Sollumz export |
| `rembg` (optional) | remove backgrounds from images without alpha |

## Common problems

| Symptom | Cause | Fix |
|---------|-------|-----|
| Jagged/stair-stepped edges | Contour too dense + not simplified | Raise epsilon / fewer edge points |
| Inflates into a spike | Cone profile or too few interior points | Use Round + more interior points |
| Narrow parts (tails, legs) unusually flat | Low distance-transform values in narrow areas | Normalize per part or use a minimum thickness |
| White line at texture edges | Background colour bleeding through alpha | Dilate edge colours before saving the texture |
| Back is black/invisible | Flipped normals | Recalculate normals, check backface culling |
| Holes disappear (solid "O") | Using `RETR_EXTERNAL` | Use `RETR_CCOMP` and pass holes to the triangulator |
