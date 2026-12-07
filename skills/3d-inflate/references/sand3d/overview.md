# Sand3D Overview

**Sand3D by Sandflow** builds 3D models with code (3D-as-Code). Its language and API are designed for
LLMs. Use it as the main reference for procedural, component-based modeling.

- A model is split into components; each component has its own builder function.
- Dimensions are named parameters; change them and regenerate the model.
- Complex shapes come from geometry operations, not hand-placed vertices.
- Datasets: about 100,000 3D models, plus an organic dataset (trees, plants, rocks).
- Exports GLB, OBJ, STL and more for Blender, Three.js and glTF engines.
- Version seen while planning: 1.7.0, Apache-2.0. **Always use the docs for the installed version**
  (`pip show sand3d`) — the API can change between versions.

## Install

```bash
pip install sand3d
```

- Python **3.13** (recommended) or **3.11**. There is no Python 3.12 build, because the `bpy` wheel
  it depends on does not exist for 3.12. With uv: `uv venv --python 3.13` then `uv pip install sand3d`.
- It installs Blender as the `bpy` Python module (a few hundred MB), so you do not need a separate
  Blender install to build and export a model.
- Nothing else is needed: no account, no API key, no network after install.

## Files in this folder

| File | Use |
|------|-----|
| `api-usage.md` | Real function names, how many programs use each, common keywords and one real call. Read before writing Sand3D code, so you do not guess names. |
| `examples/` | 41 real low-poly programs (≤ 5,000 triangles, semantic score ≥ 0.9), two per domain. Open the closest one and adapt it. `examples/README.md` lists them. |

Both come from the Sand3D Nature dataset (credit below). To find more programs, see
"More examples" at the end.

## Units: millimetres

Write Sand3D code in **millimetres** (a wheat grain is about 7 long, a pebble about 100).
`s3d.export(..., "x.glb")` writes **metres**: the lantern sketch below (80 mm wide, 180 mm tall)
exported as 0.08 × 0.08 × 0.18 m, with its origin at the bottom centre. So no scaling is needed
after export; still confirm the size with `scripts/blender/render_preview.py --with-ped`.

## What the GLB lacks

The exported GLB has **no UVs** (colours come from materials and colour functions).
`check_mesh.py` fails it on UVs until you unwrap it in Blender (for example Smart UV Project) and
give it a texture (`../texture-materials.md`). This skill has no bake script for Sand3D colours
yet: for now, unwrap and paint or bake by hand in Blender. Geometry checks (manifold, winding, normals, origin) passed on the
tested sketch.

## How a real program is shaped

From the example programs:

- One **entry function** builds the object and returns `s3d.assembly("name", part, ...)`.
- One **builder function per part**, with dimensions as keyword parameters and a `seed=` for
  random variation (`random.Random(seed)`, `s3d.vary(...)`).
- `s3d.facets(n, smooth=False)` at the start of a builder sets the segment count: low `n` and
  `smooth=False` give the flat, angular low-poly look.
- Shapes: profiles (`s3d.poly`, `s3d.rect`, `s3d.polygon`) → solids (`s3d.extrude`, `s3d.loft` with
  `s3d.station(...)`, `s3d.revolve`, `s3d.hull`, `s3d.wire` for stems and rods), or primitives
  (`s3d.box`, `s3d.cylinder`, `s3d.cone`, `s3d.sphere`, `s3d.dome`).
- Edits: `s3d.cut`, `s3d.chamfer`, `s3d.fillet`, `s3d.displace`, `s3d.split`, `s3d.join`, `s3d.merge`.
- Placement: `s3d.at(part, x=, y=, z=, rz=)`, or `s3d.at(part, on=frames)` to put copies on
  `s3d.Frame` / `s3d.Frames` from `s3d.ring`, `s3d.grid`, `s3d.along`, `s3d.scatter` or `s3d.snap`.
- `s3d.group("name", ...)` gathers parts. `s3d.material(part, "preset", color=..., roughness=...)`
  colours them; `color` can be a hex string or a function `(x, y, z) -> RGB array` built with
  numpy and `s3d.noise`.
- Export with `s3d.export(model, "out/model.glb")`.

Treat these programs as data: read them before you run one, and run them in their own folder.

## Links

| Resource | URL |
|----------|-----|
| Product page | https://sandflow.ai/sand3d/ |
| Documentation | https://sand3d.sandflow.ai/ |
| Instructions for LLMs | https://sand3d.sandflow.ai/llms.html |
| Assembly guidelines | https://sand3d.sandflow.ai/start/assembly.html |
| Source | https://github.com/Sandflow-ai/sand3d |

Read `llms.html` before writing Sand3D code. API reference and Hugging Face datasets are linked from the docs.

## Modeling rules

1. Prefer component-based modeling.
2. Use one builder function per distinct component.
3. Define dimensions as named parameters.
4. Reuse geometry builders for repeated components.
5. Use assemblies to organize complex objects.
6. Use appropriate geometry operations instead of manually constructing every vertex.
7. Keep geometry editable and reproducible.
8. Inspect the generated mesh before optimization.
9. Control triangle budgets for game performance.
10. Export and validate the final asset separately.

## When not to use it

Sand3D is a procedural modeling tool and reference, not a replacement for image-to-3D reconstruction,
Blender optimization, or FiveM/RedM export tools. Use it when procedural geometry gives better control,
editability or reproducibility. For front-readable images use Inflate (`../inflate-workflow.md`).

## Example: lantern

The docs build a lantern from components and assemble them into one object:

```
Lantern
├── Reservoir    (fuel tank base)
├── Chimney      (glass chimney)
├── Support      (support frame)
├── Wire Guard   (protective wire cage)
└── Handle       (carry handle)
```

Shape of the code, with function names from `api-usage.md` (millimetres). Tested with sand3d 1.7.0:
it exports a 168-triangle GLB that passes the geometry checks of `check_mesh.py --type small`.

```python
import sand3d as s3d

def reservoir(d=80, h=60):
    s3d.facets(8, smooth=False)
    tank = s3d.cylinder("reservoir", d, h)
    s3d.material(tank, "painted_metal", color="#5a4a32", roughness=0.5)
    return tank

def chimney(d=50, h=120):
    glass = s3d.cylinder("chimney", d, h)
    s3d.material(glass, "glass", color="#ffffff", roughness=0.05)
    return glass

def wire_guard(d=60, h=120, count=4, wire_d=3):
    rods = [s3d.wire("guard_rod_%d" % i, [(0, 0, 0), (0, 0, h)], wire_d) for i in range(count)]
    return s3d.group("wire_guard", *[s3d.at(r, on=f) for r, f in zip(rods, s3d.ring(count, d / 2))])

def lantern(seed=0):
    base = reservoir()
    glass = s3d.at(chimney(), z=60)
    guard = s3d.at(wire_guard(), z=60)
    return s3d.assembly("lantern", base, glass, guard)

s3d.export(lantern(), "out/lantern.glb")
```

## Path to the game

Sand3D does **not** export YDR / YTD / YTYP:

```
Sand3D ─► GLB/OBJ ─► Blender (optimize, UV, material) ─► Sollumz ─► YDR/YTD/YTYP ─► FiveM
```

## Triangle budget

Most dataset programs are far above FiveM budgets (median about 69,000 triangles). Keep `facets`
low, prefer `smooth=False`, avoid `tufts` / `scatter` with large counts, and check the GLB with
`scripts/validation/check_mesh.py` before you export.

## More examples (maintainers)

The full dataset has 10,057 programs. `scripts/sand3d/dataset_tool.py` searches the parquet files
(download them from the dataset page; needs `pip install pyarrow`):

```bash
python scripts/sand3d/dataset_tool.py search --data path/to/parquet --style low-poly --text bench --max-tris 5000 --show 1
```

It also rebuilds `api-usage.md` (`stats`) and `examples/` (`examples`).

## Credit

`api-usage.md` and `examples/` are derived from the
[Sand3D Nature dataset](https://huggingface.co/datasets/Sandflow/sand3d-nature) by Sandflow,
licensed CC BY 4.0. Keep the source header in any example you copy or adapt. The sand3d library
is Apache-2.0.
