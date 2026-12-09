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

## PBR variant (ambientCG)

The same model with CC0 PBR materials on the table and the cauldron only; every other prop keeps
the palette and the liquid keeps `brew_green`:

![PBR variant](preview/pbr_three_quarter.png)

```bash
cd skills/3d-inflate
python scripts/textures/ambientcg.py get Planks037A --out textures/ambientcg
python scripts/textures/ambientcg.py get Metal064 --out textures/ambientcg
blender -b -P scripts/blender/apply_pbr.py -- --input ../../examples/brewing_station/brewing_station.glb     --output out/brewing_station_pbr.glb --tile-m 0.6     --pbr "table_*=textures/ambientcg/Planks037A_1K-JPG"     --pbr "cauldron_*:brewing_palette=textures/ambientcg/Metal064_1K-JPG"
python scripts/validation/check_mesh.py out/brewing_station_pbr.glb --allow-uv-tiling
```

`check_mesh.py` PASS (UV tiling WARN). The Sollumz export gives `RESULT: OK`: the palette stays
on `default.sps` (64x64), planks and metal go on `normal_spec.sps` with diffuse (AO baked in),
normal and spec maps, each 1024x1024 BC1; the read-back shows `BumpSampler`, `DiffuseSampler`
and `SpecSampler`. Materials: Planks 037 A and Metal 064 from ambientCG.com, CC0 1.0.

## Steam (particle effects)

Two particle attach points: steam over the cauldron and a thin wisp from the retort flask. They use
the game's own effect `core/ent_amb_steam`, so the resource works without making a `.ypt` in Catalyst.

![steam preview](preview/ptfx_steam.gif)

The GIF is a **Blender preview** (Cycles particles standing in for the steam) that shows where the
effect sits. It is **not** what `ent_amb_steam` looks like: tested in game, that is a thin, straight
vent plume (at scale 0.35 a narrow column), while the GIF shows a full billowing steam. To get close to
the GIF, try other game effects in place with `/ptfx_set` (below) or build the steam in Catalyst.

| Point | Position (m) | Effect | Scale |
|---|---|---|---|
| `cauldron_steam` | top of the green brew (-0.01, 0.14, 1.26) | `core/ent_amb_steam` | 0.35 |
| `flask_wisp` | mouth of the retort flask (-0.38, 0.00, 1.21) | `core/ent_amb_steam` | 0.12 |

Points are read from the model (`brew_green` faces, `retort_flask` part), so they follow a rebuild.
The points as JSON: [`brewing_station.ptfx.json`](brewing_station.ptfx.json).

```bash
blender -b -P examples/brewing_station/add_ptfx_points.py -- out/brewing_station
blender -b -P skills/3d-inflate/scripts/export/sollumz_export_ydr.py -- --input out/brewing_station/brewing_station_ptfx.glb \
    --name brewing_station --resource out/brewing_props --collision-material WOOD_SOLID_MEDIUM \
    --emissive candle_flame,brew_green --test-command
python skills/3d-inflate/scripts/export/fivem_ptfx_resource.py --resource out/brewing_fx \
    --points out/brewing_props/ptfx --depends brewing_props --test-command
# preview GIF (optional)
blender -b -P examples/brewing_station/render_ptfx_preview.py -- \
    --input out/brewing_station/brewing_station_ptfx.glb --out out/brewing_station/ptfx_frames
python examples/brewing_station/make_gif.py out/brewing_station/ptfx_frames examples/brewing_station/preview/ptfx_steam.gif
```

Both exports end with `RESULT: OK` (the prop still reads back with 4,408 tris; the points are not
part of the mesh). The effect name `ent_amb_steam` is in the `core` dictionary according to a public
dump of GTA V's particle names.

**Tested in game (FiveM):** `ensure brewing_props`, `ensure brewing_fx`, `/spawnprop brewing_station`.
Both effects play, and `/ptfx_debug` puts its pink markers exactly on the brew surface and the flask
mouth, so the attach points line up with the model. The steam itself is the thin `ent_amb_steam` plume.

Trying other looks on the spot (live, until the resource restarts; `/ptfx_list` gives the numbers):

```text
/ptfx_set 1 ent_amb_steam 1.0
/ptfx_set 1 ent_amb_steam_vent_round 0.6
/ptfx_set 1 ent_amb_foundry_steam 0.3
/ptfx_set 1 ent_amb_steam_pipe_hvy 0.5
/ptfx_set 1 ent_amb_smoke_general 0.3
```

All five names are in `core` according to the public dump; how each looks is untested. Put the one you
like into `dict`/`effect`/`scale` in `out/brewing_fx/config.lua` (or on the points, and rebuild).

### Own steam without Catalyst (`brew_fx.ypt`)

[`brew_fx.spec.json`](brew_fx.spec.json) clones two game effects under new names and scales them to
this model: the cauldron gets the steam layer of the Cluckin' Bell factory vat (`ent_amb_cluckb_steam`,
billowing and rising) at 0.3× size, the flask the dry ice vent wisp at 0.35×. CodeWalker builds the
`.ypt` (needs CodeWalker and GTA V on the machine):

```bash
set CODEWALKER_DIR=E:\path\to\CodeWalker
python skills/3d-inflate/scripts/export/ptfx_ypt.py build examples/brewing_station/brew_fx.spec.json --out out/brew_fx_ypt
python skills/3d-inflate/scripts/export/fivem_ptfx_resource.py --resource out/brewing_fx \
    --points out/brewing_props/ptfx --depends brewing_props --test-command \
    --ypt out/brew_fx_ypt/brew_fx.ypt \
    --override cauldron_steam=brew_fx/brew_cauldron_steam*1 --override flask_wisp=brew_fx/brew_flask_wisp*1
```

To change the look, edit the multipliers in the spec (`size`, `rate`, `life`, `speed`, `spread`,
`alpha`, `tint`) and build again. Not seen in game yet.

To build a steam from scratch instead, the [`catalyst/`](catalyst/README.md) kit has textures, names and
a node-by-node Catalyst recipe.

## Parts and pivots

- `table_top` (root, bottom centre of the set), `table_leg_fl/fr/bl/br` (pivot at the top joint),
  `table_apron_l/r`, `table_rail_l/r`, `table_stretcher`
- `cauldron_stand` -> `cauldron_pot`; `lectern` -> `book`; `candle_holder` -> `candle` -> `candle_flame`
- `retort_stand` -> `retort_flask`; `mortar` -> `pestle`; `paper_sheet_l` -> `inkwell` -> `quill`
- `potion_flask_purple`, `potion_bottle_green`, `potion_bottle_blue`, `hourglass`, `scroll`,
  `paper_sheet_r`
- Every prop's origin is at its base, where it rests on the table.
