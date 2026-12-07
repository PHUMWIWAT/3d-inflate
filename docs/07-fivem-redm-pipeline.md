# 07 — Pipeline to FiveM / RedM

> **Agent version:** the skill reads `references/fivem-assets.md` and `references/redm-assets.md`. This doc is the design record; update the reference when the rules change.

> From the chat: Sand3D (and most modeling tools) export GLB/OBJ/STL
> but **not YDR/YTD/YTYP** for FiveM → assets must go through **Blender + Sollumz**.
> The details below were added to make the pipeline complete.

## Overview

```
[Inflate / Sand3D / Image-to-3D]
            │  GLB / OBJ
            ▼
        Blender  ── optimize, UV, material, origin, scale, collision
            │
            ▼
        Sollumz (Blender add-on)
            │
   ┌────────┼─────────┬──────────┐
   ▼        ▼         ▼          ▼
  .ydr     .ytd      .ybn       .ytyp
 (mesh)  (texture) (collision) (archetype)
            │
            ▼
   FiveM resource (stream/ + fxmanifest.lua)
```

## Relevant GTA V file formats

| File | What it is | Required? |
|------|------------|-----------|
| `.ydr` | Drawable — mesh + shaders of a single prop | Required |
| `.ytd` | Texture Dictionary — bundled textures (DDS) | Required (unless embedded in the ydr) |
| `.ybn` | Bounds — collision | Recommended (without it, players walk through) |
| `.ytyp` | Archetype definitions — model name, LOD distance, bounding box | Recommended (spawn by name, maps) |
| `.ydd` | Drawable Dictionary — multiple drawables (clothing/peds) | Not for typical props |
| `.yft` | Fragment — breakable objects/vehicles | Not for typical props |
| `.ymap` | Places instances in the map | When placing in the map |

## Steps in Blender

1. **Import** the GLB/OBJ
2. **Scale** to metres (1 Blender unit = 1 m = 1 GTA unit)
3. **Origin** at the bottom centre, placed at (0,0,0), Z up
4. **Apply transforms** (Ctrl+A → All Transforms)
5. **Check polys / topology** (see [08](08-low-poly-and-qc.md))
6. **One UV set** (UVMap) within 0–1
7. **Material** → convert to a Sollumz shader (usually `default.sps`; use an alpha/cutout shader if there is alpha)
8. **Collision**: build simple bounds (box/composite of primitives or a separate low-poly mesh)
9. **LODs** (optional): High / Med / Low / Very Low
10. **Export** with Sollumz → `.ydr`, `.ytd`, `.ybn`
11. Build the `.ytyp` in Sollumz (archetype: name, lodDist, textureDictionary, physicsDictionary)

Can be run headless: `blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/model.glb --name my_prop`
(the Sollumz add-on must be installed and enabled in the Blender used to run it).

## FiveM resource layout (`templates/fivem/`)

```text
my_props/
├── fxmanifest.lua
└── stream/
    ├── my_prop.ydr
    ├── my_prop.ytd
    ├── my_prop.ybn
    └── my_props.ytyp
```

`fxmanifest.lua`:

```lua
fx_version 'cerulean'
game 'gta5'

this_is_a_map 'yes'   -- if it has a ymap / should load as a map

files {
    'stream/my_props.ytyp',
}

data_file 'DLC_ITYP_REQUEST' 'stream/my_props.ytyp'
```

Spawn test (client):

```lua
local model = `my_prop`
RequestModel(model)
while not HasModelLoaded(model) do Wait(0) end
local pos = GetEntityCoords(PlayerPedId())
local obj = CreateObject(model, pos.x, pos.y + 1.0, pos.z, true, true, false)
PlaceObjectOnGroundProperly(obj)
SetModelAsNoLongerNeeded(model)
```

## RedM (future)

- From the chat: use **Sollumz_RDR** — status is **"under study"** (readiness still needs checking)
- RDR2 uses the same file family (`.ydr`, `.ytd`, `.ytyp` …) but **format versions and shaders differ from GTA V**.
  GTA V files cannot be used in RedM as is; they must be exported with a tool that supports RDR2.
- RedM `fxmanifest.lua`:

```lua
fx_version 'cerulean'
game 'rdr3'
rdr3_warning 'I acknowledge that this is a prerelease build of RedM, and I am aware my resources *will* become incompatible once RedM ships.'
```

- To verify before writing `workflows/redm-export.md`:
  - Whether Sollumz_RDR fully exports ydr/ytd/ytyp, and which Blender version it needs
  - Supported shaders, texture sizes, loading ytyp in RedM
  - Spawn-test a prop on a real RedM server

## Workflow files to write

- `workflows/fivem-export.md` — the steps above as a checklist for the AI to follow
- `workflows/redm-export.md` — draft for now, clearly marking which parts are unconfirmed
