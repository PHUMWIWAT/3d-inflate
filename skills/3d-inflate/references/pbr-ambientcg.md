# PBR Materials from ambientCG

[ambientCG](https://ambientcg.com) gives free PBR materials (wood, metal, stone, fabric,
ground ...) under **CC0 1.0**: free for commercial use, no attribution required. This skill
uses them **next to** the low-poly pipeline, not instead of it: a model keeps its flat palette
or inflate texture on most parts, and only the parts that need a real surface (a wooden top, a
metal pot, a stone base) get a PBR material.

## When to use it

| Use PBR | Keep flat colour / palette |
|---------|----------------------------|
| Large surfaces seen up close: table tops, floors, walls, crates, barrels, metal bodies | Small props and details (bottles, candles, papers), where a texture is lost at play distance |
| Realistic or semi-realistic servers | Stylised / cartoon look, signs, stickers, logos |
| Material reads from grain or wear (wood, rust, concrete, fabric) | Glow parts (`--emissive`), liquids, glass |

Mixing is normal: stylised shapes with real surfaces on two or three big parts.

## Steps

1. **Find a material** (run from the skill folder):
   ```bash
   python scripts/textures/ambientcg.py search wood planks --limit 5
   python scripts/textures/ambientcg.py search rusty metal --sort downloads
   ```
   Each line shows the id, maps (`color, normal, roughness, metalness, ambient-occlusion,
   displacement, opacity`), the technique and the download sizes. Look at
   `https://ambientcg.com/a/<id>` when the name alone is not enough.
2. **Download it** (1K is enough for props; FiveM caps props at 1024):
   ```bash
   python scripts/textures/ambientcg.py get Planks037A --res 1K --out textures/ambientcg
   ```
   This writes `textures/ambientcg/Planks037A_1K-JPG/` with only the map images and
   `material.json` (id, maps, licence, credit line). Running it again reuses the folder.
3. **Apply it** to parts of the model in Blender:
   ```bash
   blender -b -P scripts/blender/apply_pbr.py -- --input out/station.glb --output out/station_pbr.glb \
       --pbr "table_*=textures/ambientcg/Planks037A_1K-JPG" \
       --pbr "cauldron_*:brewing_palette=textures/ambientcg/Metal064_1K-JPG" --tile-m 0.6
   ```
   - `PATTERN=FOLDER`: the pattern matches **object names** first (all faces of each matching
     part change), then **material names** if no object matches.
   - `OBJECT:MATERIAL=FOLDER`: only the faces of that material on those objects change. Use it
     to keep a liquid, glass or glow material on the same part.
   - Parts that match nothing keep their material. Objects, names, parents and pivots are kept.
   - Exit `1` means a pattern matched nothing; the script lists the names it saw.
4. **Validate**, with tiling allowed:
   ```bash
   python scripts/validation/check_mesh.py out/station_pbr.glb --allow-uv-tiling
   ```
5. **Look** at it with materials, all the way round (Workbench does not show textures):
   ```bash
   blender -b -P scripts/blender/render_preview.py -- --input out/station_pbr.glb --out out/turntable --engine eevee --turntable 8
   ```
6. **Export** as usual with `sollumz_export_ydr.py` (see FiveM below).

## UVs and tiling

- `--uv box` (default) makes new UVs for the changed faces by box projection in world metres.
  The texture repeats every `--tile-m` metres on every part, so texel density is even across the
  model. This is the right choice for palette-atlas, Sand3D and bpy models, whose UVs are tiny
  points on a swatch.
- `--uv keep --uv-scale N` keeps the model's own UVs (a careful unwrap) and repeats N times.
- Pick `--tile-m` from the real size the texture shows: planks ~0.5-1 m, bricks ~1-2 m, rusty
  sheet metal ~0.5 m, ground ~2-4 m. Check the grain size against the player in the preview.
- Tiled UVs go outside 0..1. That is fine in glTF and in GTA (samplers wrap); `check_mesh.py`
  reports it as a WARN only with `--allow-uv-tiling`.
- Box projection makes seams on curved parts where the dominant axis changes. Noisy materials
  (rust, stone, ground) hide them; straight grain (planks) shows them, so use planks on boxy parts.

## How the material is built

`apply_pbr.py` makes one Principled BSDF per ambientCG material (`pbr_<id>`):

| ambientCG map | Used as |
|---------------|---------|
| `Color` | Base Color (sRGB). `AmbientOcclusion` is multiplied in and baked into one image (`--ao off` to skip) |
| `Roughness` | Roughness (Non-Color) |
| `Metalness` | Metallic (Non-Color); 0 when the asset has none |
| `NormalGL` | Normal Map node, `--normal-strength` (default 1). `NormalDX` is used with green flipped only if there is no GL map |
| `Opacity` | Alpha, clip mode (leaves, fences, decals) |
| `Displacement` | Not used: low-poly meshes have no geometry to displace |

Maps larger than `--max-res` (1024) are scaled down. The glTF exporter packs Roughness and
Metalness into one metallic-roughness image itself.

## FiveM export

`sollumz_export_ydr.py` turns each PBR material into a GTA shader, all maps embedded as BC1 DDS
with mips (no `.ytd`):

| glTF material | GTA V | Notes |
|---------------|-------|-------|
| Base colour (AO baked in) | `DiffuseSampler` `<name>_d` | as before |
| Normal map | `BumpSampler` `<name>_n` | green flipped: glTF is OpenGL (+Y), GTA reads DirectX (-Y). `--bumpiness` sets strength |
| Roughness + metalness | `SpecSampler` `<name>_s` | grey: intensity = (1 - roughness)^1.5 x (0.35 + 0.65 x metalness), read from red (`specMapIntMask` 1,0,0) |
| Mean roughness | `specularFalloffMult` | (1 - mean roughness) x 512, clamped 8-512 (glossiness; GTA default 100) |

Shader: `normal_spec.sps` (both), `normal.sps` (normal only), `spec.sps` (spec only). Emissive
materials keep their emissive shader. Turn either part off with `--normal-maps off` / `--spec off`.
The read-back checks each shader and that `BumpSampler` / `SpecSampler` hold a texture.

GTA has no PBR: the spec map and falloff are an approximation of roughness/metalness, and one
falloff value covers the whole material. Metal will not look exactly as in Blender's Eevee
preview. BC1 normal maps are lower quality than BC5, which is fine for props seen at play
distance. Not yet spawn-tested in game: say so in the report.

Each PBR material adds up to three 1K textures (~0.7 MB each in BC1) and one draw call: keep it
to a few materials per prop, 1K maps.

## Licence and credit

All ambientCG assets are CC0 1.0 Universal (https://docs.ambientcg.com/license/). No credit is
required; `material.json` and the `apply_pbr.py` output hold a ready credit line if the user
wants one. The PBR materials also keep `ambientcg_id` and `ambientcg_credit` as custom
properties in a `.blend` output.

## API notes

- Endpoint: `https://ambientcg.com/api/v3/assets` (v2 `full_json` is frozen; use v3).
  Parameters: `q`, `type` (`material`, `decal`, `atlas`, `hdri`, `3d-model`, ...), `sort`
  (`popular`, `latest`, `downloads`, `alphabet`, ...), `id`, `limit` (1-500), `offset`,
  `include` (`title,maps,downloads,technique,tags,url,previews,dimensions`).
- Downloads: `include=downloads` lists `{attributes: "1K-JPG", extension: "zip", url, size}`;
  `url` is `https://ambientcg.com/get?file=<ID>_<RES>-<FORMAT>.zip`.
- Zip contents: `<ID>_<RES>-<FORMAT>_<Map>.<ext>` plus `.blend`, `.mtlx`, `.usdc`, `.tres` and a
  preview; `ambientcg.py` extracts only the maps.
- The service is run by one person: search once, cache downloads, do not loop over the API.
