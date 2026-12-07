# 05 — Sand3D: Procedural Modeling Reference

> **Agent version:** the skill reads `references/sand3d/overview.md`. This doc is the design record; update the reference when the rules change.

> The user asked: "Can https://sandflow.ai/sand3d/ be used as an example for the skill? Put it right in the skill."
> Conclusion from the chat: **yes, and it fits very well** as a main reference for the skill, especially for
> procedural modeling with Python.

## What is Sand3D?

**Sand3D by Sandflow** — a system for building 3D models with code (**3D-as-Code**).

From the website (as summarized in the chat):

- Builds 3D models with **code**
- Language and API designed to be **easy for LLMs to use**
- Splits a model into **sub-components**, each with **its own function**
- **Dimensions and parameters** of each part can be set
- Change values and **regenerate the model**
- A **dataset of about 100,000 3D models**
- An **organic dataset** for trees, plants and rocks
- **Exports meshes** for Blender, Three.js and glTF engines (GLB, OBJ, STL and others)
- Version in the docs checked during planning: **Sand3D 1.7.0**, license **Apache-2.0**

### Example concept: a lantern

The website's example builds a lantern from components, then assembles them into one object:

```
Lantern
├── Reservoir    (fuel tank base)
├── Chimney      (glass chimney)
├── Support      (support frame)
├── Wire Guard   (protective wire cage)
└── Handle       (carry handle)
```

**This is the approach we want our AI to follow** — think in components, one function per part, parameters, then assemble.

## Sand3D's role in the skill

**Role: Procedural 3D Modeling Reference**

- Learn how to write Python that builds geometry
- Split a model into components
- Use separate functions to build each part
- Use parameters to control dimensions
- Assemble the parts into one model
- Build complex shapes with geometry operations
- Guide the AI to write models that are **editable and reproducible**

## Official resources

| Resource | URL |
|----------|-----|
| Product page | https://sandflow.ai/sand3d/ |
| Documentation | https://sand3d.sandflow.ai/ |
| Instructions for LLMs | https://sand3d.sandflow.ai/llms.html |
| Assembly Guidelines | https://sand3d.sandflow.ai/start/assembly.html |
| API Reference | (in the docs site) |
| GitHub Source | https://github.com/Sandflow-ai/sand3d |
| Hugging Face Datasets | (linked from the docs) |

> Always use the API and Assembly Guidelines **for the same version as the installed library**
> (the API may change between versions — check `pip show sand3d` before citing the docs).

## Knowledge base to build in the skill

```text
references/
└── sand3d/
    ├── overview.md             # What Sand3D is, when to use / not use it
    ├── llm-integration.md      # Summary of llms.html — how LLMs should write Sand3D code
    ├── api-reference.md        # Commonly used API (for the installed version)
    ├── assembly-guidelines.md  # How to assemble components
    ├── geometry-operations.md  # boolean, sweep, revolve, extrude, loft, etc.
    ├── materials.md            # Assigning materials/colours
    ├── organic-modeling.md     # Trees, plants, rocks (organic dataset)
    ├── mesh-resolution.md      # Controlling resolution → poly budget
    ├── export-workflow.md      # Export GLB/OBJ → Blender → Sollumz
    └── dataset-examples.md     # Dataset examples to use as templates
```

## Rules to put in `SKILL.md` (from the chat — use as is)

```markdown
## Sand3D — Procedural Modeling Reference

Use Sand3D as a primary reference for LLM-driven
procedural 3D modeling.

Official documentation:
https://sand3d.sandflow.ai/

LLM guide:
https://sand3d.sandflow.ai/llms.html

Assembly guidelines:
https://sand3d.sandflow.ai/start/assembly.html

GitHub:
https://github.com/Sandflow-ai/sand3d

### Modeling Rules

1. Prefer component-based modeling.
2. Use one builder function per distinct component.
3. Define dimensions as named parameters.
4. Reuse geometry builders for repeated components.
5. Use assemblies to organize complex objects.
6. Use appropriate geometry operations instead
   of manually constructing every vertex.
7. Keep geometry editable and reproducible.
8. Inspect the generated mesh before optimization.
9. Control triangle budgets for game performance.
10. Export and validate the final asset separately.

### Important

Sand3D is a procedural modeling tool and reference,
not a replacement for image-to-3D reconstruction,
Blender optimization, or FiveM/RedM export tools.

Use Sand3D when procedural geometry provides
better control, editability, or reproducibility.

Do not force Sand3D onto every modeling task.
Select the appropriate modeling method based
on the input image and required object.
```

### What the rules mean

| # | Rule | Meaning |
|---|------|---------|
| 1 | Component-based | Think of the model as parts, not one lump |
| 2 | One builder per component | Each distinct part type gets its own function |
| 3 | Named parameters | Every size is a named variable, no magic numbers |
| 4 | Reuse builders | Repeated parts (4 table legs) call the same function |
| 5 | Assemblies | Use assemblies to structure complex objects |
| 6 | Geometry operations | Use extrude/revolve/boolean instead of placing vertices one by one |
| 7 | Editable & reproducible | Change parameters and regenerate with the same result |
| 8 | Inspect first | Look at the generated mesh before optimizing |
| 9 | Triangle budgets | Keep triangle counts suitable for games |
| 10 | Export & validate separately | Export and quality checks are separate steps |

> **Update (2026-12-07):** the skill now has a real API reference built from the 10,057 programs of the
> Sand3D Nature dataset (`docs/parquet/`, git-ignored), 41 curated low-poly example programs, and a
> lantern sketch tested with sand3d 1.7.0. See `skills/3d-inflate/references/sand3d/`. Facts found:
> Python 3.13 or 3.11 only, code in millimetres, GLB exported in metres, no UVs in the GLB.

> **Update (2026-12-07, later):** added the other three Sand3D datasets next to Nature:
> [Objaverse](https://huggingface.co/datasets/Sandflow/sand3d-objaverse) (66,887 everyday objects
> rebuilt from Sketchfab models), [CAD](https://huggingface.co/datasets/Sandflow/sand3d-cad) (24,495
> mechanical parts from Zero-To-CAD and CADFS) and
> [Articraft](https://huggingface.co/datasets/Sandflow/sand3d-articraft) (9,209 objects, almost all
> with `s3d.joint` moving parts). All are CC BY 4.0, but each row adapts a third-party object whose
> licence and attribution also apply, so every example header keeps them. These three sets have no
> prompt, style or triangle count, rank quality by `f_score`, and were written under sand3d 1.5.0.
> `api-usage.md` now covers all 110,648 programs with a per-dataset share column and a Joints
> section; examples moved to `examples/<dataset>/` (41 + 29 + 35 + 12). Parquet lives in
> `docs/parquet/<dataset>/` (git-ignored).

## Example code skeleton (concept — check against the installed version's real API)

```python
# pseudo-code showing the component-based Sand3D style
# real function/class names come from llms.html and the API Reference

PARAMS = dict(
    base_radius=0.08, base_height=0.06,
    chimney_radius=0.05, chimney_height=0.12,
    handle_radius=0.07, wire_count=4,
)

def build_reservoir(p): ...   # cylinder
def build_chimney(p): ...     # revolved profile (glass chimney)
def build_support(p): ...     # rods around the chimney
def build_wire_guard(p): ...  # wire_count wires — one reused builder
def build_handle(p): ...      # half torus

def build_lantern(p=PARAMS):
    return assemble([
        build_reservoir(p),
        build_chimney(p),
        build_support(p),
        build_wire_guard(p),
        build_handle(p),
    ])

export(build_lantern(), "out/lantern.glb")
```

## Note: Sand3D does not export to FiveM directly

Sand3D exports **GLB, OBJ, STL** and other formats,
but **not YDR / YTD / YTYP** for FiveM.

```
Sand3D (Python) ─► GLB/OBJ ─► Blender (optimize, UV, material) ─► Sollumz ─► YDR/YTD/YTYP ─► FiveM
```

## Conclusion from the chat

> Add Sand3D as an official reference in the skill, so the AI learns **how to think**, **how to split parts**
> and **how to build models with code** — not just keep a URL around.
>
> But **Sand3D must not become the only method** the AI uses to build models.
