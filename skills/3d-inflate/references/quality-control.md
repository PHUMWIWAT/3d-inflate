# Quality Control

Run this before delivering any asset. Report what passed and what was not checked.

## 1. Preview renders

```bash
blender -b -P scripts/blender/render_preview.py -- --input out/model.glb --out out/preview/ --with-ped
```

Input: `.glb/.gltf/.obj/.fbx/.stl/.blend`.

| Flag | Default | Effect |
|------|---------|--------|
| `--with-ped` | off | Adds the 1.818 m player (`scale/player_ped_ref.blend`) on the camera's right, on the same ground, facing the camera, in every view. Preview only — nothing is saved |
| `--ped-gap` | `0.4` | Metres between the prop's edge and the ped |
| `--views` | `front,three_quarter,side,back` | Any of `front, three_quarter, side, back, top` |
| `--engine` | `workbench` | `workbench` = fast, no GPU; `eevee` = shaded materials/textures |
| `--size` | `768` | Image size in pixels |
| `--no-ground` | off | Hide the ground plane |

Output (exit `0` = rendered, `1` = error on stderr):

```text
PREVIEW
dimensions (m): 1.200 x 0.800 x 0.750  (X x Y x Z)
vs player (1.818 m): height 41% of the player
wrote: out/preview/front.png
...
RESULT: OK
```

A `note:` line means the lowest point is not at Z = 0 (origin not at the bottom centre).
Open the PNGs and look at them.

## 2. Mesh validator

```bash
python scripts/validation/check_mesh.py out/model.glb --max-tris 5000   # limit optional
```

Pure Python 3.8+, no packages. Reads `.glb/.gltf/.obj` as Y-up and reports Z-up metres
(`--z-up` for an OBJ that is already Z-up).

| Check | Rule | On failure |
|-------|------|-----------|
| tris | ≤ `--max-tris N` when given; otherwise only reported | FAIL |
| ngons | no faces with > 4 corners (OBJ only) | FAIL |
| degenerate / duplicate faces | none | FAIL |
| manifold | no open or non-manifold edges after welding by position | FAIL (`--allow-open` → WARN) |
| winding | neighbouring faces agree | FAIL |
| normals | closed mesh has positive volume | FAIL |
| uv | every face has UVs, all within 0..1 | FAIL |
| duplicate verts | same position+UV+normal stored twice (OBJ: same position) | WARN |
| origin | lowest point Z = 0, centred in X/Y (`--origin-tol`, default 0.01 m) | FAIL |
| size limit | longest side ≤ `--max-size` (optional) | FAIL |

`--json` prints JSON. Exit `0` = PASS (warnings allowed), `1` = FAIL, `2` = file could not be read.

## 3. Checklist

### Geometry
- [ ] Triangles ≤ the job's limit, if one was set; no detail finer than play distance shows
- [ ] Manifold / watertight (solid objects)
- [ ] No duplicate vertices / degenerate faces
- [ ] Normals point outward
- [ ] Real size in metres, checked beside the 1.818 m player in a front render; the reference is not exported
- [ ] Origin at bottom centre, transforms applied

### UV / texture
- [ ] Every face has UVs within 0..1
- [ ] No unintended UV overlaps
- [ ] Texture power of two, ≤ 1024
- [ ] Alpha edges bled

### Visual
- [ ] Renders from front / 3/4 / side / back look right
- [ ] Silhouette and colours match the source image
- [ ] No black/white spots or visible seams

### Game (FiveM)
- [ ] YDR/YTD/YBN/YTYP exported
- [ ] Resource starts with no console errors
- [ ] Spawns by model name
- [ ] Collision works
- [ ] Does not vanish when walking away (lodDist)

Game checks need a running server; if you cannot run one, say so in the report.
