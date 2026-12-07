# Crystal altar (spinning rune ring + purple light)

A dark-stone altar in a stylised fantasy look: a stepped plinth with skulls whose eyes glow, curved
horns round a tapered pillar, a spiked and riveted bowl, a floating purple crystal and a floating
ring of glowing runes. One looping clip turns the ring and the crystal. A real Sollumz point light
in the crystal's purple lights the surroundings in game. It is the worked example of a single
looping spin clip and a light bound to a moving bone.

![still](preview/still.jpg)

![altar_spin](preview/altar_spin.gif)

| | |
|---|---|
| Technique | Procedural (bpy): stacked cylinders, lofted square pillar, swept tapered horns, cone spikes, ico-sphere skulls and rivets, hexagonal crystal, flat-torus ring bands with extruded rune glyphs |
| Size | 1.87 x 1.87 x 1.88 m (about the player's height; the bowl is at chest height) |
| Triangles | 3,476 |
| Parts → bones | `crystal_altar_base` (root, bottom centre), `crystal_altar_pillar` (foot), `crystal_altar_bowl` (underside) → `crystal_altar_root`; `crystal_altar_ring` (ring centre, z 1.34) → `crystal_altar_ring`; `crystal_altar_crystal` (crystal centre, z 1.57) → `crystal_altar_crystal`. 3 bones |
| Materials | `crystal_altar_stone_dark`, `_stone_light`, `_metal`, `_bone`: 64x64 mottled textures (GTA's `default.sps` needs a diffuse map); `crystal_altar_glow` (purple emission: crystal, rune ring, skull eyes, socket) exported as `emissive.sps`, emissiveMultiplier 4 |
| Light | Sollumz point light, colour `#b040ff`, intensity 4, range 6 m, corona 1, always on, bound to `crystal_altar_crystal` so it bobs with the crystal |
| Clip (`altar_anims.json`, 30 fps) | `altar_spin` 8.0 s loop: the ring turns once counter-clockwise; the crystal turns twice the other way and bobs 3.5 cm twice. LINEAR keys every 10 frames, so the speed is even and the loop has no hitch |
| Checks | `check_mesh.py` PASS; 360° turntable with the player checked (8 views + top); Eevee frames of the clip checked; export read-back: 3 bones, 3,476 tris, clip `altar_spin`, light at (0, 0, 1.57) on the crystal bone |

![turntable](preview/turntable_sheet.jpg)

## Rebuild and export

```bash
blender -b -P examples/crystal_altar/build_crystal_altar.py -- out/crystal_altar
python skills/3d-inflate/scripts/validation/check_mesh.py out/crystal_altar/crystal_altar.glb
python examples/crystal_altar/make_anims.py            # only after changing the motion
blender -b -P skills/3d-inflate/scripts/blender/rig_parts.py -- --input out/crystal_altar/crystal_altar.glb \
    --output out/crystal_altar/crystal_altar_rig.blend --name crystal_altar \
    --anim examples/crystal_altar/altar_anims.json --preview out/crystal_altar/anim_preview
blender -b -P skills/3d-inflate/scripts/export/sollumz_export_animated.py -- --input out/crystal_altar/crystal_altar_rig.blend \
    --name crystal_altar --resource out/anim_props --emissive auto --emissive-strength 4 \
    --light point --light-pos 0,0,1.57 --light-color "#b040ff" --light-intensity 4 --light-range 6 \
    --corona 1.0 --light-bone crystal_altar_crystal --test-command
```

`--light-pos` is given because `auto` would take the centre of all glowing faces, which the skull
eyes pull down towards the plinth. `--light-bone` is given because `auto` would pick the ring (it
has the most glowing area), and the light belongs in the crystal.

Glow previews (Eevee with bloom; the purple point lights are preview only):

```bash
blender -b -P examples/crystal_altar/render_altar.py -- --input out/crystal_altar/crystal_altar_rig.blend \
    --out out/crystal_altar/render
blender -b -P examples/crystal_altar/render_altar.py -- --input out/crystal_altar/crystal_altar_rig.blend \
    --out out/crystal_altar/frames --clip altar_spin --step 4 --size 400
```

The export ends with `RESULT: OK`. Convert `stream/crystal_altar.ycd.xml` to a binary
`crystal_altar.ycd` with CodeWalker before starting the resource. In game:
`/animprop crystal_altar crystal_altar altar_spin`.

## Limits (not verified in game)

- Not spawn-tested in FiveM yet. The light, the emissive shader on a skinned drawable and the
  clip are read back correctly by Sollumz but have not been seen in game.
- The glow is a constant emissive shader; the runes do not pulse (that would need a shader or UV
  animation). The light's brightness is constant too (`--light-flash` can add flicker).
- The ring and crystal float on their bones; there is no collision for them, only for the drawable
  as a whole (`--collision mesh`).
