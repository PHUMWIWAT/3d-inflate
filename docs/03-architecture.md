# 03 — Architecture and File Layout

## Architecture (from the chat)

```
┌──────────────────────────────────────────────────────────┐
│                UNIVERSAL AI AGENT SKILL                  │
│                        SKILL.md                          │
│         Modeling rules / Workflow / Knowledge            │
└──────────────────────────────────────────────────────────┘
        │            │              │              │
     Claude      GPT / Codex     Gemini     Grok / Others
        │            │              │              │
┌──────────────────────────────────────────────────────────┐
│                    SHARED TOOLCHAIN                      │
│   Blender Python · AI 3D APIs · Sollumz · Validators     │
└──────────────────────────────────────────────────────────┘
                 │                         │
               FiveM                     RedM
```

### Role of each layer

| Layer | Job |
|-------|-----|
| `SKILL.md` | Rules, step order, decision criteria (which technique, what poly budget) |
| `references/` | In-depth knowledge, loaded when needed |
| `workflows/` | Step-by-step recipes for each kind of task |
| `scripts/` | Code that does the actual work (Blender headless, generation, export, validation) |
| `templates/` | FiveM/RedM resource skeletons ready to copy |

> **Key point:** the skill defines the knowledge and the steps; scripts and tools do the actual work.
> Each AI must also have access to the files, the machine and the required software.

## File layout (from the chat + added `references/sand3d/`)

> The skill folder is `skills/3d-inflate/` in this repository (the tree below). `tests/` and `docs/`
> stay at the repository root so `npx skills add PHUMWIWAT/3d-inflate` installs only the skill.
> The skill's `name` is `3d-inflate`; use that as the folder name when installing by hand.

```text
3d-inflate/
│
├── SKILL.md
│
├── agents/
│   └── openai.yaml
│
├── references/
│   ├── modeling-techniques.md
│   ├── inflate-workflow.md
│   ├── low-poly-standards.md
│   ├── blender-python.md
│   ├── texture-materials.md
│   ├── fivem-assets.md
│   ├── redm-assets.md
│   ├── quality-control.md
│   └── sand3d/
│       ├── overview.md             # what, when, install, units, path to the game
│       ├── assembly-guidelines.md  # llms.html workflow + the eight assembly rules + organic forms
│       ├── api-reference.md        # every call of the installed version (generated)
│       ├── api-usage.md            # how often real programs use each call, keywords
│       ├── materials.md            # presets, colour functions, lights → FiveM
│       └── examples/               # 117 dataset programs (nature, objaverse, articraft, cad)
│
├── workflows/
│   ├── image-to-3d.md
│   ├── prop-generation.md
│   ├── mesh-optimization.md
│   ├── fivem-export.md
│   └── redm-export.md
│
├── scripts/
│   ├── blender/
│   ├── generation/
│   ├── export/
│   └── validation/
│
└── templates/
    ├── fivem/
    └── redm/
```

## Per-file details (proposal)

### `references/`

| File | Should contain |
|------|----------------|
| `modeling-techniques.md` | Technique selection table (see [06](06-modeling-techniques.md)) |
| `inflate-workflow.md` | Step-by-step Inflate algorithm + parameter values (see [04](04-inflate-workflow.md)) |
| `low-poly-standards.md` | Triangle count guidance, LODs, topology rules |
| `blender-python.md` | Common `bpy` snippets, running headless, pitfalls |
| `texture-materials.md` | UVs, texture sizes, formats (DDS/DXT), GTA V shaders |
| `fivem-assets.md` | YDR/YTD/YTYP/YBN, `fxmanifest.lua`, stream folder |
| `redm-assets.md` | RDR2 differences, Sollumz_RDR, what still needs verifying |
| `quality-control.md` | Pre-delivery checklist (see [08](08-low-poly-and-qc.md)) |
| `sand3d/*` | Sand3D knowledge (see [05](05-sand3d-reference.md)) |

### `workflows/`

| File | Use when |
|------|----------|
| `image-to-3d.md` | One image in, a model wanted (via Inflate or AI image-to-3D) |
| `prop-generation.md` | Building a prop from a description/multi-view images procedurally (Sand3D/bpy) |
| `mesh-optimization.md` | Reducing polys, fixing topology, making LODs |
| `fivem-export.md` | Finished mesh → FiveM resource |
| `redm-export.md` | Finished mesh → RedM |

### `scripts/`

| Folder | Example scripts |
|--------|-----------------|
| `blender/` | `inflate_from_png.py`, `sand3d_prepare.py`, `decimate.py`, `make_lods.py`, `bake_texture.py` |
| `generation/` | `image_to_3d_api.py` (Sand3D programs run on their own; `blender/sand3d_prepare.py` takes their GLB on) |
| `export/` | `export_glb.py`, `sollumz_export_ydr.py`, `pack_ytd.py` |
| `validation/` | `check_mesh.py` (tri count, non-manifold, normals, UV), `check_resource.py` |

### `templates/`

- `fivem/` — resource skeleton: `fxmanifest.lua`, `stream/`, example `data_file` for `.ytyp`
- `redm/` — RedM resource skeleton (`fxmanifest.lua` with `game 'rdr3'`)
