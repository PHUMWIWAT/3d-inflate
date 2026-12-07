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

Shape of the code (pseudo-code — take real names from `llms.html` and the API reference):

```python
PARAMS = dict(
    base_radius=0.08, base_height=0.06,
    chimney_radius=0.05, chimney_height=0.12,
    handle_radius=0.07, wire_count=4,
)

def build_reservoir(p): ...   # cylinder
def build_chimney(p): ...     # revolved profile
def build_support(p): ...     # rods around the chimney
def build_wire_guard(p): ...  # wire_count wires from one reused builder
def build_handle(p): ...      # half torus

def build_lantern(p=PARAMS):
    return assemble([build_reservoir(p), build_chimney(p), build_support(p),
                     build_wire_guard(p), build_handle(p)])

export(build_lantern(), "out/lantern.glb")
```

## Path to the game

Sand3D does **not** export YDR / YTD / YTYP:

```
Sand3D ─► GLB/OBJ ─► Blender (optimize, UV, material) ─► Sollumz ─► YDR/YTD/YTYP ─► FiveM
```

## Planned files (Phase 4)

`llm-integration.md`, `api-reference.md`, `assembly-guidelines.md`, `geometry-operations.md`,
`materials.md`, `organic-modeling.md`, `mesh-resolution.md`, `export-workflow.md`, `dataset-examples.md` —
to be written from the installed version's docs.
