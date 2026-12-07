# Apple tree (wind idle + a light on every apple)

A stylised apple tree, almost three times the player's height: a twisted trunk with a root flare,
five branches, ten round leaf clumps made of overlapping pointed leaves, and sixteen red apples that
glow. One looping idle clip moves it like a tree in a light breeze. Each apple carries its own
Sollumz point light, bound to the apple's bone, so the light swings with the fruit. It is the
worked example of `--light-each` (one light per glowing piece) and of a layered wind idle.

| Day | Dusk |
|---|---|
| ![day](preview/still_day.jpg) | ![dusk](preview/still_dusk.jpg) |

![tree_idle](preview/tree_idle.gif)

| | |
|---|---|
| Technique | Procedural (bpy): lofted trunk with five root lobes and twisting bark ridges, curved tapered branches, leaf clumps (a dark ico-sphere core covered with about 150 raised pointed leaves each, laid down the surface like scales), lathed apples with a dimple, stem and leaf, grassy slab with tufts |
| Size | 4.32 x 4.47 x 4.90 m (2.7x the player; the lowest leaves are at about 2.2 m, so the player fits under the canopy) |
| Triangles | 13,282 |
| Parts → bones | `apple_tree_base` → `apple_tree_root`; `apple_tree_trunk` (foot); `apple_tree_branch_<n,e,s,w,up>` (where it leaves the trunk); `apple_tree_leaves_<low0-5,mid0-2,top>` (on the side facing its branch); `apple_tree_apple_<00-15>` (top of the stem). 33 bones |
| Skin | Trunk and branches soft (`--soft "*_trunk,*_branch_*"`): they bend from their base instead of tipping. Clumps and apples rigid |
| Materials | `apple_tree_atlas` 128x128 gradient atlas (three leaf greens, clump core, bark, dark bark, grass, soil); `apple_tree_glow` (red emission, apples only) exported as `emissive.sps`, emissiveMultiplier 4 |
| Lights | 16 Sollumz point lights, `--light-each island`: one at the centre of every apple, each bound to that apple's bone. Colour `#ff3a24`, intensity 1.5, range 3 m, corona 0.4, always on, no shadows |
| Clip (`tree_anims.json`, 30 fps) | `tree_idle` 8.0 s loop: one gust signal drives the tree; the trunk bends under 1°, the branches follow 0.35 rad later, the clumps 0.8 rad later with a quick rustle and a 0.8 % breathing scale, the apples swing on their stems 1.3 rad behind their clump. The crown travels about 14 cm, the apples 12–16 cm; the loop closes with no gap |
| Checks | `check_mesh.py` PASS; 360° turntable with the player checked (8 views + top); Eevee frames of the clip checked; bone travel and loop seam measured; export read-back: 33 bones, 13,282 tris, clip `tree_idle`, 16 lights, each on its apple bone |

![turntable](preview/turntable_sheet.jpg)

## Rebuild and export

```bash
blender -b -P examples/apple_tree/build_apple_tree.py -- out/apple_tree
python skills/3d-inflate/scripts/validation/check_mesh.py out/apple_tree/apple_tree.glb
python examples/apple_tree/make_anims.py            # only after changing the motion
blender -b -P skills/3d-inflate/scripts/blender/rig_parts.py -- --input out/apple_tree/apple_tree.glb \
    --output out/apple_tree/apple_tree_rig.blend --name apple_tree --soft "*_trunk,*_branch_*" \
    --anim examples/apple_tree/tree_anims.json --preview out/apple_tree/anim_preview
blender -b -P skills/3d-inflate/scripts/export/sollumz_export_animated.py -- --input out/apple_tree/apple_tree_rig.blend \
    --name apple_tree --resource out/anim_props --emissive auto --emissive-strength 4 \
    --light point --light-each island --light-max 16 --light-color "#ff3a24" \
    --light-intensity 1.5 --light-range 3 --corona 0.4 --test-command
```

`--light-each island` finds every connected piece of glowing faces (here: each apple) and puts a
light at its centre, bound to the bone with the most weight on that piece. `--light-max` merges the
nearest pieces until at most that many lights remain; `--light-max 6` would give six lights, each
between two or three neighbouring apples, which is cheaper in game.

Glow previews (Eevee with bloom; the red point lights on the apple bones are preview only):

```bash
blender -b -P examples/apple_tree/render_tree.py -- --input out/apple_tree/apple_tree_rig.blend \
    --out out/apple_tree/render --light dusk          # or --light day
blender -b -P examples/apple_tree/render_tree.py -- --input out/apple_tree/apple_tree_rig.blend \
    --out out/apple_tree/frames --light dusk --clip tree_idle --step 4 --size 400
```

The export ends with `RESULT: OK`. Convert `stream/apple_tree.ycd.xml` to a binary `apple_tree.ycd`
with CodeWalker before starting the resource. In game: `/animprop apple_tree apple_tree tree_idle`.

## What makes the idle look natural

- **One wind, many delays.** Every bone follows the same gust signal, each level later and
  stronger than the one it hangs from (trunk → branch → clump → apple), so a gust travels up the
  tree instead of everything moving at once.
- **Bending wood.** The trunk and branches are soft-skinned, so they curve; the foot of the trunk
  stays planted in the grass.
- **Rustle on top.** The clumps add faster sines (periods of 2.7 s and 1.6 s) on their own phases,
  and breathe very slightly in scale.
- **Hanging fruit.** Apples pivot at the top of their stem and lag furthest behind, like pendulums.
- **Seamless loop.** All sine periods divide the 8 s loop and the clip uses `cycle`, so it repeats
  without a pop.

## Limits (not verified in game)

- Not spawn-tested in FiveM yet. The 16 lights, the emissive shader on a skinned drawable and the
  clip are read back correctly by Sollumz but have not been seen in game.
- 16 lights is a lot for one prop. They have no shadows and a 3 m range; if a scene with many trees
  gets slow, export with `--light-max 4` to `6`, or `--corona-only` for glow halos that light nothing.
- The apples glow with a constant emissive shader; they do not pulse. The lights sit inside the
  apples; with no shadows they still light the leaves and the ground.
- Collision is one mesh of the rest pose (`--collision mesh`), including the canopy. For a tree the
  player walks under, a trunk-only collision would be better (not done here).
