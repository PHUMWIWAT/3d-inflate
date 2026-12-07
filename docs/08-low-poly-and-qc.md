# 08 — Low-Poly Standards, Textures and Quality Control

> **Agent version:** the skill reads `references/low-poly-standards.md`, `references/texture-materials.md` and `references/quality-control.md`. This doc is the design record; update the reference when the rules change.

> Added from the "low poly" brief and Sand3D rules 8–10 (inspect → triangle budget → validate separately).
> The numbers below are **suggested starting values**; adjust per server.

## Triangle budget

| Asset type | Examples | Budget (LOD0) |
|------------|----------|---------------|
| Tiny | bottles, cups, phones, food | 100 – 800 |
| Small | small signs, plushies, boxes | 300 – 1,500 |
| Medium | chairs, tables, bins, lanterns | 800 – 3,000 |
| Large | shop signs, cabinets, kiosks | 2,000 – 8,000 |
| Very large | structures, stages | 5,000 – 20,000 |

**LODs** (if made): LOD1 ≈ 50%, LOD2 ≈ 25%, Very Low ≈ 10% of LOD0

## Textures

| Topic | Standard |
|-------|----------|
| Size | Power of two: 128 / 256 / 512 / 1024 (typical props should not exceed 1024) |
| Format in YTD | DDS — DXT1 (no alpha), DXT5 (with alpha) |
| Count | One texture per prop when possible (atlas) |
| Alpha | Only when needed; edges must be colour-bled to avoid seams |
| Mipmaps | On |
| Texel density | Consistent across the whole asset |

## Topology rules

- Mesh is **triangles/quads**, no n-gons at export
- **Manifold** (no open edges) for solid objects
- No duplicate vertices, zero-area faces or overlapping faces
- Normals point outward; hard edges use sharp edges / split normals
- No detail smaller than what is visible at play distance — move it into the texture

## Quality control checklist (`references/quality-control.md`)

### Geometry
- [ ] Triangles ≤ budget for the asset type
- [ ] Manifold / watertight (for solid objects)
- [ ] No duplicate vertices / degenerate faces
- [ ] Normals point the right way
- [ ] Scaled in metres, realistic size
- [ ] Checked against the player scale reference (`references/scale/player_ped_ref.*`, 1.818 m):
      placed beside the prop on the same ground (Z = 0), size looks right in a front render,
      reference removed before export (see [scale reference](../skills/3d-inflate/references/scale/README.md))
- [ ] Origin at bottom centre, transforms applied

### UV / Texture
- [ ] Every face has UVs, within 0–1
- [ ] No unintended UV overlaps (except deliberate mirroring)
- [ ] Texture is power of two, ≤ 1024
- [ ] Alpha edges bled

### Visual
- [ ] Preview renders: front / 45° / side / back
- [ ] Compared with the source image: silhouette matches, colours match
- [ ] No unusual black/white spots or seams

### Game (FiveM)
- [ ] YDR/YTD/YBN/YTYP export succeeded
- [ ] Resource starts with no console errors
- [ ] Spawns by model name
- [ ] Collision works
- [ ] Doesn't disappear when walking away (lodDist correct)

## Validator script (`scripts/validation/check_mesh.py`)

Implemented in [`scripts/validation/check_mesh.py`](../skills/3d-inflate/scripts/validation/check_mesh.py) — **pure Python 3.8+,
no packages**, so any agent can run it. Reads `.glb/.gltf/.obj` (Y-up) and reports in Z-up metres.

```text
$ python scripts/validation/check_mesh.py out/table.glb --type small
tris: 60 / 1500                              OK
degenerate faces: 0                          OK
duplicate faces: 0                           OK
manifold: yes                                OK
winding: consistent                          OK
normals: outward                             OK
uv: in 0..1                                  OK
duplicate verts: 0                           OK
origin: bottom centre                        OK
dimensions (m): 1.20 x 0.80 x 0.75  (X x Y x Z)
vs player (1.818 m): height 41%
RESULT: PASS
```

| Check | Rule | On failure |
|-------|------|-----------|
| tris | ≤ `--max-tris N`, or the upper budget for `--type tiny/small/medium/large/very-large` | FAIL |
| ngons | no faces with > 4 corners (OBJ only; glTF is always triangles) | FAIL |
| degenerate / duplicate faces | none | FAIL |
| manifold | no open or non-manifold edges after welding by position | FAIL (`--allow-open` → WARN for flat signs/cards) |
| winding | neighbouring faces agree | FAIL |
| normals | closed mesh has positive volume (not inside out) | FAIL |
| uv | every face has UVs, all within 0..1 | FAIL |
| duplicate verts | same position+UV+normal stored twice (OBJ: same position) | WARN |
| origin | lowest point Z = 0 and centred in X/Y (`--origin-tol`, default 0.01 m) | FAIL |
| size limit | longest side ≤ `--max-size` (optional) | FAIL |

`--json` prints the same result as JSON. Exit code `0` = PASS (warnings allowed), `1` = FAIL,
`2` = file could not be read.

## Preview render

Provide a script that renders multi-angle previews (Blender headless, Eevee/Workbench) so AIs that can see
images can **check the result visually** before delivering:

```bash
blender -b -P scripts/blender/render_preview.py -- --input out/logo.glb --out out/preview/
# → front.png, three_quarter.png, side.png, back.png
```

Implemented in [`scripts/blender/render_preview.py`](../skills/3d-inflate/scripts/blender/render_preview.py).
Input: `.glb/.gltf/.obj/.fbx/.stl/.blend`. Options:

| Flag | Default | Effect |
|------|---------|--------|
| `--with-ped` | off | Adds `references/scale/player_ped_ref.blend` (1.818 m player) on the camera's right of the prop, on the same ground, facing the camera, in every view. Preview only — nothing is saved |
| `--ped-gap` | `0.4` | Metres between the prop's edge and the ped |
| `--views` | `front,three_quarter,side,back` | Any of `front, three_quarter, side, back, top` |
| `--engine` | `workbench` | `workbench` = fast, no GPU; `eevee` = shaded materials/textures |
| `--size` | `768` | Image size in pixels (square) |
| `--no-ground` | off | Hide the ground plane |

Text output for agents (exit `0` = rendered, `1` = error on stderr):

```text
PREVIEW
dimensions (m): 1.200 x 0.800 x 0.750  (X x Y x Z)
vs player (1.818 m): height 41% of the player
wrote: out/preview/front.png
...
RESULT: OK
```

It also prints a `note:` when the model's lowest point is not at Z = 0 (origin not at the bottom centre).
