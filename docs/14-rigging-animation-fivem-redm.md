# 14 — Skeletons, Rigging and Animation for FiveM / RedM

The agent-facing rules and commands are in `skills/3d-inflate/references/rigging-animation.md`;
the worked example is `examples/animated_chest/`. This page keeps the planning behind them.

## Source

A planning chat (Blender + Sollumz + CodeWalker for FiveM / RedM, focused on skeletons and
animation) set the scope to **Animation scope = all, pipeline target = ped**, and proposed a
knowledge base. Its main points, summarised:

- Rigging, skinning and animation are their own discipline next to static props: a separate
  knowledge area, but plugged into the same skill so a modelled prop can go on to be rigged.
- Knowledge modules: Blender core (mesh, UV, transforms, export) → rigging (armature, bone
  hierarchy, weight painting, skinning) → animation (keyframes, actions, NLA, graph editor) →
  GTA V formats (YDR, YDD, YFT, YCD through Sollumz and CodeWalker) → RedM kept separate → peds and
  weapons (ped skeleton, clothing, weapon rigs, attachments) → validation (bones, weights, export,
  in-game test).
- A suggested learning order: mesh and topology, armature and hierarchy, weights, actions, then
  the Sollumz formats and in-game testing.
- Proposed sections for a deep reference: ped creation, animal rigging, animation fundamentals,
  animation production (ped, weapon, prop, vehicle, animal, facial, IK), Sollumz and CodeWalker
  (import, export, XML, drawable, clip dictionary), game integration (resource, streaming, runtime
  test), validation and troubleshooting (an error database).
- Game skeletons: learn Rockstar bone naming, bone index vs bone ID, parent hierarchy, root and
  pelvis, hand / finger, spine / neck / head, IK and attachment bones. Naming bones freely
  without matching the game skeleton breaks animations. Keep a reference table per skeleton
  (freemode male, freemode female, MP / NPC peds, facial) with name, ID, parent and role.
- `.ycd` (clip dictionary) is RAGE's animation container: **animations** (per-bone tracks) and
  **clips** (named, timed uses of animations with tags and properties). Sollumz exports it as
  CodeWalker XML. Not every animation is bone motion: there are object, UV and IK / metadata
  driven ones too.
- Sources to rely on: Sollumz documentation and source (YCD import / edit / export), the Blender
  manual (armatures, skinning, posing, actions, NLA), CodeWalker (repository, RPF Explorer).
- RedM needs its own pipeline from the start; a GTA V `.ycd` from Sollumz is not an RDR2 file.
  The chat noted RDR YCD export code in Sollumz_RDR around October 2026, but having export code is
  not proof the binary works in game, so it is not a required dependency.
- Phase 1: gather the knowledge base, build real test assets to prove the workflow, then write the
  skill text and connect it to 3D Inflate.

## What was built (phase 1)

Checked against the installed tools (Sollumz 2.9.1, Blender 5.3) rather than taken from the chat:

| Finding | Consequence |
|---|---|
| Sollumz stores a skinned drawable as the **armature object** with `sollum_type = drawable` | `sollumz_export_animated.py` turns the rig armature into the drawable; meshes become its models |
| Bone tags: Sollumz hashes the bone name (`BoneProperties.calc_tag_hash`), root = 0; imported game bones keep manual tags | Prop rigs need no tag table; ped clips must be keyed on an imported game skeleton |
| Sollumz has a table of ~800 game bones (`tools/BoneProperties.xml`), e.g. `SKEL_R_Hand` = 57005, `SKEL_L_Hand` = 18905 | Documented for hand-built skeletons and `AttachEntityToEntity` |
| Clip dictionary = `CLIP_DICTIONARY` object with `CLIPS` and `ANIMATIONS` children; an animation points at an action and a target (armature data) | Built headless from every action |
| `.ycd` export is legacy **XML only** (`<name>.ycd.xml`); binary `.ydr` / `.ytyp` go through szio | A CodeWalker conversion step is required; documented, plus an untested converter script |
| Archetype has `clipDictionary` and the flag "Has Anim (YCD)" | Set on the exported `.ytyp` |
| Blender 5 actions are layered (slots / channelbags) | Scripts read F-curves through a layered-aware helper |

New files: `scripts/blender/rig_parts.py`, `scripts/blender/animate_bones.py`,
`scripts/export/sollumz_export_animated.py`, `scripts/export/codewalker_xml_to_binary.ps1`,
`templates/fivem/client_anim_test.lua`, `references/rigging-animation.md`,
`examples/animated_chest/`. The static route (`sollumz_export_ydr.py`) is unchanged and its helpers
are reused.

## Not verified yet

- In-game playback of the example (`/animprop`), for the prop and for a ped clip.
- `codewalker_xml_to_binary.ps1` (no CodeWalker on the dev machine).
- Whether "Has Anim (YCD)" in the archetype is needed for `PlayEntityAnim` on a spawned object, or
  only for world-placed animated archetypes.

## Next phases

1. In-game test of the chest; fix whatever the game rejects; add the results here.
2. Ped clip example on an imported freemode skeleton (needs the user's own game files).
3. Clothing component (`.ydd`) skinned to the freemode skeleton.
4. Fragments (`.yft`) with physics bones; UV animation; clip tags (events).
5. Weighted (bending) skin for creatures and animals.
6. RedM: only once an RDR clip from Sollumz_RDR is confirmed in game.
