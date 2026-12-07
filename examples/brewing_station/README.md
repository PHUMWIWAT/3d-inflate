# Brewing station (alchemist's table)

A stylised low-poly brewing station built procedurally with Blender Python: a trestle table
with a cauldron on an iron stand, an open book on a lectern, three potion bottles, a candle,
an hourglass, a mortar and pestle, a retort stand, an inkwell with a quill, and papers.

![three-quarter view](preview/turn_315.png)

| | |
|---|---|
| Technique | Procedural (bpy), each prop its own named part |
| Size | 1.60 x 0.82 x 1.29 m (tabletop at 0.85 m) |
| Triangles | 4,408 |
| Parts | 30 (`table_top` is the root; legs, rails, stretcher and every prop hang off it) |
| Texture | `brewing_palette.png`, 64x64 colour-swatch atlas, one material |
| Glow | `candle_flame` and `brew_green` stay separate materials for the emissive shader |
| Checks | `check_mesh.py` PASS; 360-degree turntable checked (`preview/`) |

## Rebuild and export

```bash
blender -b -P examples/brewing_station/build_brewing_station.py -- out/brewing_station
python skills/3d-inflate/scripts/validation/check_mesh.py out/brewing_station/brewing_station.glb
blender -b -P skills/3d-inflate/scripts/blender/render_preview.py -- --input out/brewing_station/brewing_station.glb --out out/brewing_station/turntable --turntable 8 --with-ped
blender -b -P skills/3d-inflate/scripts/export/sollumz_export_ydr.py -- --input out/brewing_station/brewing_station.glb \
    --name brewing_station --resource out/brewing_props --collision-material WOOD_SOLID_MEDIUM \
    --emissive candle_flame,brew_green --test-command
```

The export ends with `RESULT: OK`. Not yet spawn-tested in game (`/spawnprop brewing_station`).

## Parts and pivots

- `table_top` (root, bottom centre of the set), `table_leg_fl/fr/bl/br` (pivot at the top joint),
  `table_apron_l/r`, `table_rail_l/r`, `table_stretcher`
- `cauldron_stand` -> `cauldron_pot`; `lectern` -> `book`; `candle_holder` -> `candle` -> `candle_flame`
- `retort_stand` -> `retort_flask`; `mortar` -> `pestle`; `paper_sheet_l` -> `inkwell` -> `quill`
- `potion_flask_purple`, `potion_bottle_green`, `potion_bottle_blue`, `hourglass`, `scroll`,
  `paper_sheet_r`
- Every prop's origin is at its base, where it rests on the table.
