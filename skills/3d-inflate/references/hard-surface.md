# Hard Surface: Weapons and Tools

Weapons, tools and other machined props (knife, hammer, wrench, crowbar, pistol, rifle, axe,
flashlight, phone, radio) need a different route from soft or organic props. Inflate gives them
puffy, rounded edges, and plain boxes and cylinders make them look like toys. Build them from
side-view outlines and give every edge a small chamfer.

Helpers: `scripts/blender/hardsurface.py`. Worked example: `examples/hand_tools/`, with a knife,
a claw hammer, a combination wrench and a generic pistol. All four pass `check_mesh.py`.

## Why weapons and tools looked bad

| Symptom | Cause | Fix |
|---------|-------|-----|
| Toy-like, blocky | Built from boxes and cylinders, not from the silhouette | Trace the side view and extrude it (`profile_prism`) |
| Razor-thin or "CG" edges | No chamfer, so edges never catch light | `finish(ob, bevel=...)` chamfers every edge sharper than 30° |
| Smudgy dark gradients on flat faces | Smooth shading with no sharp edges or custom normals | `finish` = smooth + `set_sharp_from_angle` + Weighted Normal |
| Faceted, flat-shaded look | Flat shading on curved parts | Smooth by angle (a 30-40° split) |
| Blade looks like a slab | Constant thickness | `blade()`: flat grind from the spine down to a thin edge |
| Holes and slots missing | Hard to model by hand | Boolean cutters (`boolean`), a little larger than the cut |
| Validator FAIL after bevel | A bevel over boolean cuts leaves zero-area faces | `finish` runs `cleanup` (dissolve degenerate + triangulate n-gons) |
| Open edges in the GLB | The glTF exporter triangulates holed n-gons badly | Triangulate n-gons before export (also in `cleanup`) |

## The recipe

1. **Reference and size.** Use a side-view picture and real dimensions in metres. Typical sizes:
   knife 0.25-0.32 m, claw hammer 0.33 m, wrench 0.15-0.25 m, pistol 0.18-0.21 m long,
   rifle 0.85-1.0 m, crowbar 0.6-0.9 m.
2. **Split into parts by material and function**: blade, guard, handle, pommel; slide, frame,
   grip, trigger, magazine and sights. Each part is its own object with its own material
   (see Separate Parts in `SKILL.md`).
3. **Pick a builder for each part.**

   | Builder | Use for |
   |---------|---------|
   | `profile_prism(name, pts, thickness)` | Most flat-sided parts: slide, frame, guard, wrench, hammer head, axe head. `thickness` may be a list, one value per point, for tapered parts |
   | `blade(name, pts, spine, edge_idx, grind)` | Knife, axe and sword edges. The flat grind is `grind` m wide, and the points in `edge_idx` thin to `edge` |
   | `lathe(name, [(r, z), ...], segs, matrix=...)` | Round parts: handles, barrels, bolts, hammer faces, torches. Squash with `Matrix.Diagonal((1, 0.72, 1, 1))` for an oval grip |
   | `sweep(name, path, radius)` | Bent rods: crowbar, wire handles, triggers, trigger guards on rifles, pipes |
   | `box(name, size, loc, rot=)` | Sights, rails, plates, and boolean cutters |
   | `circle_pts`, `rounded_rect_pts` | Outlines for rings, bosses, hex holes (n=6) and rounded plates |

4. **Cut** holes, slots, serrations, ports and bores with `boolean(target, cutter)` (EXACT solver).
   Make each cutter overshoot the surface: faces that lie exactly on each other give bad results.
   Join many small cutters into one with `join()` and run a single boolean.
5. **Finish** each part with `finish(ob, bevel, segments, angle)`:
   - metal parts: `bevel=0.001-0.002`, `segments=1-2`
   - rounded grips and handles: `bevel=0.003-0.008`, `segments=2-3`, `angle=20`
   - blades: `bevel=0.0004`, `angle=35`, a tiny chamfer that keeps the grind lines crisp
   - lathe parts are already round, so use `bevel=0`
6. **Texture** with `palette_atlas(objs, {material: "rrggbb"}, png)`: one small swatch texture and
   one material, the same as the brewing station.
7. **Orient and place**: see "Origin and held props" below.
8. **Check**: `check_mesh.py` on every GLB, and the 360° turntable. A tool lying flat triggers the
   renderer's "may be flat" warning. That is expected; check the side views anyway.

## Origin and held props (FiveM)

- A **world prop** (spawned on a table or the floor) lies flat, with its origin at the bottom
  centre, like any other prop. The example lays each tool on its side with
  `Matrix.Rotation(pi/2, 4, "X")`.
- A **prop held in the hand** is attached to the ped's hand bone in Lua with
  `AttachEntityToEntity(prop, ped, GetPedBoneIndex(ped, 57005), x, y, z, rx, ry, rz, ...)`
  (57005 = right hand). The example prints each tool's grip point in the exported file's
  coordinates. Use it as the starting offset, then tune the rotation in game; it is not
  verified in game yet.
- An **add-on weapon** (a `WEAPON_*` the player equips) uses a third pose: origin at the grip,
  +X forward, working side towards -Z. Steps and metas are in `fivem-weapons.md`. Melee works;
  guns need a skeleton (`gun_root`, muzzle), which is not covered yet. Say so if asked.

## Blender API facts (checked in Blender 5.3)

The docs site (docs.blender.org/api/current) refuses automated fetches, so these were read from
the installed Blender with `bl_rna` and `__doc__`. To check another version, run the same lookup:
`[i.identifier for i in bpy.types.BevelModifier.bl_rna.properties["miter_outer"].enum_items]`.

- **Auto Smooth is gone** (since 4.1). `mesh.use_auto_smooth` and `calc_normals_split()` no
  longer exist. Instead:
  - set smooth shading with `me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))`
  - mark sharp edges with `me.set_sharp_from_angle(angle=radians(30))`, which writes the
    boolean edge attribute `sharp_edge`
  - operators: `bpy.ops.object.shade_smooth_by_angle(angle, keep_sharp_edges)` and
    `shade_auto_smooth(use_auto_smooth, angle)`, which adds a "Smooth by Angle" geometry-nodes
    modifier (apply it before export, or set the sharp edges directly as above)
  - read normals with `me.corner_normals` and `me.normals_domain` (`POINT`, `FACE` or `CORNER`);
    write custom normals with `me.normals_split_custom_set(normals)`
- **Edge data are attributes.** `MeshEdge` only has `use_seam` and `use_edge_sharp`. Bevel
  weight is the float edge attribute `bevel_weight_edge`, crease is `crease_edge`. Create one
  with `me.attributes.new("bevel_weight_edge", "FLOAT", "EDGE")`, then use
  `limit_method="WEIGHT"` on the Bevel modifier.
- **Bevel modifier**: `width`, `segments`, `affect` (`VERTICES`/`EDGES`), `limit_method`
  (`NONE`/`ANGLE`/`WEIGHT`/`VGROUP`, default `ANGLE`), `angle_limit` (default 30°),
  `offset_type` (`OFFSET`/`WIDTH`/`DEPTH`/`PERCENT`/`ABSOLUTE`), `profile_type`
  (`SUPERELLIPSE`/`CUSTOM`), `profile` (0.5 = round), `miter_outer`
  (`MITER_SHARP`/`MITER_PATCH`/`MITER_ARC`), `miter_inner`, `harden_normals`,
  `face_strength_mode` (`FSTR_NONE`/`FSTR_NEW`/`FSTR_AFFECTED`/`FSTR_ALL`),
  `use_clamp_overlap`, `loop_slide`, `mark_sharp`, `mark_seam`.
- **`bmesh.ops.bevel` uses different enum spellings** from the modifier: `offset_type='OFFSET'`,
  `profile_type='SUPERELLIPSE'`, `affect='VERTICES'|'EDGES'`, `miter_outer='SHARP'|'PATCH'|'ARC'`,
  `face_strength_mode='NONE'|'NEW'|'AFFECTED'|'ALL'`. Its `affect` defaults to `VERTICES`, so
  pass `affect='EDGES'`. A wrong value raises an error that lists the valid ones.
- **Weighted Normal modifier**: `mode` (`FACE_AREA`/`CORNER_ANGLE`/`FACE_AREA_WITH_ANGLE`),
  `weight` (1-100, default 50), `thresh`, `keep_sharp`, `use_face_influence`. It no longer
  needs Auto Smooth.
- **Boolean modifier**: `operation` (`INTERSECT`/`UNION`/`DIFFERENCE`), `solver`
  (`FLOAT`/`EXACT`/`MANIFOLD`, default `EXACT`), `operand_type` (`OBJECT`/`COLLECTION`),
  `use_self`, `use_hole_tolerant`, `material_mode` (`INDEX`/`TRANSFER`). `MANIFOLD` is fast but
  needs closed inputs. Assign `solver` inside try/except, because older versions lack it.
- **Other useful modifiers**: Solidify (`thickness`, `offset`, `use_even_offset`, `use_rim`,
  `nonmanifold_thickness_mode`); Mirror (`use_axis[3]`, `use_bisect_axis`, `use_clip`,
  `use_mirror_merge`, `merge_threshold`); Screw (`axis`, `steps`, `angle`, `screw_offset`,
  `use_merge_vertices`), for lathing in a modifier; Array (`count`, `relative_offset_displace`,
  `use_merge_vertices`), for serrations, rails and chains; Triangulate (`quad_method`,
  `ngon_method`, `keep_custom_normals`), so apply it **after** setting normals or keep the
  custom normals.
- **Curves** for rods and cables: `bevel_mode` (`ROUND`/`OBJECT`/`PROFILE`), `bevel_depth`,
  `bevel_resolution`, `extrude`, `fill_mode`, `use_fill_caps`, `taper_object`. Convert with
  `bpy.data.meshes.new_from_object(ob.evaluated_get(depsgraph))`.
- **Useful bmesh.ops**: `inset_region` / `inset_individual` (`thickness`, `depth`,
  `use_even_offset`), `extrude_face_region`, `bridge_loops`, `spin`, `bisect_plane`
  (`clear_outer` / `clear_inner`, for cutting a symmetric half), `symmetrize`
  (`direction='-X'`), `triangulate`, `dissolve_degenerate`, `dissolve_limit`,
  `remove_doubles`, `recalc_face_normals`, `convex_hull`, `grid_fill`.
- **Apply modifiers without `bpy.ops`**: `new_from_object(ob.evaluated_get(dg),
  preserve_all_data_layers=True, depsgraph=dg)`, then swap `ob.data`. This works headless, needs
  no selection or context, and keeps custom normals. It replaces `ob.data`, so do not keep
  using the old mesh reference afterwards.

## Budgets seen in the example

| Prop | Triangles | Notes |
|------|-----------|-------|
| Combination wrench | 776 | 4 booleans, one part |
| Claw hammer | 580 | 2 lathes + 2 prisms |
| Knife | 1,408 | Grip has a 3-segment round bevel; use 2 to save about 300 |
| Pistol | 2,954 | Serrations and booleans are most of it; drop them for a background prop |

Spend triangles on the silhouette and on the edges you see up close (the slide top, the blade
edge). Do not spend them on hidden faces.
