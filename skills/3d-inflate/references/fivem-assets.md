# FiveM Assets (GTA V)

Model tools export GLB/OBJ/STL. FiveM needs YDR/YTD/YTYP, so every asset goes through Blender + Sollumz.

```
[Inflate / Sand3D / Image-to-3D] ─► GLB/OBJ ─► Blender ─► Sollumz ─► .ydr .ytd .ybn .ytyp ─► resource
```

## File formats

| File | What | Needed |
|------|------|--------|
| `.ydr` | Drawable: mesh + shaders of one prop | Yes |
| `.ytd` | Texture dictionary (DDS) | Yes, unless embedded in the ydr |
| `.ybn` | Bounds (collision) | Recommended — without it players walk through |
| `.ytyp` | Archetypes: model name, lodDist, bounding box | Recommended — spawn by name, maps |
| `.ydd` | Drawable dictionary (clothing/peds) | Not for props |
| `.yft` | Fragment (breakable objects, vehicles) | Not for typical props |
| `.ymap` | Places instances in the map | Only to place it in the world |

## Setup

- Blender 4.2 or newer (tested: 5.3).
- Sollumz (tested: v2.9.1) from https://github.com/Sollumz/Sollumz/releases, installed as an
  extension (module `bl_ext.user_default.sollumz`) and enabled.
- Its dependencies (szio, PyMateria) installed from the add-on preferences — without them Sollumz
  can only write CodeWalker XML. The export script checks both and says what is missing.
- Never install or enable add-ons with `--factory-startup` plus `save_userpref`: that overwrites
  the user's preferences. Start Blender normally and use
  `addon_utils.enable(module, default_set=True, persistent=True)`.

## Headless export: `scripts/export/sollumz_export_ydr.py`

```bash
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/model.glb --name my_prop --out out/fivem
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/model.glb --name my_prop \
    --resource out/my_props --test-command
```

What it does:

1. Imports the model, unparents, applies transforms, joins into one mesh named `--name`.
   This join happens only in the exported static prop: keep the parted source file (one named
   object per part, see "Separate Parts" in `SKILL.md`) as the master for rigging later.
2. Converts each material's base-colour image to a BC1 DDS with mips (`scripts/export/dds.py`,
   numpy only), converts the material to the `default.sps` shader and embeds the DDS in the ydr.
   No separate `.ytd` is needed. Materials picked by `--emissive` get an emissive shader instead.
   The glow colour is the diffuse texture (Sollumz has no separate emissive map), so an untextured
   emissive material gets a 4x4 texture in its emission colour (or base colour). The surface glows
   but lights nothing around it: add a Sollumz Light for that (`docs/11-sollumz-emissive-and-collision.md` in the repo, A1 and A7).
   PBR materials (`apply_pbr.py`, `references/pbr-ambientcg.md`): a normal map becomes
   `BumpSampler` (green flipped from glTF/OpenGL to the DirectX convention GTA reads), and a
   roughness/metalness image becomes a grey spec map on `SpecSampler`, with
   `specularFalloffMult` from the mean roughness. Shader: `normal_spec.sps`, `normal.sps` or
   `spec.sps`. Materials without those maps stay on `default.sps`.
3. Adds the attributes Sollumz expects (`UVMap 0`, `Color 1`).
4. Converts to a drawable. Collision: `--collision mesh` embeds a BVH bound built from the mesh
   (no separate `.ybn`), with the `--collision-material` surface; `none` skips it.
5. Builds a ytyp with one archetype (lodDist, HD texture distance, bounding box/sphere,
   `physicsDictionary` set by Sollumz).
6. Exports the binary files, then re-imports the ydr and compares triangles, bounds, texture and
   (with `--emissive`) that the emissive shader is present, plus every PBR shader and its
   `BumpSampler` / `SpecSampler` texture.

| Flag | Default | Meaning |
|------|---------|---------|
| `--input` | — | `.glb/.gltf/.obj/.fbx`, already in metres, origin at the bottom centre, Z up |
| `--name` | — | Model name in game, `[a-z0-9_]{1,63}` |
| `--out DIR` | — | Write `DIR/<name>.ydr` + `.ytyp` |
| `--resource DIR` | — | Create or extend a resource: `stream/` files + regenerated `fxmanifest.lua` |
| `--ytyp` | `<name>` | ytyp name. A ytyp of the same name is replaced, so keep one per prop |
| `--collision` | `mesh` | `mesh` or `none` |
| `--collision-material` | `DEFAULT` | GTA surface: `WOOD_SOLID_MEDIUM`, `PLASTIC`, `METAL_SOLID_MEDIUM`, `CLOTH`, ... |
| `--emissive` | `none` | Glowing materials: `none`, `all`, `auto` (materials with emission in the source, e.g. glTF `emissiveFactor`) or a comma list of material names (`Sign,Bulb`) |
| `--emissive-shader` | `emissive` | `emissive` (default multiplier 1), `emissivestrong` (16), `emissivenight` (night glow by name, untested in game). Opaque only: the texture is BC1 |
| `--emissive-strength` | shader default | `emissiveMultiplier`, 0–16 |
| `--light` | `none` | `point` or `spot`: embed a real Sollumz light that lights up the surroundings (emissive only brightens its own surface) |
| `--light-pos` / `--light-color` | `auto` | Auto: centre and colour of the glowing faces (else model centre, white). Or `x,y,z` / `r,g,b` / `#rrggbb` |
| `--light-each` / `--light-max` | `none` / `8` | Several lights: `island` = one at the centre of every connected glowing piece (each fruit, bulb, gem), `bone` = one per bone that carries glow; the nearest pieces are merged until at most `--light-max` remain. Each light follows its own piece's bone (animated) |
| `--light-intensity` / `--light-range` / `--light-falloff-exp` | `2` / `6` m / `32` | Brightness (Rockstar wall light 1, streetlight 32), falloff distance, falloff exponent |
| `--light-cone` / `--light-dir` | `45` / `0,0,-1` | Spot only: outer cone angle (inner = half), direction |
| `--corona` / `--corona-intensity` / `--corona-only` | `0.5` / `1` / off | Halo sprite around the lamp; `0` = none; `--corona-only` = halo without lighting anything |
| `--light-flash` | `constant` | `candle`, `fire`, `electric`, `strobe`, `disco`, `alarm`, `random`, ... |
| `--light-hours` | `always` | `always`, `night` (20–06) or `H1-H2` |
| `--light-shadows` / `--light-volume` | off / `0` | Dynamic shadows (costly); volume (visible light shaft) intensity |
| `--light-bone` (animated only) | `auto` | Bone the light follows: `auto` (most weight on the glowing faces), `root` (static) or a name |
| `--normal-maps` | `auto` | `auto`: embed a material's normal map (`normal.sps` / `normal_spec.sps`); `off`: ignore it |
| `--spec` | `auto` | `auto`: spec map from roughness/metalness images (`spec.sps` / `normal_spec.sps`); `off`: ignore |
| `--bumpiness` | shader default (1) | Normal map strength in game |
| `--lod-dist` | `100` | Metres before the prop stops drawing |
| `--gen` | `gen8` | `gen8` = Legacy (normal FiveM), `gen9` = Enhanced, `both` |
| `--texture-size` | `1024` | Max texture side (rounded to a power of two) |
| `--xml` | off | Also write CodeWalker XML for inspection |
| `--test-command` | off | With `--resource`: add `client_spawn_test.lua` |
| `--keep-blend` | — | Save the prepared scene for debugging |

Output ends with `RESULT: OK` (exit 0) or `RESULT: PROBLEMS` (exit 1, problems listed). Exit 2 =
error (bad name, Sollumz missing, import failed). Full workflow: `workflows/fivem-export.md`.

Not covered yet: LODs (one LOD only), separate `.ytd` texture dictionaries shared between props,
primitive collision shapes, ymap placement.

## Resource layout

```text
my_props/
├── fxmanifest.lua
├── client_spawn_test.lua      # only with --test-command; remove for production
└── stream/
    ├── bear_plush.ydr         # mesh + embedded texture + embedded collision
    ├── bear_plush.ytyp
    ├── shop_sign.ydr
    └── shop_sign.ytyp
```

Generated from `templates/fivem/fxmanifest.lua`:

```lua
fx_version 'cerulean'
game 'gta5'
lua54 'yes'

this_is_a_map 'yes'

files {
    'stream/bear_plush.ytyp',
    'stream/shop_sign.ytyp'
}

data_file 'DLC_ITYP_REQUEST' 'stream/bear_plush.ytyp'
data_file 'DLC_ITYP_REQUEST' 'stream/shop_sign.ytyp'

client_script 'client_spawn_test.lua'
```

## Spawn test (client)

`templates/fivem/client_spawn_test.lua` adds `/spawnprop <model>` (checks `IsModelInCdimage`,
loads with a 5 s timeout, places the prop 1.5 m in front of the player facing them, on the ground,
frozen) and `/delprops`.

A ped's entity position is about 1.0 m above the ground (pelvis); props use a ground-level origin,
so `PlaceObjectOnGroundProperly` puts them on the floor.

Verified: export, read-back in Sollumz, textured re-renders, and an in-game spawn on a FiveM server
(gen8, embedded texture and collision): the props load, show their textures, are the right size and
stand on the ground. Still check per asset: collision feel and draw distance.
