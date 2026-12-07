# Animated treasure chest (rigging + animation route)

A low-poly treasure chest whose lid opens on its back hinge and whose latch swings as the lid
lifts. It is the worked example of the rigging + animation route
(`skills/3d-inflate/references/rigging-animation.md`, Route A): the normal parted model, then
bones, clips and the FiveM export as a skinned `.ydr` + clip dictionary + `.ytyp`.

![chest_open: frames 0, 15, 30](preview/chest_open_sheet.png)

| | |
|---|---|
| Technique | Procedural (bpy), 3 parts with origins on their pivots |
| Size | 0.81 x 0.53 x 0.57 m |
| Triangles | 144 |
| Parts → bones | `chest_body` → `treasure_chest_root` (tag 0), `chest_lid` → `chest_lid` (pivot on the back hinge), `chest_latch` → `chest_latch` (child of the lid) |
| Skin | Rigid: every vertex 100 % on its part's bone |
| Clips (`chest_anims.json`, 30 fps) | `chest_open` 1.0 s, `chest_close` 0.8 s, `chest_idle_open` 2.0 s loop |
| Texture | `chest_palette.png`, 32x16 two-swatch palette (wood, iron) |
| Checks | `check_mesh.py` PASS; clip previews checked; export read-back: 3 bones, 144 tris, 3 clips |

## Rebuild and export

```bash
blender -b -P examples/animated_chest/build_chest.py -- out/animated_chest
python skills/3d-inflate/scripts/validation/check_mesh.py out/animated_chest/treasure_chest.glb
blender -b -P skills/3d-inflate/scripts/blender/rig_parts.py -- --input out/animated_chest/treasure_chest.glb \
    --output out/animated_chest/chest_rig.blend --name treasure_chest \
    --anim examples/animated_chest/chest_anims.json --preview out/animated_chest/anim_preview
blender -b -P skills/3d-inflate/scripts/export/sollumz_export_animated.py -- --input out/animated_chest/chest_rig.blend \
    --name treasure_chest --resource out/anim_props --test-command
```

The export ends with `RESULT: OK` and writes `stream/treasure_chest.ydr`, `stream/treasure_chest.ytyp`
(archetype with `clipDictionary = treasure_chest` and "Has Anim (YCD)") and
`stream/treasure_chest.ycd.xml`. Convert the last one to a binary `treasure_chest.ycd` with
CodeWalker (see the reference, "YCD to binary") before starting the resource.

In game: `/animprop treasure_chest treasure_chest chest_open`, then
`/propclip treasure_chest chest_close`. Not spawn-tested in game yet.

## Change the motion

Edit `chest_anims.json` and run `rig_parts.py` again (or `animate_bones.py` on the saved
`chest_rig.blend`). `rot` is degrees about the model axes around the part's pivot: the lid opens
with a negative X rotation because it is hinged at the back.
