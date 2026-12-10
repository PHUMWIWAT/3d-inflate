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
| `assembly-guidelines.md` | How to lay out a program (the official eight rules) and the agent workflow. |
| `api-reference.md` | Every call of sand3d 1.7.0 with its signature, generated from the package. |
| `materials.md` | Material presets, colour functions, lights, and what reaches FiveM. |
| `api-usage.md` | Real function names, how many programs use each, common keywords and one real call. Read before writing Sand3D code, so you do not guess names. |
| `examples/` | 117 real programs in four folders: `nature/` (41 low-poly plants, rocks, terrain), `objaverse/` (29 everyday props), `articraft/` (35 props with moving parts), `cad/` (12 precise mechanical parts). Open the closest one and adapt it. `examples/README.md` says which folder fits. |

Both come from the four Sand3D datasets (credit below). To find more programs, see
"More examples" at the end.

## Units: millimetres

Write Sand3D code in **millimetres** (a wheat grain is about 7 long, a pebble about 100).
`s3d.export(..., "x.glb")` writes **metres**: the lantern sketch below (80 mm wide, 180 mm tall)
exported as 0.08 × 0.08 × 0.18 m, with its origin at the bottom centre. So no scaling is needed
after export; still confirm the size with `scripts/blender/render_preview.py --with-ped`.

## What the GLB lacks

The exported GLB has **no UVs and no texture** (colours come from materials and colour functions),
so the FiveM exporter would write it untextured. Run `scripts/blender/sand3d_prepare.py`: it welds
each part, bakes every face colour into one palette PNG with UVs, and keeps glowing materials apart
for `--emissive auto`. Steps: `../../workflows/prop-generation.md`.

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
7. Keep geometry editable and reproducible, with each part its own entry in `s3d.group` /
   `s3d.assembly` (see Separate Parts in `SKILL.md`).
8. Inspect the generated mesh before optimization.
9. Keep triangle counts sensible for the look and the server; there is no fixed per-type budget.
10. Export and validate the final asset separately.

## When not to use it

Sand3D is a procedural modeling tool and reference, not a replacement for image-to-3D reconstruction,
Blender optimization, or FiveM/RedM export tools. Use it when procedural geometry gives better control,
editability or reproducibility; do not force it onto every task. For front-readable images use
Inflate (`../inflate-workflow.md`).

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

A short sketch of the shape (millimetres). The full, tested version with all five components,
palette texture, glow and FiveM export is `examples/sand3d_lantern/` in the repository
(1,216 triangles, `check_mesh.py` PASS, Sollumz `RESULT: OK`).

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

## Moving parts (Articraft)

Articraft programs make parts move with `s3d.joint(name, child, frame, kind=..., axis=..., range=...)`
(`revolute` in degrees, `prismatic` in millimetres, `continuous` for free spin), placed on a frame
from `s3d.local(part, x, y, z)`. For FiveM, keep each moving part as its own object and put its
origin on that frame: a door on its hinge, a drawer at its slide start. Animate it with the rigging
route (`../rigging-animation.md`) or move it from a script in game.

## More examples (maintainers)

| Dataset | Programs | Written under |
|---------|---------:|---------------|
| [Nature](https://huggingface.co/datasets/Sandflow/sand3d-nature) | 10,057 | sand3d 1.7.0 |
| [Objaverse](https://huggingface.co/datasets/Sandflow/sand3d-objaverse) | 66,887 | sand3d 1.5.0 |
| [CAD](https://huggingface.co/datasets/Sandflow/sand3d-cad) | 24,495 | sand3d 1.5.0 |
| [Articraft](https://huggingface.co/datasets/Sandflow/sand3d-articraft) | 9,209 (9,139 articulated) | sand3d 1.5.0 |

`scripts/sand3d/dataset_tool.py` searches the parquet files (download the `data/<name>/` folder of
a dataset into a folder named after it, e.g. `docs/parquet/articraft/`; needs `pip install pyarrow`):

```bash
python scripts/sand3d/dataset_tool.py search --data docs/parquet/nature --style low-poly --text bench --max-tris 5000 --show 1
python scripts/sand3d/dataset_tool.py search --data docs/parquet/articraft --articulated --text door --max-chars 3000 --show 1
python scripts/sand3d/dataset_tool.py search --data docs/parquet/objaverse --family "weapon or armour" --min-fscore 0.95 --show 1
```

Only Nature has `--style`, `--domain`, `--max-tris` and `--min-score`. The others are filtered with
`--family`, `--source`, `--min-fscore` (how closely the program matches its source object),
`--articulated` / `--rigid` and `--min-chars` / `--max-chars`.

It also rebuilds `api-usage.md` (`stats`, with `--data` once per dataset) and `examples/<dataset>/`
(`examples`). The commands used are in each `examples/<dataset>/README.md`.

## Credit

`api-usage.md` and `examples/` are derived from the Sand3D datasets by Sandflow
([Nature](https://huggingface.co/datasets/Sandflow/sand3d-nature),
[Objaverse](https://huggingface.co/datasets/Sandflow/sand3d-objaverse),
[CAD](https://huggingface.co/datasets/Sandflow/sand3d-cad),
[Articraft](https://huggingface.co/datasets/Sandflow/sand3d-articraft)), licensed CC BY 4.0.
Objaverse, CAD and Articraft programs adapt third-party objects: their own licence and attribution
also apply, and each example's header carries them. Keep the header in any example you copy or
adapt. The sand3d library is Apache-2.0.
