# FiveM Particle Effects (PTFX) on Models

Read when a model needs smoke, fire, sparks, steam, glow dust, drips or any other particle effect
attached to it: props, animated props, vehicles, peds/players or weapons. FiveM (GTA V) only.
Background, Catalyst and what is verified: `docs/15-particles-ptfx-catalyst-fivem.md` in the repo.

## Who makes what

| Piece | Tool | Notes |
|---|---|---|
| Sprite textures (`.dds`, BC3 with alpha) | `scripts/textures/ptfx_sprite.py` | Starter sprites or a sheet from frames |
| Mesh particles (debris, leaves, shells) | normal prop pipeline → `.ydr` | Keep them tiny (tens of triangles) |
| The effect itself (`.ypt`) | `scripts/export/ptfx_ypt.py` (agent, via CodeWalker) | Clone + tune game effects; §0 |
| A fully new effect (`.ypt`) | **Cfx Catalyst** (the user, by hand) | Node editor; no API or batch mode |
| Where it sits on the model | `ptfx_*` empties → `scripts/blender/ptfx_points.py` | Also written by `sollumz_export_ydr.py` |
| FiveM resource that plays it | `scripts/export/fivem_ptfx_resource.py` | Streams `.ypt`, attaches at runtime |

Order of preference: (1) the agent builds a `.ypt` by cloning and tuning a game effect (§0);
(2) a game effect used as is (`core/...`, no `.ypt`); (3) the user builds it in Catalyst (§2-3).

## 0. Building a `.ypt` (agent, no Catalyst)

`ptfx_ypt.py` extracts game particle dictionaries to CodeWalker XML (from the user's own GTA V,
cached in `out/ptfx_cache/`, never commit it), copies the chosen effects with every emitter and
particle rule under new unique names, scales their values, and builds the `.ypt` through
`CodeWalker.Core.dll` (headless, `scripts/export/codewalker_ypt.ps1`), then reads it back to check.
Needs Windows, CodeWalker (`--codewalker` or `CODEWALKER_DIR`) and GTA V Legacy (`--gta`, `GTA5_DIR`,
or found automatically). Ask the user for the CodeWalker folder if it is not found.

1. Find a template close to the wanted look (motion, texture, loop):

   ```bash
   python scripts/export/ptfx_ypt.py search --dict core --match "steam|smoke"
   ```

   Each line shows emitters, shader, texture, spawn rate, life and sprite size in metres. Prefer looped
   effects for attachments, sprite effects (models are refused), and few emitters. Names tell the
   source (`ent_amb_*` ambient, `ent_sht_*`/`exp_*` hits and explosions, `veh_*` vehicles).
2. Write a spec (one `.ypt` = one `dict`; names lower case, unique, not used by the game):

   ```json
   {"dict": "brew_fx", "effects": [
     {"name": "brew_cauldron_steam", "from": "core/ent_amb_cluckb_steam", "emitters": "^ent_amb_cluckb_steam$",
      "size": 0.3, "spread": 0.25, "speed": 0.6, "rate": 0.8, "life": 0.8, "tint": [0.9, 1.0, 0.9]}]}
   ```

   All tweaks multiply the template (1 = same): `size` sprite size, `spread` birth area, `speed`,
   `rate`, `life`, `alpha`, `tint` [r,g,b]. `emitters` (regex) keeps only some layers (drop glow,
   embers, bubbles). Scale `size` and `spread` from the template's metres to the model (a 0.4 m pot
   under a 1.4 m vat: about 0.3).
   `emissive` is not a multiplier: it sets the particles' own glow (0 = none, 1-5 typical). Lit
   templates (`RGBA_lit_soft`, most dust and smoke) are dark at night without it; fireflies, embers
   and sparks need it (`examples/lantern_post/lantern_fx.spec.json`: dust motes → fireflies, emissive 3).
3. `python scripts/export/ptfx_ypt.py build spec.json --out out/my_fx_ypt` → `out/my_fx_ypt/<dict>.ypt`,
   then the resource with `--ypt out/my_fx_ypt/<dict>.ypt --override <point>=<dict>/<effect>` (§4).
4. Tune in game with `/ptfx_set` (scale) and by editing the spec and rebuilding (look).

Limits: Legacy `.ypt` only (FiveM's default build; the resource notes the missing Enhanced one).
Textures stay the template's: `core` textures are referenced (core is always loaded), textures
embedded in another dictionary are copied in. Own textures need clip regions (§2): not supported here.

## 1. Attach points in the model

An attach point is an empty named `ptfx_<label>`; draw it as **Single Arrow**: +Z is the effect's up.
Its position is relative to the model origin (bottom centre for props, the grip for weapons).
Custom properties (in a `.glb` they are glTF extras; export with `export_extras=True`):

| Property | Meaning | Default |
|---|---|---|
| `effect` | ParticleEffectRule name from Catalyst | `--effect` / `--ptfx-effect` |
| `dict` | `.ypt` name (or a game dictionary such as `core`) | `--dict` / `--ptfx-dict` |
| `scale` | Size multiplier (times the empty's uniform scale) | 1 |
| `loop` | 1 looped, 0 one-shot replayed every `interval` ms | 1 |
| `interval` | One-shot repeat time in ms | 2000 |
| `range` | Metres from the player within which it plays | 50 |
| `color`, `alpha` | Tint `#rrggbb` or `[r,g,b]` 0-1, opacity 0-1 (looped only) | — |
| `evo_<name>` | Evolution value 0-1 set at start, e.g. `evo_heat` (looped only) | — |
| `ped_bone` | GTA ped bone id for target ped/player | — |

In a Blender build script:

```python
sys.path.insert(0, "<skill>/scripts/blender"); import ptfx_points
ptfx_points.add_point("steam", (0.0, 0.12, 1.05), effect="myfx_steam", dict_name="myfx", evo_heat=0.6)
ptfx_points.add_point("lid_glow", (0, 0, 1.1), effect="myfx_glow", dict_name="myfx", parent=rig, bone="lid")
```

A point parented to a bone (`parent=rig, bone=...`) follows that bone in game (animated props).

Getting the points out:

- Static prop: `sollumz_export_ydr.py` reads them automatically and writes
  `<resource>/ptfx/<name>.ptfx.json` (or `<out>/<name>.ptfx.json`). It prints one `ptfx point` line each.
- Anything else (animated rig `.blend`, posed weapon, a vehicle or ped model you only place points on):

  ```bash
  blender -b -P scripts/blender/ptfx_points.py -- --input out/chest_rig.blend --model treasure_chest \
      --out out/chest.ptfx.json --dict myfx [--target object|vehicle|ped|weapon]
  ```

`weapon_pose.py` and `image_to_3d_cleanup.py` keep only meshes: add the points **after** them, on
the final model.

## 2. Sprite textures for Catalyst

```bash
python scripts/textures/ptfx_sprite.py --procedural smoke --size 256 --name myfx_smoke --out out/ptfx_tex
python scripts/textures/ptfx_sprite.py --procedural spark --additive --color "#ffb040" --name myfx_spark --out out/ptfx_tex
python scripts/textures/ptfx_sprite.py --frames out/flame_frames --cell 128 --name myfx_flame_sheet --out out/ptfx_tex
```

Kinds: `soft` (round glow), `spark` (streak), `ring` (shockwave), `smoke` (noisy puff). Sprites are
white with the shape in alpha, so Catalyst's Color behavior colours them. `--additive` bakes alpha
into colour on black for Add-blended effects (fire, sparks, glow). A sheet's grid is rounded to
powers of two (6 frames → 4 × 2); the printed line gives the Clip Regions and Draw Sprite settings.
Animated sheets depend on the game-wide `ptxclipregions.dat` (see docs/15): prefer single-frame
sprites until that is verified in FiveM.

## 3. Hand-off to the user (Catalyst)

Tell the user, per effect: the dictionary (collection) name, each effect (ParticleEffectRule) name,
which `.dds` files to import, the blend mode (`Add` for fire/sparks/glow, `Normal` for smoke/dust),
loop or one-shot (Number of Loops `-1` for looped attachments), and any evolution names used in
`evo_*`. Export **Legacy and Enhanced** to one folder.

## 4. The FiveM resource

```bash
python scripts/export/fivem_ptfx_resource.py --resource out/my_fx \
    --ypt out/catalyst/myfx_legacy.ypt --ypt out/catalyst/myfx_enhanced.ypt \
    --points out/my_props/ptfx --depends my_props --test-command
```

- `*_legacy.ypt` → `stream/`, `*_enhanced.ypt` → `stream_enhanced/`, both renamed to `<dict>.ypt`.
- Quick attachments without Blender: `--attach TARGET:MODEL:DICT/EFFECT[@x,y,z][~rx,ry,rz][#bone][*scale][!]`

  ```text
  vehicle:adder:core/veh_exhaust_afterburner#exhaust   vehicle bone by name
  ped:player:myfx/myfx_aura#24818                      every player, ped bone id (spine)
  weapon:w_me_clawhammer:myfx/myfx_spark@0,0,0.3!      held weapon, one-shot every 2 s
  object:brew_station:myfx/myfx_steam@0,0.12,1.05      a prop
  ```

  Ped bone ids: 57005 right hand, 18905 left hand, 31086 head, 24818 spine 3, 11816 pelvis,
  14201 left foot, 52301 right foot.
- Swap the effect of a point from `--points` without touching the model:
  `--override LABEL=DICT/EFFECT[*scale]`, e.g. `--override cauldron_steam=brew_fx/brew_cauldron_steam*1`
  (game effect while testing, then the Catalyst one).
- The resource scans nearby entities every `--scan-ms` and starts/stops effects by range. It also
  exports `PlayOnEntity`, `PlayAtCoord`, `StartOnEntity`, `Stop`, `SetEvolution` for other resources
  (e.g. turn `heat` up while a brewing station works).
- **One resource for the model and its effects**: give `--resource` the prop resource that
  `sollumz_export_ydr.py` / `sollumz_export_animated.py` wrote (no `--depends`). Its `fxmanifest.lua`
  is kept and the particle scripts are added in a marked `-- [ptfx]` block (refreshed, never
  repeated, on later runs); the `.ypt` goes into the same `stream/`. The output says `merged:`. Run
  it after the model export, which rewrites the manifest. Example: `examples/lantern_post/`.
- Must end with `RESULT: OK`. Read the `note:` lines: a dictionary that is not streamed is assumed to
  be a game one; a dictionary with only one game build is invisible on the other.

## 5. In game (the user's to run)

`ensure my_props` then `ensure my_fx` in `server.cfg`. Spawn the prop (`/spawnprop`), then:
`/ptfx_debug` (pink markers at attach points), `/ptfx <dict> <effect>` (try an effect in front of
you), `/ptfx_hand <dict> <effect>`, `/ptfx_list`, `/ptfx_set <n> <effect|dict/effect> [scale]` (swap
attachment n live, to choose an effect where it will play), `/ptfx_stop`.

## Worked example

`examples/brewing_station/` in the repo: `add_ptfx_points.py` places two steam points from the model
(material and part positions), the export and resource commands are in its README, and
`render_ptfx_preview.py` + `make_gif.py` make a Blender particle preview GIF of the placement (Cycles:
Eevee does not give particle age to materials). Always call such a GIF a preview, not the game effect.
`examples/brewing_station/brew_fx.spec.json` is a worked `ptfx_ypt.py` spec (cauldron steam cloned from
the Cluckin' Bell vat steam, flask wisp from the dry ice vent). `examples/brewing_station/catalyst/` is
a hand-off kit for when the user builds an effect in Catalyst instead.

## Rules

- Never claim an effect looks right: nobody saw it in game. Report what was generated and verified
  (tests, file layout) and what is the user's to check.
- Effect names in `config.lua` must match the Catalyst names exactly (case included).
- Effects are client-side; the generated resource runs on every client, so all nearby players see
  attachments. One-shots from `PlayOnEntity` are local unless `networked = true`.
- Keep particle budgets low: few emitters, short lifetimes, ranges of 30-60 m.
- Verified in game: prop attach points (offsets from the model origin) and looped game effects.
  A Blender preview shows placement only, never the look: game effects differ (`ent_amb_steam` is a
  thin plume). To pick a look, have the user try names in place with `/ptfx_set <n> <effect> [scale]`.
- Not verified in game yet (say so): bone-space offsets on animated props, the one-shot-on-bone
  fallback (plays at the bone position without offset), `stream_enhanced`, and the exact argument
  lists of the networked natives.
