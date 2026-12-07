# Glowing mushroom log (soft motion + glow)

A stylised cut log with five red-capped mushrooms whose spots glow. The mushrooms move softly:
the stems bend instead of tipping like sticks, the caps trail behind them, and everything
squashes and stretches. It is the worked example of soft bend weights (`rig_parts.py --soft`),
`scale` keys and emissive materials on an animated prop.

![day and dusk](preview/stills_day_dusk.jpg)

![mushroom_boop](preview/mushroom_boop.gif)

| | |
|---|---|
| Technique | Procedural (bpy): bark tube with recessed end grain, bent tapered stems, wavy caps from a profile, raised glowing spots |
| Size | 0.94 x 0.74 x 0.98 m (about half the player's height) |
| Triangles | 3,012 |
| Parts → bones | `mushroom_log_body` → `mushroom_log_root`; `mushroom_log_stem_<k>` (pivot where it leaves the log) → `mushroom_log_cap_<k>` (pivot at the stem top), k = big, left, top, tiny, right. 11 bones |
| Skin | Body and caps rigid; stems soft (`--soft "*_stem_*"`): weights blend from the root bone at the base to the stem bone at the top, so a rotation bends the stem |
| Materials | `mushroom_log_atlas` 256x128 gradient atlas (cap red > orange > cream, stem, bark grain, end-grain rings); `mushroom_log_glow` for the spots (emission), exported as `emissive.sps`, emissiveMultiplier 4 |
| Clips (`mushroom_anims.json`, 30 fps) | `mushroom_idle` 4.0 s loop: sway + breathing, every mushroom on its own phase. `mushroom_boop` 1.6 s: squash, stretch, springy wobble rippling from the big mushroom out. `mushroom_wake` 1.2 s: pop up from tiny, overshoot, settle |
| Checks | `check_mesh.py` PASS; 360° turntable checked; Eevee frames of every clip checked; export read-back: 11 bones, 3,012 tris, 3 clips with rotation, translation and scale tracks |

## Rebuild and export

```bash
blender -b -P examples/glow_mushroom_log/build_mushroom_log.py -- out/glow_mushroom_log
python skills/3d-inflate/scripts/validation/check_mesh.py out/glow_mushroom_log/mushroom_log.glb
python examples/glow_mushroom_log/make_anims.py            # only after changing the motion
blender -b -P skills/3d-inflate/scripts/blender/rig_parts.py -- --input out/glow_mushroom_log/mushroom_log.glb \
    --output out/glow_mushroom_log/mushroom_log_rig.blend --name mushroom_log --soft "*_stem_*" \
    --anim examples/glow_mushroom_log/mushroom_anims.json --preview out/glow_mushroom_log/anim_preview
blender -b -P skills/3d-inflate/scripts/export/sollumz_export_animated.py -- --input out/glow_mushroom_log/mushroom_log_rig.blend \
    --name mushroom_log --resource out/anim_props --emissive auto --emissive-strength 4 --test-command
# optional: real light on the log, in the spots' colour, following the big cap
#   add  --light point --light-intensity 2 --light-range 4 --corona 0.8 --light-flash candle
```

Glow previews (Eevee with bloom; the workbench previews of `rig_parts.py` show no glow):

```bash
blender -b -P examples/glow_mushroom_log/render_glow.py -- --input out/glow_mushroom_log/mushroom_log_rig.blend \
    --out out/glow_mushroom_log/render --light dusk
blender -b -P examples/glow_mushroom_log/render_glow.py -- --input out/glow_mushroom_log/mushroom_log_rig.blend \
    --out out/glow_mushroom_log/frames --clip mushroom_boop --step 1 --size 400
```

The export ends with `RESULT: OK`. Convert `stream/mushroom_log.ycd.xml` to a binary
`mushroom_log.ycd` with CodeWalker before starting the resource. In game:
`/animprop mushroom_log mushroom_log mushroom_idle`, then `/propclip mushroom_log mushroom_boop`.

## What makes it soft

- **Bending stems.** `--soft` shares each stem vertex between the root bone and the stem bone, so
  turning the stem bone curves the stem from its base instead of tipping a straight stick.
- **Overlap.** In `mushroom_idle` the cap keys trail the stem by about 0.9 rad of the cycle, and in
  `mushroom_boop` the cap wobble starts 3 frames after the stem squash.
- **Squash and stretch.** `scale` keys: the stem squashes (`[1.1, 1.1, 0.8]`) then stretches,
  the cap puffs out as the stem squashes; the volume stays about the same.
- **Ripple.** Each mushroom has its own delay (big 0, top 3, left 4, right 5, tiny 6 frames), so a
  poke travels across the group instead of moving everything at once.

## Limits (not verified in game)

- Not spawn-tested in FiveM yet. The `.ycd` scale tracks and the `emissive.sps` shader on a skinned
  drawable are read back correctly by Sollumz but have not been seen in game.
- In `mushroom_wake` the bottom of each stem stays full size (it is weighted to the root bone), so
  the mushrooms start as small sprouts rather than from nothing.
- The glow is a constant emissive shader; each spot glows, but there is no per-spot pulse in game
  (a pulse would need a UV or shader animation). The point light in the dusk preview is preview only.
