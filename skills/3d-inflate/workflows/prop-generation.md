# Workflow: Procedural Prop (Sand3D) → FiveM

Use for objects made of geometric parts (lamps, barrels, furniture, machines, plants, rocks) when
code gives better control than Inflate. Paths are from the skill root. Tested end to end with
sand3d 1.7.0, Blender 5.3 and Sollumz 2.9.1 on `examples/sand3d_lantern/`.

```
Sand3D program ─► raw GLB ─► sand3d_prepare.py ─► GLB with palette ─► check + turntable ─► Sollumz ─► FiveM
```

## 0. Setup (once)

- [ ] Python **3.13** or 3.11 (no 3.12 build): `uv venv --python 3.13 .venv-s3d` then
      `uv pip install --python .venv-s3d sand3d`. Record the version: `pip show sand3d`.
- [ ] Blender with Sollumz for steps 3–6 (`fivem-export.md`).

## 1. Plan the parts

- [ ] Write the part tree (like `Lantern → Reservoir, Burner, Chimney, Support, Wire Guard, Handle`),
      the overall size in millimetres, which parts move, which glow, and a triangle ceiling.
- [ ] Find the closest real program: `references/sand3d/examples/README.md`; real names and
      defaults: `references/sand3d/api-reference.md`; keywords in use: `references/sand3d/api-usage.md`.

## 2. Write and run the program

- [ ] Follow `references/sand3d/assembly-guidelines.md`: one builder per part, dimensions as named
      parameters, a head function that only places parts, `facets(n, smooth=False)` for low poly,
      `group` (not `join`/`merge`) so every part stays its own mesh.
- [ ] Colours and glow: `references/sand3d/materials.md`. Mark parts that should light up with
      `emission=`. Avoid see-through glass (it is opaque in game).
- [ ] Run it: `.venv-s3d/Scripts/python build_x.py out/x/x_raw.glb` (millimetres in, metres out,
      origin at the bottom centre).

## 3. Palette texture

Sand3D GLBs have no UVs and no texture, so the exporter would write the prop untextured (white).

- [ ] `blender -b -P scripts/blender/sand3d_prepare.py -- --input out/x/x_raw.glb --output out/x/x.glb`
- [ ] Read the summary: parts, triangles, palette colours (`--max-colors`, default 64) and the glow
      materials it kept.

## 4. Check

- [ ] `python scripts/validation/check_mesh.py out/x/x.glb` → `RESULT: PASS`.
      Non-manifold edges usually mean two parts meet with the same ring of vertices (see
      assembly-guidelines, "Found while building").
- [ ] `blender -b -P scripts/blender/render_preview.py -- --input out/x/x.glb --out out/x/turn --turntable 8 --engine eevee`
      (Eevee shows the palette; workbench shows only flat material colours). Look at every view:
      floating parts, gaps, wrong proportions. Add `--with-ped` once to confirm the size.
- [ ] Fix the program (step 2), not the GLB, and repeat.

## 5. Export to FiveM

- [ ] ```
      blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/x/x.glb --name x \
          --resource out/my_props --collision-material METAL_SOLID_SMALL \
          --emissive auto --light point --test-command
      ```
      `--emissive auto` lights the materials that had `emission=`; `--light point` adds a real light
      at them. Leave both out for a prop that does not glow. Flags: `references/fivem-assets.md`.
- [ ] Expect `RESULT: OK` and a read-back line with the texture embedded.
- [ ] Spawn test: `fivem-export.md`, step "Test in game".

## 6. Moving parts (optional)

Articraft-style programs with `s3d.joint` export at rest. Keep each moving part its own object with
its pivot on the joint frame, then follow `references/rigging-animation.md`.
