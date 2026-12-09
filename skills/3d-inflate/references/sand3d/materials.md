# Sand3D Materials, Colours and Lights for FiveM

What `s3d.material` and `s3d.light` produce (sand3d 1.7.0) and what survives the trip to FiveM.

## `material(ob, kind, color=None, roughness=None, metallic=None, opacity=None, emission=None, ...)`

Presets (`kind`): `oak walnut pine birch steel brushed_steel chrome aluminium brass copper
painted_metal plastic glossy_plastic rubber glass ceramic fabric velvet leather marble concrete bark
leaf moss grass rock soil sand water snow foam smoke fog light`.

- `color`: sRGB `"#rrggbb"` or `(r, g, b)` in 0..1, or a **colour function** (below).
- `roughness`, `metallic`, `opacity` (1 opaque, 0 invisible), `emission` (light it gives, in its own
  colour). `None` keeps the preset's value.
- Volume options (`absorb`, `ior`, `transmission`, `scatter`, ...) are for Cycles and glTF viewers.
  FiveM ignores them.
- On a group or assembly, the material reaches every part that has none of its own.
- The GLB material name is the preset plus the values set, e.g.
  `glass #ffc46b emission=4 roughness=0.1 transmission=0`. `sand3d_prepare.py` shortens glowing ones
  to `glass_ffc46b`.

### Colour functions

`color` can be a pure function `color(x, y, z[, n[, u]])` evaluated at face centres in program units
(`n` = outward normal, `u` = position along the part). It can return a hex string or an RGB tuple
for one face, or a NumPy `(k, 3)` array for all faces at once. Use it for gradients, noise or
weathering (`s3d.noise`). It must not use random state.

### `export(..., colors=)`

- `colors="material"` (default): plain colours stay on materials.
- `colors="vertex"` (GLB only): base colours go on corners with one white material per look. Glowing
  materials keep their own colour.

`sand3d_prepare.py` reads both: face colour = material base colour × mean corner colour.

## What reaches the game

| Sand3D | After `sand3d_prepare.py` + `sollumz_export_ydr.py` |
|--------|------------------------------------------------------|
| Plain colours, colour functions, vertex colours | One palette texture (swatch per colour, at most `--max-colors`), `default.sps` |
| `emission=` on a material | Separate material, `--emissive auto` puts it on `emissive.sps` |
| `light(...)` in the program | Not read. Use `--light point|spot` on the exporter: it places a real Sollumz light at the glowing faces with their colour |
| `roughness`, `metallic` | Not used by `default.sps`. For real PBR maps use `apply_pbr.py` (`../pbr-ambientcg.md`) |
| `glass`, `opacity < 1`, `transmission` | **Opaque** in game: the exporter writes BC1 without alpha. Give glass a solid tint, or make it glow |
| `water`, `smoke`, `fog` media | Not supported; leave them out of FiveM props |

## Lights

`s3d.light(name, kind="point", lm=None, lux=None, color="#ffffff", angle=None, blend=None,
shadow=True, size=None)` makes a named light placed like any part (it shines along its own -Z).
The GLB stores it as `KHR_lights_punctual`. Use it for renders. In game, use the exporter's `--light`
flags (`../fivem-assets.md`).
