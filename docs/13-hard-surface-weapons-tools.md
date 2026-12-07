# 13 — Hard Surface: Weapons and Tools

Research and design notes for adding weapons and tools to the skill. The skill-side reference
is `skills/3d-inflate/references/hard-surface.md`, and the worked example is
`examples/hand_tools/`.

## Problem

Weapons and tools made with the skill looked weak. Inflate rounds every edge, so a knife comes
out like a plush toy. The procedural route used boxes and cylinders with no chamfers, smooth
shading or custom normals, and nothing read like the real silhouette. Machined objects are
recognised by three things:

1. **The silhouette**, mostly from the side.
2. **Crisp but chamfered edges** that catch a thin line of light.
3. **Flat faces that shade flat**: no smudgy gradients from smooth shading across hard corners.

## Sources

- Blender Python API reference, https://docs.blender.org/api/current/. The site returned
  HTTP 403 to automated fetches (December 2026), so every API name below was read from the
  installed **Blender 5.3.0**. Enum identifiers and defaults came from `bl_rna`, `bmesh.ops`
  signatures from `__doc__`, and the remaining enum values were tested by calling the ops.
  This is more reliable than the docs for the version the scripts run on.

## API findings (Blender 5.3)

| Topic | Finding | Effect on the skill |
|-------|---------|---------------------|
| Auto Smooth | Removed in 4.1: no `use_auto_smooth` and no `calc_normals_split`. Use `Mesh.set_sharp_from_angle(angle)`, the `sharp_edge` attribute, and `corner_normals` / `normals_domain` | `finish()` uses `set_sharp_from_angle` |
| Shading operators | `object.shade_smooth(keep_sharp_edges)`, `shade_smooth_by_angle(angle, keep_sharp_edges)`, `shade_auto_smooth(use_auto_smooth, angle)`. The last one adds a "Smooth by Angle" geometry-nodes modifier | Avoided in scripts; data-level calls work headless |
| Edge data | `MeshEdge` has only `use_seam` and `use_edge_sharp`. Bevel weight and crease are the attributes `bevel_weight_edge` and `crease_edge` | Documented for weight-limited bevels |
| Bevel modifier | `limit_method` NONE/ANGLE/WEIGHT/VGROUP (default ANGLE, 30°); `miter_outer` MITER_SHARP/PATCH/ARC; `face_strength_mode` FSTR_*; `harden_normals` | ANGLE limit + MITER_ARC + clamp overlap |
| `bmesh.ops.bevel` | Different spellings from the modifier: SHARP/PATCH/ARC, NONE/NEW/AFFECTED/ALL; `affect` defaults to VERTICES | Pitfall written into the reference |
| Weighted Normal | `mode` FACE_AREA / CORNER_ANGLE / FACE_AREA_WITH_ANGLE, `keep_sharp`, `weight` 50 | Used after the bevel |
| Boolean | Solvers FLOAT / EXACT / MANIFOLD (EXACT is the default); `use_self`, `use_hole_tolerant`, `material_mode` | EXACT used for cuts and unions |
| Applying modifiers | `bpy.data.meshes.new_from_object(evaluated, preserve_all_data_layers=True, depsgraph=dg)` | `apply_modifiers()` needs no context, so it works headless |

## Failure modes found while building the example

- **A bevel over boolean-cut geometry** clamps some widths to zero and leaves zero-area faces.
  The pistol slide had 168 and the pommel 34. `check_mesh.py` fails them.
  Fix: `bmesh.ops.dissolve_degenerate` after the bevel.
- **The glTF exporter triangulates n-gons with holes** (after booleans) and can leave open
  edges: the wrench and pistol had 3 each. Fix: triangulate n-gons in Blender before export.
- **`apply_modifiers` replaces `ob.data`.** A mesh reference taken before it points at a removed
  mesh (`ReferenceError: StructRNA of type Mesh has been removed`).
- **Revolve handles; do not extrude them.** An extruded handle with a big bevel still reads
  as a box. A lathe squashed to an oval reads as a real handle.
- **Rotate a slot around the jaw centre, not around the slot's own centre**, or the wrench jaw
  ends up off-centre.

All of this is now in `scripts/blender/hardsurface.py` (`cleanup()` runs inside `finish()`).

## Results

| Prop | Tris | check_mesh |
|------|------|-----------|
| Knife | 1,408 | PASS |
| Claw hammer | 580 | PASS |
| Wrench | 776 | PASS |
| Pistol | 2,954 | PASS |
| Lineup (all four) | 5,718 | PASS |

## Still open

- Held-prop attach offsets (right hand, bone 57005) are computed but not tested in game.
- Add-on melee weapons now work up to the resource: `fivem_addon_weapon.py` fills a user-supplied
  template set ("FiveM-AddonWeaponTemplates": meta files only, with placeholders, no models and
  no licence, so it is not vendored). The weapon pose (grip origin, +X forward, working side -Z)
  is a convention not yet checked against the game's `w_me_*` models, which sit in encrypted
  RPFs. Test in game, or read one with CodeWalker + Sollumz. See `references/fivem-weapons.md`.
- Guns need a skeleton (`gun_root`, `gun_gripr`, muzzle, `WAPClip`): not covered.
- Sollumz export of the example was not run. It should work like any other prop.
- An image-driven version (trace the outline from a side-view PNG with the inflate script's
  contour code and feed it to `profile_prism`) would join the two routes. Not built yet.
