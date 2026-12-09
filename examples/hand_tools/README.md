# Hand tools and weapons (hard surface)

Four hand-held props built with the skill's hard-surface helpers
(`skills/3d-inflate/scripts/blender/hardsurface.py`): a fixed-blade knife, a claw hammer, a
combination wrench and a generic, unbranded pistol.

![top view](preview/top.png)

![pistol](preview/pistol.png) ![knife](preview/knife.png)

| | |
|---|---|
| Technique | Hard surface: side-view outlines extruded, a ground blade, lathe, boolean cuts, chamfer + smooth-by-angle + weighted normals |
| Knife | 0.31 m long, 1,408 tris: grind-bevelled blade, guard, paracord handle with finger grooves, pommel with lanyard hole |
| Claw hammer | 0.34 m long, 580 tris: oval hickory handle, rubber grip, head with split claw, chrome face |
| Wrench | 0.21 m long, 776 tris: one part, with the ring end and open end made by booleans (12-point ring, 13 mm jaw tilted 15°) |
| Pistol | 0.185 m long, 2,954 tris: slide with serrations, ejection port and bore; frame with a cut trigger guard; grip panel, trigger, sights, magazine base |
| Texture | `hand_tools_palette.png`, one swatch atlas and one material |
| Checks | `check_mesh.py` PASS on all five GLBs; 360° turntable checked (`preview/turn_*.png`). The "may be flat" warning is expected for tools lying flat |

## Rebuild

```bash
blender -b -P examples/hand_tools/build_hand_tools.py -- out/hand_tools
python skills/3d-inflate/scripts/validation/check_mesh.py out/hand_tools/pistol.glb
blender -b -P skills/3d-inflate/scripts/blender/render_preview.py -- --input out/hand_tools/hand_tools_lineup.glb \
    --out out/hand_tools/turn --turntable 8 --engine eevee
```

Each tool is its own GLB, lying on its side with the origin at the bottom centre (a world prop).
The script prints each tool's grip point in the exported file's coordinates. Use it as the
offset to attach the prop to the right-hand bone (57005). That offset is not tested in game yet.

## As add-on weapons

The build also writes `<tool>_weapon.glb` in an older weapon pose (origin at the grip, +X forward,
edge or face towards -Z) that turned out wrong in game; run it through `weapon_pose.py` and
export with `--weapon-skeleton` (see `references/fivem-weapons.md`). The knife, hammer and wrench were turned into add-on weapon resources
with the KNIFE, HAMMER and WRENCH templates. The YDR export and meta generation passed and all
metas parse as XML. They are not tested in game. Steps: `skills/3d-inflate/references/fivem-weapons.md`.

```bash
blender -b -P skills/3d-inflate/scripts/export/sollumz_export_ydr.py -- --input out/hand_tools/claw_hammer_weapon.glb \
    --name w_me_ai_clawhammer --out out/hand_tools/weapons
python skills/3d-inflate/scripts/export/fivem_addon_weapon.py --template <templates>/WEAPON_HAMMER \
    --name WEAPON_AI_CLAWHAMMER --model w_me_ai_clawhammer --ydr out/hand_tools/weapons/w_me_ai_clawhammer.ydr \
    --label "Claw Hammer" --order 10002 --resource out/addon_weapons/weapon_ai_clawhammer --test-command
```

## How each part was made

| Part | Builder | Finish |
|------|---------|--------|
| Knife blade | `blade(pts, spine=4.5 mm, grind=8 mm, edge_idx=edge + clip)` | 0.4 mm chamfer, split at 35° |
| Knife handle | `profile_prism` with finger grooves in the outline | 6 mm, 3-segment round bevel |
| Pommel | `profile_prism` + `boolean` lanyard hole | 1.5 mm, 2 segments |
| Hammer handle and grip | `lathe` squashed to an oval (`Matrix.Diagonal((1, .72, 1, 1))`) | smooth by angle only |
| Hammer head | `profile_prism` + V-shaped claw split `boolean` | 1.8 mm chamfer |
| Wrench | 3 prisms `boolean` UNION, then ring, slot and throat cut with DIFFERENCE | 1 mm chamfer |
| Slide | `profile_prism`, 14 serration cutters joined into one `boolean`, port and bore cut | 1.2 mm, 2 segments |
| Frame | `profile_prism` with the trigger-guard hole cut by a second prism | 1.5 mm, 2 segments |
