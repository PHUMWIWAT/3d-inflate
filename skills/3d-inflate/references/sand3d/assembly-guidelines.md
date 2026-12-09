# Sand3D Assembly Guidelines and LLM Workflow

How to write a Sand3D program the way the official docs ask, summarised for this skill (sand3d 1.7.0).
Sources: [Instructions for LLMs](https://sand3d.sandflow.ai/llms.html) and
[Assembly guidelines](https://sand3d.sandflow.ai/start/assembly.html). Real names and defaults:
`api-reference.md`. A worked program that follows every rule here: `examples/sand3d_lantern/` in the
repository.

## Workflow for an agent

1. Write down the object: overall size and units, required parts, which parts move, materials, style
   (low-poly → `facets(n, smooth=False)`), a `seed`, and a triangle ceiling for FiveM.
2. Open the closest program in `examples/` (`examples/README.md` says which folder) and `api-usage.md`
   for real keywords. The official docs also keep task guides (water, fire and smoke, trees and
   vegetation, terrain, organic forms, colour and weathering, glass, resolution) at
   https://sand3d.sandflow.ai/: load only the one the task needs.
3. Write the program (rules below). The builder returns the object **at rest**.
4. Run it, then inspect the result: `render_preview.py` turntable plus `check_mesh.py`. Fix concrete
   failures (a floating part, a gap, a wrong size), not the look in general.
5. Continue with `workflows/prop-generation.md` (palette texture, Sollumz export).

## Program layout

```python
import sys
import sand3d as s3d

def part_a(w=40, h=20):          # one builder per distinct part, at its own origin
    ...
    return solid

def thing(seed=0):               # head: named after the object, builds no geometry
    s3d.facets(10, smooth=False)
    return s3d.assembly("thing", part_a(), s3d.at(part_b(), z=20), top=s3d.Frame((0, 0, 40)))

if __name__ == "__main__":       # module level: imports and defs only
    s3d.empty_scene()
    s3d.export(thing(), sys.argv[1])
```

## The eight rules

1. **Head function.** It is named after the object, calls the part builders, places them and returns
   `s3d.assembly(...)`. It builds no geometry. Optional details hang off it with
   `s3d.attach(handle, "name", *children)`: deleting that call removes only the detail.
2. **One function per distinct part.** Build it about its own origin, put the differences in
   parameters, and return one object. Use one builder for matching parts (mirrored or repeated).
   - `join` = fused for good, keeps the **first** object's material.
   - `group` = separate parts that move together, each keeps its own mesh and material.
   - `joint` in the head = parts that move relative to each other.
   - `assembly(name, *children, **anchors)` publishes anchors (`top=Frame(...)` etc.) on the top group.
   - For this skill: prefer `group`. One named mesh per part is the Separate Parts rule of `SKILL.md`.
3. **Name each dimension once.** Main sizes are keyword arguments; derived values are expressions of
   them. Aim for at most about 15 numeric literals per part (0, 0.5, 1, 2 and common angles do not
   count). No special-case branches such as `if w == 28`.
4. **Place each part once, in its parent's frame.** The head uses `at()` for top-level parts; part
   builders place their own children. When the relationship is contact, use a face, `bbox(ob, "+Z")`
   or `local(ob, x, y, z)` frame, not a number measured from a render.
5. **Repeat with frames, mirror with a copy.** `grid`, `ring`, `along` give frames; pass them to
   `at(part, on=frames)` to get one copy per frame. `ring` frames have X pointing outward, so draw a
   repeated part with "outward" along +X. Mirror with `transform(copy(ob), mirror="x")`. Never build a
   ring with `sin`/`cos` in a placement loop.
6. **Use the verb for the shape.** `revolve` for turned bodies (profile X = radius, Y = height),
   `shell(ob, t, open="top")` for hollow solids, `hole(ob, d, on=frames)` for bores, `wire(name, path,
   d, fillet=)` for bent rods and tubes, `loft(name, station(...), ...)` for changing sections,
   `body(name, plan, top, bottom)` for long bodies drawn from views, `stroke(path, t)` for bands. No
   `bpy` / `bmesh` inside a Sand3D program.
7. **Materials once per visible part.** `material(ob, preset, color=...)` before the part is repeated
   (copies keep it). On a group it reaches every child without its own; the nearest call wins.
   Details: `materials.md`.
8. **Joints.** Keep parent frame, child and joint together in the head: read the pivot once as
   `f = local(parent, x, y, z)`, use it in both `at(child, on=f)` and `joint(name, child, f, ...)`.
   Check the axis sign with the right-hand rule. Builders return mechanisms at rest; `pose()` is for
   demos only. For FiveM, the moving part becomes its own bone (`../rigging-animation.md`).

## Natural forms (plants, rocks, terrain)

- One seed per part, derived from the root seed (`seed + 1`, `seed * 100 + k`). Two `vary()` calls
  with the same seed repeat the same values.
- Shape the outline first (proportions, bend, taper), then add fine detail with another seed.
- Grow organs from their base: `along(path, count=, spin=)` points Z along the path; build each organ
  at its origin along +Z. Attach with `snap(targets, points)` or the last frame of `along`, not with
  measured offsets.
- `facets(n, smooth=False)` also sets the resolution of `field`, `displace` and `blend` surfaces.
  Low poly means few faces, not dense geometry with noise on it. Raise `n` only if a branch or hole
  disappears. The face budget is a ceiling, not a target.
- 41 low-poly nature programs: `examples/nature/`.

## Mistakes the docs warn about

Joining parts that should stay grouped (their materials are lost); offsets measured from renders;
rings built with trigonometry; magic numbers; translations added after rotations; world-space points
inside a part; poses inside builders; wrong joint axis sign; one seed reused for two random calls;
placing the same part twice.

## Found while building the lantern example

- Two revolved parts that meet with the **same radius at the same height** share edges after the
  weld, and `check_mesh.py` reports them as non-manifold. Make one of them a few millimetres smaller.
- `at(part, on=ring(...))` copies share one mesh. `sand3d_prepare.py` gives each copy its own mesh.
- A rod that should touch another part (a handle end on a brim, a post under a cap) must reach it in
  the numbers: derive both positions from the same parameter.
