# 11 — Sollumz: emissive (glow) and collision (solid / non-solid)

> Research notes for GTA V / FiveM props built with the **Sollumz** Blender add-on (installed version **2.9.1**,
> `blender_manifest.toml` line 6). Extends [07](07-fivem-redm-pipeline.md) and the headless exporter
> `skills/3d-inflate/scripts/export/sollumz_export_ydr.py`.
>
> **Sources.** Every claim cites a primary source: the installed Sollumz source code, its bundled I/O library
> `szio` 1.4.0 (which ships `Shaders.xml`), the official Sollumz docs (docs.sollumz.org) and the official FiveM docs.
> Anything the sources do not show is marked **UNVERIFIED**. The sources show how Sollumz writes the files. How the
> game behaves in a given situation (for example "is it lit only at night?") usually needs an in-game test, and is
> marked as such.

Path abbreviations used below:

| Abbrev. | Full path |
|---|---|
| `<SZ>` | `C:\Users\pummi\AppData\Roaming\Blender Foundation\Blender\5.3\extensions\user_default\sollumz` |
| `<SZIO>` | `C:\Users\pummi\AppData\Roaming\Blender Foundation\Blender\5.3\extensions\.user\user_default\sollumz\lib\python3.13\site-packages\szio` |

`file:N` means line N of that file.

---

## Part A — Emissive / glow

### A1. Two different "glow" mechanisms

| Mechanism | What it is | Lights up the surroundings? | Where in Sollumz |
|---|---|---|---|
| **Emissive shader** | A material whose surface is drawn self-lit (it ignores scene lighting) | No. It only makes the surface itself look bright. | Material → Sollumz shader such as `emissive.sps` |
| **Sollumz Light** | A real point/spot/capsule light stored inside the `.ydr`/`.yft` | Yes, plus an optional corona sprite and volume | Blender Light object with `sollum_type` = light, parented to the Drawable |

Real lamps usually use both: an emissive bulb or sign material, plus a Sollumz Light (often a spot light) next to it.
The Sollumz docs describe lights as "embedded into .ydr or .yft objects"
([Lighting (.ydr), docs 2.5](https://docs.sollumz.org/2.5/documentation/lighting-.ydr)).

### A2. How Sollumz builds an emissive material (what drives the glow)

- Shader definitions come from `<SZIO>\gta5\Shaders.xml`, which `ShaderManager.load_shaders()` parses
  (`<SZIO>\gta5\shader.py:63,143-178`). Each `<FileName>` entry becomes one selectable shader (`.sps`) with its own
  render bucket.
- `ShaderManager.em_shaders` lists the shaders that get an emissive preview node graph (`<SZIO>\gta5\shader.py:81-109`).
  For those shaders, `create_emissive_nodes()` adds a Blender **Emission** node, wires the **`DiffuseSampler`
  texture into the Emission colour**, and mixes it with the BSDF (`<SZ>\ydr\shader_materials.py:908-920, 1101, 1128-1129`).
- The `emissiveMultiplier` parameter node drives the Emission **Strength** (`<SZ>\ydr\shader_materials.py:942-943, 988-991`).
- **So the glow colour and pattern come from the diffuse texture (`DiffuseSampler`) and the brightness comes from
  `emissiveMultiplier`.** None of the emissive shaders has a separate "emissive map" or "emissive colour"
  parameter (see the parameter lists in A3). To make something glow red, paint the diffuse texture red.
- Shader parameters are custom nodes of type `SOLLUMZ_NT_SHADER_Parameter`, **named after the parameter**
  (`<SZ>\ydr\shader_materials.py:526-548`). A float parameter has one output socket `"X"`. Read and write it with
  `node.get("X")` / `node.set("X", v)`, or `node.set_float(v)`, which clamps to min/max
  (`<SZ>\shared\shader_nodes.py:14-63`).
- Texture parameters are Image Texture nodes named after the sampler (e.g. `"DiffuseSampler"`)
  (`<SZ>\ydr\shader_materials.py:511-516`).
- Creating a shader sets `mat.sollum_type = MaterialType.SHADER`, `mat.shader_properties.filename` and
  `mat.shader_properties.renderbucket` from the shader definition (`<SZ>\ydr\shader_materials.py:1318-1324`).
  Render buckets: 0 Opaque, 1 Alpha, 2 Decal, 3 Cutout (`<SZIO>\gta5\drawables.py:62-70`;
  UI descriptions in `<SZ>\ydr\render_bucket.py`).

**Caveat on the preview.** Some emissive shaders that exist in `Shaders.xml` are not in `em_shaders`:
`emissive_alpha.sps`, `emissivenight_alpha.sps`, `emissive_clip.sps`, `emissive_additive_alpha.sps`,
`emissive_additive_uv_alpha.sps`, `ped_emissive.sps`, `weapon_emissivestrong_alpha.sps`, `weapon_emissive_tnt.sps`,
`emissive_alpha_tnt.sps` and `normal_spec_reflect_emissivenight_alpha.sps`. They still export with their
`emissiveMultiplier`, but **Blender shows them without glow** (`<SZIO>\gta5\shader.py:81-109` compared with `Shaders.xml`).

### A3. Every emissive shader in Sollumz 2.9.1

Source: `<SZIO>\gta5\Shaders.xml`. "Line" is the `<Name>` line of the shader block. Buckets: 0 = opaque, 1 = alpha,
2 = decal. Only parameters not marked `hidden` are listed. `emissiveMultiplier` range is **0–16** in every shader.
"Purpose" is inferred from the name, except where a source is cited.

#### Props / map (general use)

| Shader base (line) | `.sps` files (bucket) | Default `emissiveMultiplier` | Other parameters | Purpose |
|---|---|---|---|---|
| `emissive` (493) | `emissive.sps` (0), `emissive_alpha.sps` (1) | 1 | `DiffuseSampler`, `matMaterialColorScale`, `HardAlphaBlend`, `useTessellation` | Basic self-lit surface. Use the `_alpha` variant for transparency. |
| `emissivestrong` (2132) | `emissivestrong.sps` (0), `emissivestrong_alpha.sps` (1) | **16** | same as `emissive` | Same, with a much higher default brightness (neon, signs) |
| `emissivenight` (1207) | `emissivenight.sps` (0), `emissivenight_alpha.sps` (1) | 1 | same as `emissive` | Night glow, by name (see A5) |
| `emissivenight_geomnightonly` (3600) | `emissivenight_geomnightonly.sps` (0) | 16 | same as `emissive` | By name, geometry drawn only at night (UNVERIFIED) |
| `emissive_clip` (2575) | `emissive_clip.sps` (0) | 1 | same as `emissive` | Alpha-clipped (cut-out) emissive, by name |
| `emissive_speclum` (1457) | `emissive_speclum.sps` (0) | 1 | + `specularIntensityMult`, `specularFalloffMult`, `specularFresnel` | Emissive with specular |
| `emissive_tnt` (2380) | `emissive_tnt.sps` (0), `emissive_alpha_tnt.sps` (1) | 4 | + `TintPaletteSampler` | Emissive with a tint palette |
| `emissive_additive_alpha` (2897) | `emissive_additive_alpha.sps` (1) | 16 | `DiffuseSampler`, `matMaterialColorScale`, `useTessellation` | Additive glow (light beams, halos), by name |
| `emissive_additive_uv_alpha` (1275) | `emissive_additive_uv_alpha.sps` (1) | 3 | same | Additive glow with UV animation, by name |
| `normal_spec_emissive` (4123) | `normal_spec_emissive.sps` (0) | 1.1 | + `BumpSampler`, `SpecSampler`, `bumpiness`, spec params | Emissive with normal and spec maps |
| `normal_spec_reflect_emissivenight` (5290) | `normal_spec_reflect_emissivenight.sps` (0), `…_alpha.sps` (1) | 2 | + bump, spec, reflect params | Detailed night emissive (windows, by name) |
| `glass_emissive` (3374) | `glass_emissive.sps` (0), `glass_emissive_alpha.sps` (1) | 2 | + `BumpSampler`, `EnvironmentSampler`, `reflectivePower`, spec params | Glowing glass (lamp covers, screens) |
| `glass_emissivenight` (5642) | `glass_emissivenight.sps` (1), `glass_emissivenight_alpha.sps` (1) | 6 | same as `glass_emissive` | Night-glowing glass (lit windows, by name) |
| `decal_emissive_only` (2028) | `decal_emissive_only.sps` (**2**, decal) | 5 | `DiffuseSampler`, `matMaterialColorScale`, `useTessellation` | Emissive decal laid over another surface |
| `decal_emissivenight_only` (4191) | `decal_emissivenight_only.sps` (2) | 2.5 | same | Night emissive decal |

#### Peds / weapons

| Shader (line) | `.sps` (bucket) | Default `emissiveMultiplier` | Notes |
|---|---|---|---|
| `ped_emissive` (2721) | `ped_emissive.sps` (0) | 1 | Ped layout with skinning, two colour sets and a `TextureSamplerDiffPal` palette |
| `weapon_emissivestrong_alpha` (3751) | `weapon_emissivestrong_alpha.sps` (1) | 8 | Skinned layout |
| `weapon_emissive_tnt` (5714) | `weapon_emissive_tnt.sps` (0) | 12 | + `TintPaletteSampler` |

#### Vehicles

| Shader (line) | `.sps` (bucket) | Default `emissiveMultiplier` | Notes |
|---|---|---|---|
| `vehicle_lightsemissive` (744) | `vehicle_lightsemissive.sps` (1) | 3.5 | Head, tail, brake and indicator lights. Light ID comes from vertex colour alpha (A6). |
| `vehicle_lightsemissive_siren` (6419) | `vehicle_lightsemissive_siren.sps` (1) | 3.5 | Siren lights |
| `vehicle_emissive_opaque` (1158) | `vehicle_emissive_opaque.sps` (0) | 16 | |
| `vehicle_emissive_alpha` (4344) | `vehicle_emissive_alpha.sps` (1) | 16 | |
| `vehicle_dash_emissive` (1132) | `vehicle_dash_emissive.sps` (1) | none | **No `emissiveMultiplier` parameter.** Uses `matDiffuseColor` (default 2,5,5). |
| `vehicle_dash_emissive_opaque` (1225) | `vehicle_dash_emissive_opaque.sps` (0) | none | Same as above |
| `vehicle_paint4_emissive` (5384) | `vehicle_paint4_emissive.sps` (0) | **0** | Paint shader. Glow is off by default. |
| `vehicle_tire_emissive` (246) | `vehicle_tire_emissive.sps` (0) | 16 | |
| `vehicle_track_emissive` (3164), `vehicle_track2_emissive` (4393) | (0) | 16 | Tank tracks |
| `vehicle_blurredrotor_emissive` (4980) | (1) | 16 | Helicopter rotor blur |

`vehicle_track_siren.sps` appears in `em_shaders` (`<SZIO>\gta5\shader.py:106`) but has no matching `<Name>` in
`Shaders.xml`.

### A4. Whole model vs. only some parts

How the exporter splits a mesh: **each material on a mesh becomes its own geometry**, and the geometry keeps the
material's shader index (`<SZ>\ydr\ydrexport.py:401-445`, `get_loop_inds_by_material` at 448+). This allows the
following approaches:

1. **Whole model glows.** Give every material an emissive shader (e.g. `emissive.sps`).
2. **One part glows (recommended).** Use multiple material slots on one mesh. Assign the sign or bulb faces to a
   second material and convert only that material to `emissive.sps` / `emissivestrong.sps`. The rest stays on
   `default.sps`. Each slot exports as its own geometry, so no extra object is needed.
3. **Separate objects.** Keep the glowing part as its own mesh. Both meshes are joined into one Drawable
   (`sollumz.converttodrawable` with several meshes selected → `convert_to_single_drawable`,
   `<SZ>\ydr\operators\drawables.py:57-119`), or the part is parented as an extra Drawable Model. This also fits the
   repo's "separate named parts" rule.
4. **Masking inside one material.** The glow pattern is the `DiffuseSampler` texture itself (A2). A black area of the
   texture emits nothing, so a single emissive material with a mostly dark texture glows only where it is bright.
   *That black = no glow in-game is UNVERIFIED.* Sollumz itself only previews `Emission colour = DiffuseSampler`.
5. **Vertex colours as a mask.** Sollumz only uses vertex colour alpha as a mask for **vehicle light IDs** (A6). For
   prop emissive shaders, the sources show no vertex-colour masking. **UNVERIFIED.**

UI path for (2): select the object, pick a material slot → **Sollumz Tools (N-panel) → Drawables → Shader Tools**.
Pick a shader in the list, then use **Convert Active Material**. Use **Create Shader Material** to add a new one
(`<SZ>\ydr\ui.py:464-502`). Use **Material Properties → Sollumz → Change Shader** to switch an existing Sollumz
material (`<SZ>\ydr\ui.py:680-692`, operator `sollumz.change_shader`, `<SZ>\ydr\operators\materials.py:384-418`).
Operators: `sollumz.createshadermaterial(shader_index=…)` (`materials.py:348-381`),
`sollumz.convertmaterialtoselected` (`materials.py:244-246`). The list index comes from `shadermats`, built from
`ShaderManager.shaders()` with names like `"EMISSIVE"` (`<SZ>\ydr\shader_materials.py:34-41`).

### A5. Night-only glow / time of day

- Shaders with **`night` in the name**: `emissivenight`, `emissivenight_alpha`, `emissivenight_geomnightonly`,
  `glass_emissivenight(_alpha)`, `decal_emissivenight_only`, `normal_spec_reflect_emissivenight(_alpha)` (A3).
  The Sollumz source treats them exactly like the day emissives: same Emission node, no time logic
  (`shader_materials.py:908-920`). **That they are dark by day and lit at night is the game's behaviour, which these
  sources do not show. UNVERIFIED, test in-game** (e.g. by changing the clock with the FiveM natives `NetworkOverrideClockTime` /
  `SetClockTime`, which were not checked here).
- **Time-dependent visibility for the whole model** is the ytyp **Time archetype**. Set `archetype.type =
  ArchetypeType.TIME` (`<SZ>\sollumz_properties.py:167-170`) and fill `archetype.time_flags`, 24 hour bits
  `hour1..hour24` plus `swap_while_visible` (`<SZ>\ytyp\properties\ytyp.py:115-126, 450, 468`;
  `<SZ>\sollumz_properties.py:449-478`). Use it to swap a day model and a night model (lit windows). This applies
  to placed map entities. Whether it affects `CreateObject` spawns is **UNVERIFIED**.
- **Lights** have their own 24-bit `time_flags` (A7). The bundled presets show how night hours look: "Spot:
  Streetlight 1" uses `time_flags = 15728703` = `0xF0003F` = 00:00–06:00 plus 20:00–24:00
  (`<SZ>\ydr\gta5\presets\light_presets.json:58,74`). "Point/Spot: Wall Light" presets use `15728767` = `0xF0007F`,
  which runs to 07:00 (`light_presets.json:110,126`). The "Default" preset uses `0` (`light_presets.json:22`).
  What 0 means in-game (always on, or never) is **UNVERIFIED**.

### A6. Vehicle light emissives (light IDs)

- `vehicle_lightsemissive` faces are **always lit unless a light ID is assigned**. The ID makes faces glow only for a
  given action, such as headlights on ([Sollumz docs: Light IDs](https://docs.sollumz.org/documentation/fragments.yft/vehicle-setup/light-ids)).
- The ID is stored in the **alpha of the first vertex colour layer** as `alpha = id / 255`.
  Operator `sollumz.setlightid` works in Edit Mode with face select and writes `bm.loops.layers.color[0]`
  (`<SZ>\yft\operators.py:165-206`). The Blender preview reads `Colour0.alpha` (`<SZ>\ydr\shader_materials.py:1427-1448`).
  A source comment confirms the alpha holds the light ID and must not be used as texture alpha
  (`shader_materials.py:1095-1099`).
- IDs (`VehicleLightID`, `<SZ>\sollumz_properties.py:181-205`): 0 always on, 1 left headlight, 2 right headlight,
  3/4 left/right tail light, 5/6 front left/right indicator, 7/8 rear left/right indicator, 9/10/11 left/right/centre
  brake light, 12/13 left/right reverse light, 14–17 extras (front L/R, rear L/R). Custom IDs are also allowed.
  The range in code is 0–17.
- UI: **Sollumz Tools → Fragment → Vehicle Light IDs** (docs above; `<SZ>\yft\ui.py:132-135`).
  These apply to `.yft` vehicles, not to `.ydr` props.

### A7. Real lights inside the drawable (Sollumz Lights)

- **Create:** **Sollumz Tools → Drawables → Light Tools → Create Light** with type Point / Spot / Capsule
  (`<SZ>\ydr\ui.py:548-566`; operator `sollumz.create_light`, `<SZ>\ydr\operators\lights.py:10-39`). If the active
  object is a Drawable, the light is parented to it. If the active object is a Drawable Model, the light is parented
  to that model's parent. The light is placed at the 3D cursor and gets the "Default" preset (lines 29-38).
  Scene enum: `scene.create_light_type` (`<SZ>\ydr\properties.py:728-740`).
- **Export:** every Blender Light under the Drawable (searched recursively) whose `light.sollum_type` is not NONE is
  written into the drawable (`<SZ>\ydr\lights.py:143-151`; called from `ydrexport.py:151`). Position and direction
  are taken relative to the drawable. A light can follow a bone through a *Child Of* bone constraint (`lights.py:154-166`).
- **Properties** (`light.light_properties`, `<SZ>\ydr\properties.py:316-437`):
  - `intensity` maps to Blender `energy / 500` (`LIGHT_INTENSITY_SCALE_FACTOR = 500`, lines 313, 353-362).
  - `falloff` maps to `cutoff_distance`, and `falloff_exponent` maps to `shadow_soft_size * 5`.
  - Also: `cone_inner_angle` / `cone_outer_angle` (spot, 0–90°), `flashiness`, `group_id`,
    `light_hash` (0–255, links the light to a ytyp Light Effect extension, lines 332-339),
    `corona_size`, `corona_intensity` (default 1), `corona_z_bias` (default 0.1),
    `volume_intensity` / `volume_size_scale` / `volume_outer_*`,
    `light_fade_distance` / `shadow_fade_distance` / `specular_fade_distance` / `volumetric_fade_distance`,
    `culling_plane_*`, `shadow_blur`, `shadow_near_clip`, `extent` (capsule), `projected_texture_hash`.
  - Colour is Blender `light.color`, exported as 0–255 (`lights.py:183`).
- **Light flags** (`light.light_flags`, `properties.py:444-600+`): interior_only, exterior_only,
  dont_use_in_cutscene, vehicle, ignore_light_state ("Ignore Artificial Lights State": keeps the light on despite
  `SET_ARTIFICIAL_LIGHTS_STATE(FALSE)`), texture_projection, cast_shadows, static_shadows, dynamic_shadows,
  calc_from_sun, enable_buzzing, force_buzzing, draw_volume, no_specular, both_int_and_ext,
  **corona_only** ("Light will only render the corona"), not_in_reflection, only_in_reflection,
  enable_culling_plane, enable_vol_outer_color, higher_res_shadows, only_low_res_shadows, far_lod_light,
  dont_light_alpha, cast_shadows_if_possible, cutscene, moving_light_source, use_vehicle_twin,
  force_medium_lod_light, corona_only_lod_light, delayed_render, and more. The exporter writes the packed integer
  `light_flags.total` (`lights.py:186`).
- **Flashiness** (`<SZ>\ydr\light_flashiness.py:4-24`): CONSTANT, RANDOM, RANDOM_OVERRIDE_IF_WET, ONCE/TWICE/FIVE_PER_SECOND,
  RANDOM_FLASHINESS, OFF, ALARM, ON_WHEN_RAINING, CYCLE_1-3, DISCO, CANDLE, PLANE, FIRE, THRESHOLD, ELECTRIC, STROBE.
- **Presets** (`<SZ>\ydr\gta5\presets\light_presets.json`): Default, Spot: Streetlight 1 (energy 16000, i.e.
  intensity 32, corona_size 3), Point: Wall Light 1, Spot: Wall Light 1, Point: Wall Light 2, Spot: Wall Light 2.
- **Time flags** for lights: `light.time_flags` with `hour1..hour24` (`properties.py:440-441, 741`). Helper
  operators: `sollumz.light_time_flags_select_range` and `sollumz.light_time_flags_clear` (`operators\lights.py:42-63`).
- **ytyp side:** the archetype `special_attribute` can be `IS_STREET_LIGHT` (32), `IS_TRAFFIC_LIGHT` or
  `IS_RAIL_CROSSING_LIGHT` (`<SZ>\ytyp\properties\ytyp.py:53-111`). Their in-game effect on props is not described
  in the source.
- **Corona / bloom:** the corona is a light feature (`corona_size`, `corona_intensity`, `corona_only` flag). The
  emissive shaders have no bloom parameter. Whether high `emissiveMultiplier` values cause bloom in-game is
  **UNVERIFIED**.
- **Lights in a skinned drawable:** a light's position is stored in the space of its bone (`BoneId`, 0 = root bone).
  The importer rebuilds it that way: a `COPY_TRANSFORMS` constraint to the bone with the tag `BoneId`, and the
  position as the local offset (`<SZ>\ydr\lights.py:34-55, 81-88`). The exporter only uses bone space when the
  light has such a constraint (`get_child_of_bone`, `<SZ>\tools\blenderhelper.py:340-371`). Without one it writes
  drawable space, which is wrong when the root bone is rotated (a rig whose root bone points up comes back with
  Y and Z swapped). So bind every light in a skinned drawable to a bone with `add_child_of_bone_constraint`.
- **Automated:** `--light point|spot` on both exporters (`skills/3d-inflate/scripts/export/sollumz_lights.py`) does
  this: auto position and colour from the glowing faces, corona, flicker, hours, shadows, volume, bone binding, and
  a read-back check. In-game brightness of the defaults (intensity 2, range 6 m, falloff exponent 32) is
  **UNVERIFIED**; tune it in game.

### A8. Textures (ytd / embedded)

- Embedded textures (inside the ydr) and ytd textures **must be DDS**. A non-DDS embedded image fails with
  "is not in DDS format. Please, convert it to a DDS file." (`<SZ>\ytd\ytdexport.py:115-136`).
  The ytd tool can only add `*.dds` files (`<SZ>\ytd\operators\txd.py:78-104`).
- The repo exporter writes **BC1** (no alpha) DDS for `DiffuseSampler` and sets
  `node.texture_properties.embedded = True` (`sollumz_export_ydr.py:233-289`). That is fine for opaque emissive
  shaders. **`_alpha` / `_clip` / additive variants need an alpha-capable format** (e.g. BC3/DXT5), which the
  current script cannot write.
- The exporter's `--emissive none|all|auto|<names>` option applies recipes C1/C2 headlessly with the opaque
  shaders `emissive`, `emissivestrong` and `emissivenight` (`--emissive-shader`, `--emissive-strength`). An
  untextured emissive material gets a 4x4 BC1 texture in its emission colour. Tested on 2026-12-07: the chosen
  shader and `emissiveMultiplier` survive a Sollumz read-back of the `.ydr`. Not yet tested in game.

### A9. Pitfalls (emissive)

- Glow colour comes **only** from the diffuse texture (A2). A white texture with a high multiplier blows out to pure
  white. Tune `emissiveMultiplier` (0–16) before repainting the texture.
- `vehicle_paint4_emissive` defaults to multiplier 0 (no glow). `vehicle_dash_emissive*` have no multiplier at all (A3).
- For several alpha emissive shaders the Blender viewport does not show glow, even though they export correctly (A2 caveat).
- The `vehicle_*` alpha shaders are deliberately not treated as decals. Vertex colour alpha is the light ID, not
  opacity (`shader_materials.py:1095-1099`).
- An emissive surface does not light anything else. Add a Sollumz Light if the area should be lit (A1, A7).

---

## Part B — Collision (solid / non-solid)

### B1. Bound object types and hierarchy

- Sollumz types (`<SZ>\sollumz_properties.py:26-40`): `BOUND_BOX`, `BOUND_SPHERE`, `BOUND_CAPSULE`,
  `BOUND_CYLINDER`, `BOUND_DISC`, `BOUND_PLANE` (cloth only), `BOUND_GEOMETRY`, `BOUND_GEOMETRYBVH`,
  `BOUND_COMPOSITE`, and poly children `BOUND_POLY_BOX`, `BOUND_POLY_SPHERE`, `BOUND_POLY_CAPSULE`,
  `BOUND_POLY_CYLINDER`, `BOUND_POLY_TRIANGLE` (UI name "Bound Poly Mesh", line 273).
- Hierarchy ([Sollumz docs: Collisions](https://docs.sollumz.org/documentation/collisions.ybn)):

  ```
  Bound Composite              (Empty, root)
    Bound GeometryBVH          (Empty; carries the composite type/include flags)
      Bound Poly Mesh          (mesh = the actual collision surface, collision material)
      Bound Poly Box ...
    Bound Box / Sphere / ...   (primitive child; carries its own flags)
  ```

  The docs say the Composite "doesnt control much on its own". The GeometryBVH "controls things like which things
  collide". Poly Mesh / Box children hold the collision materials. "A very common mistake users make is not applying a
  Flag Preset to the Bound GeometryBVH" (same page).
- Composite and GeometryBVH are Empties. The other bound types are meshes (`<SZ>\ybn\operators.py:157-160`).
- **Primitive vs. poly mesh BVH:** primitives (box, sphere, capsule, cylinder) are cheap. Their margin and volume
  are computed from the shape (`<SZ>\ybn\ybnexport.py:208-257`). A BVH child holds arbitrary triangles and poly
  shapes with a fixed 0.04 margin and no volume or inertia (`ybnexport.py:300-332`).
- Each bound mesh **must have collision material(s)** (`MaterialType.COLLISION`). A bound with no collision
  material, or with any non-collision material, **is skipped on export** with a warning (`ybnexport.py:189-190, 398-432`).
  Only `BOUND_GEOMETRY` and `BOUND_POLY_TRIANGLE` may use several collision materials (per face). Other bound
  types allow exactly one (`ybnexport.py:418-430`).
- Empty BVH geometry: "Empty collision geometry can crash the game" (`ybnexport.py:466-470`).

### B2. Creating bounds (UI and operators)

| Goal | UI (Sollumz Tools N-panel → **Collisions → Create Bounds**, `<SZ>\ybn\ui.py:245-305`) | Operator |
|---|---|---|
| Turn selected mesh(es) into Composite → BVH → Poly Mesh | **Convert to Composite**. Child type from `scene.bound_child_type` (default GeometryBVH). Applies the default flag preset. | `sollumz.converttocomposite` (`ybn/operators.py:109-138`) |
| New empty Composite / BVH or a primitive | **Create Bound**, type `scene.create_bound_type` | `sollumz.createbound` (`ybn/operators.py:141-166`) |
| New poly child (box, sphere, capsule, cylinder) | **Create BVH Child**, type `scene.create_poly_bound_type` | `sollumz.createpolygonbound` (`ybn/operators.py:14-32`) |
| Box fitted to selected vertices | **Create Box from Selection** (Edit Mode) | `sollumz.createpolyboxfromverts` (`ybn/operators.py:35-106`) |
| Add a collision material | **Create Collision Material** panel → pick from list → Create / Clear and Create / Convert | `sollumz.createcollisionmaterial`, `sollumz.clearandcreatecollisionmaterial`, `sollumz.converttocollisionmaterial`, `sollumz.convertnoncollisionmaterialstoselected` (`ybn/operators.py:169-243`) |
| Clear all flags on a bound | Bound Properties → Composite Flags → **Clear Collision Flags** | `sollumz.clear_col_flags` (`ybn/operators.py:246-262`) |
| Auto-embed static collision when making a Drawable | Drawables → Create Drawable Objects → **Auto-Embed Collision** (`scene.auto_create_embedded_col`, default **False**) | in `sollumz.converttodrawable` it duplicates the mesh → Composite (BVH) named `<drawable>.col` (`<SZ>\ydr\operators\drawables.py:70-103`; property `ydr/properties.py:711-712`) |

The FiveM docs give the same embedded workflow: Create Bound → change it to Bound GeometryBVH → select the BVH →
**V → Apply Flag Preset** → parent the collision meshes to the BVH, set them to Bound Poly Mesh / Poly Box, and give
each a collision material ([FiveM Assets Manual Part 5](https://docs.fivem.net/docs/assets-manual/beginner-series/part-5/)).

Helper functions (Python): `tools.boundhelper.convert_obj_to_composite(obj, bound_child_type, flag_preset_name)`,
`convert_obj_to_bvh`, `create_bound_shape(SollumType.BOUND_BOX)` and `apply_flag_preset(obj, name)`
(`<SZ>\tools\boundhelper.py:19-41, 145-197`).

### B3. Embedded bounds in the `.ydr` vs. a separate `.ybn`

- **Embedded:** a Bound Composite (or a single bound) parented under the Drawable is written into the ydr
  (`<SZ>\ydr\ydrexport.py:152, 942-973`). Only **one root bound per drawable** is allowed. Extra roots are ignored
  with a warning telling you to "Use a Bound Composite if you need multiple bounds" (lines 950-958).
  A root that is not a composite must have no rotation or scale (lines 964-971).
- **Separate `.ybn`:** a top-level Bound Composite exports on its own as a ybn (`<SZ>\sollumz_operators.py:515-531`
  → `ybnexport.export_ybn`, `ybnexport.py:41-42`). In an archetype whose asset is a Bound Composite, the asset type
  is ASSETLESS (`<SZ>\ytyp\properties\ytyp.py:275-279`).
- Sollumz docs: there are normal ybns, `hi@` ybns ("for weapon bullets") and `ma@` ybns (procedural grass/trash)
  ([Collisions](https://docs.sollumz.org/documentation/collisions.ybn)). Map collision usually lives in separate
  ybns placed in the world. A spawnable prop usually carries embedded collision. The repo exporter already does
  this with `--collision mesh` (`sollumz_export_ydr.py:17, 316-330`).
- **ytyp link:** "Auto-Create From Selected" sets `physics_dictionary = obj.name` when the object has collision,
  except for fragments (`<SZ>\ytyp\operators\ytyp.py:260-298`). The same happens when assigning the asset
  (`ytyp/properties/ytyp.py:289-293`).

### B4. Composite flags: type flags vs. include flags

- Each bound (BVH Empty or primitive child) has two flag sets: `obj.composite_flags1` = **Type Flags** ("what I am")
  and `obj.composite_flags2` = **Include Flags** ("what I collide with"). UI labels: `<SZ>\ybn\ui.py:148-152`.
  Properties: `ybn/properties.py:253-285, 504-505`. They export as `composite_collision_type_flags` /
  `composite_collision_include_flags` (`ybnexport.py:141-142`).
- Sollumz property name → game flag (`<SZIO>\gta5\cwxml\adapters\bound.py:17-51`; bit values `<SZIO>\gta5\bounds.py:23-55`):

| Property | Game flag | Bit | Meaning |
|---|---|---|---|
| `unknown` | DEFAULT_TYPE | 0 | |
| `map_weapon` | MAP_TYPE_WEAPON | 1 | Map collision used for weapons / bullets |
| `map_dynamic` | MAP_TYPE_MOVER | 2 | Map collision for movers (peds, objects walking or standing on it) |
| `map_animal` | MAP_TYPE_HORSE | 3 | Map collision for animals |
| `map_cover` | MAP_TYPE_COVER | 4 | Cover |
| `map_vehicle` | MAP_TYPE_VEHICLE | 5 | Map collision for vehicles |
| `vehicle_not_bvh` / `vehicle_bvh` / `vehicle_box` | VEHICLE_NON_BVH / VEHICLE_BVH / BOX_VEHICLE | 6/7/8 | Vehicle body types |
| `ped` / `ragdoll` | PED_TYPE / RAGDOLL_TYPE | 9/10 | Peds (capsule) and ragdolls |
| `animal` / `animal_ragdoll` | HORSE / HORSE_RAGDOLL | 11/12 | |
| `object` | OBJECT_TYPE | 13 | Dynamic objects |
| `object_env_cloth` | ENVCLOTH_OBJECT | 14 | |
| `plant` | PLANT_TYPE | 15 | |
| `projectile` / `explosion` / `pickup` | | 16/17/18 | |
| `foliage` | FOLIAGE_TYPE | 19 | Bushes (see "Leaves - Bush" preset) |
| `forklift_forks` | | 20 | |
| `test_weapon` / `test_camera` / `test_ai` / `test_script` / `test_vehicle_wheel` | WEAPON/CAMERA/AI/SCRIPT/WHEEL_TEST | 21–25 | Probe and raycast tests (bullets, camera, AI line of sight, script raycasts, wheels) |
| `glass` | GLASS_TYPE | 26 | |
| `map_river` | RIVER_TYPE | 27 | Water surface |
| `smoke` / `unsmashed` | | 28/29 | |
| `map_stairs` | STAIR_SLOPE_TYPE | 30 | |
| `map_deep_surface` | DEEP_SURFACE_TYPE | 31 | |

The "Meaning" column is interpreted from the flag names, apart from the cited docs. The exact collision-pair rules
(which type matches which include) are engine behaviour that the source does not show. **UNVERIFIED in detail.**

- **Bundled flag presets** (`<SZ>\ybn\gta5\presets\flag_presets.json`). The default name is "General (Default)"
  (`ybn/gta5/presets/flag.py:28`; scene setting `scene.sz_default_flag_preset_name`, `ybn/properties.py:511-516`):

| Preset (json line) | Type flags | Include flags |
|---|---|---|
| General (Default) (6) | map_weapon, map_dynamic, map_animal, map_cover, map_vehicle | vehicle_not_bvh, vehicle_bvh, ped, ragdoll, animal, animal_ragdoll, object, plant, projectile, explosion, forklift_forks, test_weapon, test_camera, test_ai, test_script, test_vehicle_wheel, glass |
| General 2 (37) | same **without map_weapon** | same as default |
| Water surface (67) | map_river | test_weapon, test_camera, test_ai, test_script, test_vehicle_wheel |
| Leaves - Bush (82) | foliage | map_dynamic, vehicle_not_bvh, vehicle_bvh, ped, ragdoll, animal, animal_ragdoll, object, projectile, explosion, forklift_forks, test_* (except wheel), glass |
| Stair plane (108) | map_stairs | ped, test_weapon, test_camera, test_ai, test_script, test_vehicle_wheel |
| Stair mesh (124) | default + map_stairs | same as default |
| Deep surface (156) | map_weapon, map_deep_surface | projectile, test_weapon, test_camera |

The "Water surface" and "Deep surface" presets are the bundled examples of bounds that **only answer probes and
projectiles, not peds or vehicles**.

### B5. Collision materials

- 185 materials, index = list position (`<SZ>\ybn\collision_materials.py:25-213`). The file line is index + 27,
  e.g. `DEFAULT` = 0 (line 27). Each entry has a name, UI name, preview colour and **density**. The density is used
  only by the fragment "Calculate Mass" tool: `mass = bbox volume × density` (`<SZ>\yft\operators.py:425-431`).
- Useful prop materials (index): 0 DEFAULT, 1 CONCRETE, 13 BRICK, 55-57 METAL_SOLID_SMALL/MEDIUM/LARGE,
  58-60 METAL_HOLLOW_*, 64 METAL_GRILLE, 65 METAL_RAILING, 69-71 WOOD_SOLID_*, 74-76 WOOD_HOLLOW_*,
  86 PLASTIC, 87 PLASTIC_HOLLOW, 89 PLASTIC_CLEAR, 93 RUBBER, 100 CLOTH, 104 CARDBOARD_BOX, 106 FOAM,
  110 TVSCREEN, 112 GLASS_SHOOT_THROUGH, 113 GLASS_BULLETPROOF, 114 GLASS_OPAQUE, 115 PERSPEX,
  **131 EMISSIVE_GLASS, 132 EMISSIVE_PLASTIC** (collision materials for lamp covers and signs), 137 PHYS_NO_FRICTION,
  144 PHYS_ELECTRIC_FENCE, 146 PHYS_BARBED_WIRE, 176 PHYS_DYNAMIC_COVER_BOUND, 182 STUNT_RAMP_SURFACE.
- **No collision material means "no collision".** Every material describes a surface (sound, particle effects,
  friction, bullet behaviour). Removing collision is done by not having a bound, or through flags (B6).
- **Per-material flags** (`mat.collision_flags`, `<SZ>\ybn\properties.py:19-39`; bits `<SZIO>\gta5\bounds.py:58-74`):
  STAIRS, NOT_CLIMBABLE, SEE_THROUGH, SHOOT_THROUGH, NOT_COVER, WALKABLE_PATH, NO_CAM_COLLISION, SHOOT_THROUGH_FX,
  NO_DECAL, NO_NAVMESH, NO_RAGDOLL, VEHICLE_WHEEL (runtime-only, cleared on export, `ybnexport.py:828-833`),
  NO_PTFX, TOO_STEEP_FOR_PLAYER, NO_NETWORK_SPAWN, NO_CAM_COLLISION_ALLOW_CLIPPING.
  They adjust behaviour (bullets pass, camera passes, not climbable, no cover). **None of them is named
  "no ped collision".**
- Other material properties (`mat.collision_properties`, `ybn/properties.py:183-188`): `collision_index`,
  `procedural_id` (ma@ procedural spawning), `room_id` (MLO rooms, 0–31), `ped_density` (0–7), `material_color_index`.
  Export packing: `ybnexport.py:820-841`, `<SZIO>\gta5\bounds.py:77-105`.
- Python: `create_collision_material_from_index(i)` returns a material with `sollum_type = COLLISION` and
  `collision_properties.collision_index = i` (`collision_materials.py:222-239`).

### B6. Making something non-solid (walk-through)

From strongest (nothing collides) to most selective:

1. **No bounds at all.** Don't enable Auto-Embed Collision, don't parent any Bound Composite to the Drawable,
   and export no ybn. The archetype then gets `physics_dictionary = ""` (`ytyp/operators/ytyp.py:289`). The repo
   exporter does exactly this with `--collision none` (`sollumz_export_ydr.py:17, 66, 318`). Side effect: bullets,
   camera and raycasts also pass through. Whether a spawned object without bounds can still use physics (fall,
   `PlaceObjectOnGroundProperly`) is **UNVERIFIED**.
2. **Keep a bound, restrict its flags.** Use the "Water surface" / "Deep surface" style (B4): type
   `map_weapon` and include only `projectile, test_weapon, test_camera` (optionally `test_ai, test_script`). This
   should let peds and vehicles pass while bullets and the camera still hit, but the in-game result for a
   **spawned prop** (not map collision) is **UNVERIFIED**. Clear the flags first with `sollumz.clear_col_flags`.
3. **Material flags** (`SHOOT_THROUGH`, `SEE_THROUGH`, `NO_CAM_COLLISION`) make a solid bound bullet- or
   camera-transparent. They do not make it walk-through (B5).
4. **Runtime (FiveM script):** natives such as `SetEntityCollision(entity, false, false)` can switch collision off
   per entity. These were **not checked against the FiveM native reference in this research (UNVERIFIED)**.

### B7. ytyp archetype flags related to collision and physics

`archetype.flags` holds `flag1..flag32`, where bit = N-1 (`<SZ>\ytyp\properties\flags.py:136-200`). Relevant ones:

| Prop | Name |
|---|---|
| `flag4` | Climbable By AI |
| `flag6` | Static |
| `flag8` | Tough For Bullets |
| `flag16` | Dont Collide With Flyer |
| `flag18` | Dynamic |
| `flag19` | Override Physics Bounds |
| `flag23` / `flag24` | Does Not Provide AI / Player Cover |
| `flag27` | Enable Door Physics |
| `flag28` | Is Fixed For Navigation |
| `flag29` | Dont Avoid By Peds |

Also `special_attribute` (doors, `HAS_DYNAMIC_COVER_BOUND` 15, `RUMBLE_ON_LIGHT_COLLISION_WITH_VEHICLE` 16, bush
types, `IS_STREET_LIGHT`) (`ytyp/properties/ytyp.py:53-111, 453-454`), `physics_dictionary` (line 463),
`bb_min/bb_max/bs_*` (446-449). The in-game effect of each flag on a spawned prop is not described in the source.
**UNVERIFIED** beyond the names.

### B8. Dynamic props and mass (ydr vs. yft)

- **Fragments (`.yft`)** have explicit physics: per-child `mass` (`<SZ>\yft\properties.py:116-117`), fragment
  archetype `gravity_factor`, `buoyancy_factor`, `max_speed`, `max_ang_speed` (lines 41-45), a "Set Mass" tool and a
  "Calculate Mass" tool (bbox volume × collision material density, `yft/operators.py:400-431`).
- **Drawables (`.ydr`)** have no mass property in Sollumz. Sollumz computes the bound **volume, centre of gravity and
  inertia** on export (box/sphere/capsule/cylinder/mesh formulas, `ybnexport.py:193-283`; composite combination
  "uniform density so volume == mass", lines 80-108). How the game derives the mass of a dynamic ydr prop (for
  example volume × material density) is **UNVERIFIED**.
- The ytyp `Dynamic` (flag18) and `Static` (flag6) archetype flags are the obvious switches. Their effect is
  **UNVERIFIED** (B7).

### B9. Per-part solid / non-solid

- One drawable has **one root bound**, so use one **Bound Composite with several children** (`ydrexport.py:942-973`).
- Solid part: a child (BVH Empty with Poly Mesh / Poly Box children, or a primitive Box/Cylinder) with
  **General (Default)** flags.
- Non-solid part: give it **no bound child** (simplest), or a child with restricted flags (B6-2). Flags live per
  child, on the BVH Empty or the primitive, so two children can behave differently
  (`ybnexport.py:114-147`, flags read per object).
- Collision materials can also differ per face inside one Poly Mesh (`ybnexport.py:418`).

---

## Part C — Recipes

The snippets assume Blender with Sollumz enabled. `SZ = "bl_ext.user_default.sollumz"` matches the repo exporter
(`sollumz_export_ydr.py:41`). Module access uses `sys.modules[...]`, as in the exporter.

```python
import bpy, sys
SZ = "bl_ext.user_default.sollumz"
shmat   = sys.modules[SZ + ".ydr.shader_materials"]           # create_shader(), shadermats
matops  = sys.modules[SZ + ".ydr.operators.materials"]         # MaterialConverter
colmats = sys.modules[SZ + ".ybn.collision_materials"]         # collisionmats, create_collision_material_from_index
bh      = sys.modules[SZ + ".tools.boundhelper"]               # convert_obj_to_composite, apply_flag_preset, create_bound_shape
props   = sys.modules[SZ + ".sollumz_properties"]              # SollumType

def set_param(mat, name, value):
    """Shader parameter nodes are named after the parameter; floats have one socket 'X'."""
    node = mat.node_tree.nodes[name]          # e.g. "emissiveMultiplier"
    node.set_float(value)                     # clamps to Shaders.xml min/max (0..16 for emissiveMultiplier)

def col_index(name):
    return [m.name for m in colmats.collisionmats].index(name)
```

### C1. Whole prop glowing

UI: select the mesh → Sollumz Tools → Shader Tools → choose **EMISSIVE** (or **EMISSIVESTRONG**) →
**Convert All Materials** → raise `emissiveMultiplier` under Material → Sollumz → Value Parameters.

```python
ob = bpy.context.active_object
for i, m in enumerate(list(ob.data.materials)):
    new = matops.MaterialConverter(ob, m).convert("emissive.sps")    # same call style as the repo exporter
    set_param(new, "emissiveMultiplier", 4.0)
# then assign the DDS image to new.node_tree.nodes["DiffuseSampler"].image (glow colour = this texture)
```

That `MaterialConverter.convert()` returns the new material is shown by its signature at
`ydr/operators/materials.py:176` and by the repo exporter, which uses the return value (`sollumz_export_ydr.py:276`).

### C2. Only a sign or lamp part glowing

Assign the sign faces to their own material slot (Edit Mode → material slot → Assign). Convert only that slot.

```python
ob = bpy.context.active_object
body, sign = ob.data.materials[0], ob.data.materials[1]
matops.MaterialConverter(ob, body).convert("default.sps")
glow = matops.MaterialConverter(ob, sign).convert("emissivestrong.sps")   # default multiplier 16
set_param(glow, "emissiveMultiplier", 8.0)
```

Optional real light: Light Tools → Create Light (Spot) with the Drawable active. Then in Python:

```python
L = light_obj.data                     # created by bpy.ops.sollumz.create_light()
L.light_properties.intensity = 5.0     # stored as energy = 5*500
L.light_properties.falloff = 8.0
L.light_properties.corona_size = 1.0
L.color = (1.0, 0.8, 0.5)
```

### C3. Glow only at night

Use a `*night*` shader. The night-only behaviour is a game assumption: **UNVERIFIED**, test in-game.

```python
night = matops.MaterialConverter(ob, sign).convert("emissivenight.sps")
set_param(night, "emissiveMultiplier", 4.0)
# matching light, on 20:00-06:00 like the bundled streetlight preset (0xF0003F)
L.time_flags.total = str(0xF0003F)     # `total` setter updates the hour1..hour24 bools (sollumz_properties.py:417-420)
```

Setting `.total` as a decimal string follows the preset JSON (`"time_flags": "15728703"`,
`light_presets.json:74`) and the property definition (`sollumz_properties.py:417`). The update callback that
spreads `total` into `hourN` is `update_flags_total` (`sollumz_properties.py:392-404`). Bit order follows `flag_names` if set, otherwise the
annotation order (`sollumz_properties.py:389-390`).

### C4. Solid prop (embedded BVH collision)

UI: before **Convert to Drawable**, tick **Auto-Embed Collision**. Then check that the `<name>.col` composite exists
and its BVH has flags (General (Default)). Give the poly mesh a collision material.

```python
scn = bpy.context.scene
scn.auto_create_embedded_col = True              # ydr/properties.py:711
scn.sz_default_flag_preset_name = "General (Default)"
bpy.ops.sollumz.converttodrawable()              # creates "<drawable>.col" composite -> .bvh -> .poly_mesh
drawable = ob.parent
mat = colmats.create_collision_material_from_index(col_index("WOOD_SOLID_MEDIUM"))
for o in drawable.children_recursive:
    if o.type == "MESH" and o.sollum_type == props.SollumType.BOUND_POLY_TRIANGLE:
        o.data.materials.clear(); o.data.materials.append(mat)
```

This is what `sollumz_export_ydr.py --collision mesh --collision-material WOOD_SOLID_MEDIUM` already does
(`sollumz_export_ydr.py:300-330`). For a cheaper bound, replace the poly mesh with a Bound Box child
(`bh.create_bound_shape(props.SollumType.BOUND_BOX)`, sized with `obj.sz_bound_shape.box_extents`,
`ybn/properties.py:306`), parented to the composite, with flags applied via
`bh.apply_flag_preset(box, "General (Default)")`.

### C5. Non-solid / walk-through prop

Simplest and certain: **no bounds**.

```python
scn.auto_create_embedded_col = False
bpy.ops.sollumz.converttodrawable()
# ytyp: physics_dictionary stays "" (set automatically when no collision is present)
```

Repo exporter: `--collision none`. A selective alternative (bullets and camera hit, people walk through) uses
flags. This is **UNVERIFIED in-game**:

```python
bvh = next(o for o in drawable.children_recursive if o.sollum_type == props.SollumType.BOUND_GEOMETRYBVH)
for n in type(bvh.composite_flags1).__annotations__:          # same loop as sollumz.clear_col_flags
    setattr(bvh.composite_flags1, n, False); setattr(bvh.composite_flags2, n, False)
bvh.composite_flags1.map_weapon = True
for n in ("projectile", "test_weapon", "test_camera"):
    setattr(bvh.composite_flags2, n, True)
```

### C6. Solid base + non-solid decorative part

One composite. Give the base a bound child with default flags and give the decoration no bound.

```python
base_col = base_mesh.copy(); base_col.data = base_mesh.data.copy()
bpy.context.collection.objects.link(base_col)
comp = bh.convert_obj_to_composite(base_col, props.SollumType.BOUND_GEOMETRYBVH, "General (Default)")
comp.parent = drawable                                   # one root bound per drawable (ydrexport.py:942-973)
m = colmats.create_collision_material_from_index(col_index("METAL_SOLID_MEDIUM"))
base_col.data.materials.clear(); base_col.data.materials.append(m)
# the decorative mesh (e.g. glowing sign) gets NO bound child -> walk-through
```

Possible pitfall: `convert_obj_to_composite` copies the source object's location and parent onto the composite
(`boundhelper.py:145-161`). Check placement after reparenting.

---

## Part D — Open questions (not confirmable from these sources)

1. Whether `*night*` emissive shaders are really dark by day and lit at night in-game, and what decides the
   switch (game clock or timecycle).
2. Whether black or dark areas of the `DiffuseSampler` give zero emission in-game (texture-as-mask approach), and
   what `matMaterialColorScale` / `HardAlphaBlend` do for emissive shaders.
3. What `emissivenight_geomnightonly` does exactly (geometry hidden by day?).
4. Whether high `emissiveMultiplier` values produce bloom.
5. Light `time_flags = 0` (the Default preset): always on, or never on?
6. The bit layout of light flags. The decoding of presets 1408 / 384 / 2097152 into named flags is based on
   annotation order and was not checked against the szio writer.
7. The exact engine rules for type-vs-include flag matching on **spawned props** (not map collisions), and
   whether the restricted-flag recipe (C5 alternative) lets peds and vehicles through while bullets hit.
8. How a dynamic ydr prop's mass is derived in-game, and the effect of archetype flags `Static` / `Dynamic` /
   `Override Physics Bounds` / `Dont Avoid By Peds` on spawned props.
9. Whether a prop with no bounds can still be physically active (fall, `PlaceObjectOnGroundProperly`).
10. FiveM runtime natives for collision toggling (`SetEntityCollision`, etc.) and for clock control were not fetched from
    the official native reference.
11. Whether the ytyp Time archetype affects entities created by script (`CreateObject`) or only ymap-placed entities.
12. Vertex-colour masking for prop emissive shaders (only vehicle light IDs are shown in the source).
13. Which DDS formats (BC3/BC5/BC7) the game accepts for alpha emissive textures. The current exporter writes BC1 only.

## Sources

- Local source: Sollumz 2.9.1 at `<SZ>` and szio 1.4.0 at `<SZIO>`, with the file:line references above.
- [Sollumz docs — Collisions (.ybn)](https://docs.sollumz.org/documentation/collisions.ybn)
- [Sollumz docs — Creating Static Collisions](https://docs.sollumz.org/tutorials/creating-static-collisions)
- [Sollumz docs — Light IDs](https://docs.sollumz.org/documentation/fragments.yft/vehicle-setup/light-ids)
- [Sollumz docs 2.5 — Lighting (.ydr)](https://docs.sollumz.org/2.5/documentation/lighting-.ydr)
- [FiveM Assets Manual — Part 5: Collision Editing and Creation](https://docs.fivem.net/docs/assets-manual/beginner-series/part-5/)
