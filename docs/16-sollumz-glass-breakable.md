# 16 — Sollumz: breakable and unbreakable glass

> Notes for GTA V / FiveM glass built with the **Sollumz** Blender add-on (installed version **2.9.1**). Extends
> [11](11-sollumz-emissive-and-collision.md), which uses the same path abbreviations (`<SZ>`, `<SZIO>`).
>
> **Sources.** Claims marked with `file:N` come from the installed Sollumz source code or its bundled `szio`
> `Shaders.xml`. Claims about how the game behaves come from general GTA V modding knowledge and are marked
> **UNVERIFIED** until tested in game.

---

## The short version

| Want | File type | Shader | Collision material |
|---|---|---|---|
| Glass that never breaks | Drawable `.ydr` (or any non-window part of a `.yft`) | `glass`, `glass_pv`, `glass_env`, `glass_spec`, `glass_reflect`... | `GLASS_BULLETPROOF` or `GLASS_OPAQUE` |
| Glass that shatters | Fragment `.yft`, with a bone flagged **Breakable Glass** | `glass_breakable` | `GLASS_SHOOT_THROUGH` (**UNVERIFIED** which one the game expects) |
| Vehicle windows | Vehicle `.yft` | `vehicle_vehglass` (outside), `vehicle_vehglass_inner` | handled by the vehicle's window bones (**UNVERIFIED**) |

A `.ydr` has no fragment physics, so glass in it cannot shatter, whatever shader it uses.

## Glass shaders available

From `<SZIO>\gta5\Shaders.xml`: `glass`, `glass_breakable`, `glass_displacement`, `glass_emissive`,
`glass_emissivenight`, `glass_env`, `glass_normal_spec_reflect`, `glass_pv`, `glass_pv_env`, `glass_reflect`,
`glass_spec`, `vehicle_vehglass`, `vehicle_vehglass_inner`.

There is no `glass_breakable_screendoor` in this Sollumz version.

## Glass collision materials

From `<SZ>\ybn\collision_materials.py:139-141`:

- `GLASS_SHOOT_THROUGH` ("Glass Shoot Through")
- `GLASS_BULLETPROOF` ("Glass Bulletproof")
- `GLASS_OPAQUE` ("Glass Opaque")

The bound also has a separate `GLASS` flag (`<SZ>\ybn\properties.py:280`).

## Breakable glass: how Sollumz builds a glass window

### Where the setting is

On the fragment's armature, select the window's bone. The bone's fragment **group properties** have a
**Breakable Glass** checkbox and a glass type dropdown (`<SZ>\yft\ui.py:465-468`). The checkbox is the
`USE_GLASS_WINDOW` group flag (`<SZ>\yft\properties.py:77`).

Glass types (`<SZ>\yft\properties.py:61-65`):

| Type | Index |
|---|---|
| `Pane` | 0 |
| `Security` | 1 |
| `Pane_Weak` | 2 |

How each type looks and breaks in game: **UNVERIFIED**.

### What the bone needs under it

On export Sollumz looks among the fragment's children for objects parented to that bone
(`<SZ>\yft\yftexport.py:1461-1486`):

- one **drawable model** (the visible glass mesh), and
- one **bound** (the collision).

If either is missing, the window is skipped with the warning "missing the mesh and/or collision"
(`yftexport.py:1360`).

### Mesh rules (checked on export)

From `create_frag_glass_window` (`<SZ>\yft\yftexport.py:1353`):

1. The mesh must be **exactly 2 separate planes**: the front and back faces of the pane. Fewer than 2 and the
   window is skipped.
2. Each plane must be **exactly 2 triangles** (one quad).
3. The two planes must be **parallel**. The distance between their centres becomes the glass thickness.
4. The mesh needs a **UV map**. The UV layout is used to find the pane's corners (the vertex at the UV minimum,
   the one to its right, the one below it), so lay the UVs out as an upright rectangle.
5. The mesh needs a **material**, otherwise the warning "mesh is missing a material" (`yftexport.py:1430`).
   Use `glass_breakable` for that material (**UNVERIFIED** whether the game accepts other shaders here).

So a breakable window is a thin box with no side faces: two quads facing away from each other, a few
millimetres apart.

### Recipe

1. Build the fragment as usual (armature + drawable + bounds), see [07](07-fivem-redm-pipeline.md).
2. Add a bone for the window.
3. Model the pane as 2 parallel quads, UV them as a rectangle, give them a `glass_breakable` material.
4. Add a collision bound for the pane with a glass material.
5. Parent both the mesh and the bound to the window bone.
6. On the bone, tick **Breakable Glass** and pick `Pane`, `Security` or `Pane_Weak`.
7. Export as `.yft` and read the export log for the glass window warnings above.

## Unbreakable glass: recipe

1. Model the glass as any mesh (it can be thicker than a pane).
2. Use one of the non-breakable glass shaders. Transparency comes from the diffuse texture's alpha.
3. Give its collision `GLASS_BULLETPROOF` (see-through) or `GLASS_OPAQUE`.
4. Export as `.ydr`, or keep it in a `.yft` on a bone without the Breakable Glass flag.

## Common mistakes

- Exporting as `.ydr` and expecting the glass to break.
- Window mesh with side faces, extra edge loops or a subdivided quad: it is no longer 2 planes of 2 triangles.
- Mesh and bound not parented to the same bone.
- Glass shader with no alpha in the texture, so the glass renders solid.
- Flipped normals on one of the planes.

## Open questions (test in game)

- Which collision material the game expects for breakable windows.
- What the visible difference is between `Pane`, `Security` and `Pane_Weak`.
- Whether a non-`glass_breakable` shader works on a glass window.
