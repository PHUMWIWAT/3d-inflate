# Hurricane lantern (Sand3D)

A low-poly hurricane lantern written as a Sand3D program from five components, the component
example planned in the roadmap: Reservoir, Chimney, Support, Wire Guard and Handle, plus the burner
collar with its wick knob. The glass globe glows and carries a real Sollumz point light in FiveM.

![three-quarter view](preview/turn_315.png)

| | |
|---|---|
| Technique | Procedural, Sand3D 1.7.0 (`build_lantern.py`), 10 facets per turn, flat shaded |
| Size | 0.11 x 0.10 x 0.24 m |
| Triangles | 1,216 |
| Parts | 15 named meshes: `reservoir`, `burner_collar`, `wick_knob`, `chimney_glass`, `support_post` x2, `top_cap`, `guard_rod` x6, `guard_hoop`, `handle` |
| Texture | `sand3d_lantern_palette.png`, 16x16, 3 colours (made by `sand3d_prepare.py`) |
| Glow | `glass_ffc46b` stays its own material: `emissive.sps` plus one point light |
| Checks | `check_mesh.py` PASS; 8-view turntable checked (`preview/`) |

## Rebuild and export

Sand3D needs Python 3.13 or 3.11 (`uv venv --python 3.13 .venv-s3d`, `uv pip install --python .venv-s3d sand3d`).

```bash
.venv-s3d/Scripts/python examples/sand3d_lantern/build_lantern.py out/sand3d_lantern/lantern_raw.glb
blender -b -P skills/3d-inflate/scripts/blender/sand3d_prepare.py -- --input out/sand3d_lantern/lantern_raw.glb --output out/sand3d_lantern/sand3d_lantern.glb
python skills/3d-inflate/scripts/validation/check_mesh.py out/sand3d_lantern/sand3d_lantern.glb
blender -b -P skills/3d-inflate/scripts/blender/render_preview.py -- --input out/sand3d_lantern/sand3d_lantern.glb --out out/sand3d_lantern/turntable --turntable 8 --engine eevee
blender -b -P skills/3d-inflate/scripts/export/sollumz_export_ydr.py -- --input out/sand3d_lantern/sand3d_lantern.glb \
    --name sand3d_lantern --resource out/sand3d_props --collision-material METAL_SOLID_SMALL \
    --emissive auto --light point --test-command
```

The export ends with `RESULT: OK`: a 16x16 BC1 palette on `default.sps`, the glass on
`emissive.sps`, mesh collision, and a point light at (0, 0, 0.11) m in the glass colour. The
read-back confirms the texture and the light. Not yet spawn-tested in game
(`/spawnprop sand3d_lantern`).

## How the program is laid out

- `lantern()` is the head. It builds nothing itself: it places each component once, derives the
  heights from `tank_h`, `burner_h` and `glass_h`, and publishes a `top` anchor.
- One builder per component, each at its own origin with its sizes as keyword parameters.
- The two support posts and six guard rods are copies on `ring()` frames (X points outward, so each
  rod bows out along +X). The handle ends and the post tops share the same radius (48 mm), so the
  handle meets the posts on the brim.
- Every part is in a `group`, never `join`ed, so each stays its own named mesh.
