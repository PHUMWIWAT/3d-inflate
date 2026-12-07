# Choosing a Modeling Technique

Choose the method from the input image and the object. Do not force one tool onto every task.

| Tool / technique | Job |
|------------------|-----|
| Inflate / Extrusion | Model from a silhouette (`inflate-workflow.md`) |
| Sand3D | Procedural models in Python (`sand3d/overview.md`) |
| Blender Python | Procedural models, mesh edits, cleanup (`blender-python.md`) |
| Image-to-3D API | Geometry generated from an image by an AI service |
| Sollumz | Export for GTA V / FiveM (`fivem-assets.md`) |
| Sollumz_RDR | Export for RDR2 / RedM — under evaluation (`redm-assets.md`) |

## Decision tree

```
What is the input?
│
├── One image; object is flat or only seen from the front
│   (sign, logo, sticker, icon, 2D drawing)
│        └─► Inflate (preset sign / sticker) or Extrusion
│
├── One image; object is soft or rounded, no important side detail
│   (plush, food, fruit, pillow, cartoon character)
│        └─► Inflate (preset plush / food / pillow)
│
├── Geometric object made of parts
│   (table, chair, lantern, barrel, crate, fence, street light)
│        └─► Procedural: Sand3D or Blender Python, component-based
│
├── Weapon, tool or machined prop
│   (knife, hammer, wrench, crowbar, pistol, rifle, axe, flashlight)
│        └─► Hard surface: side-view outlines → extrude / blade / lathe → boolean
│            → chamfer + weighted normals (`hard-surface.md`, `scripts/blender/hardsurface.py`)
│
├── Organic object (tree, plant, rock)
│        └─► Sand3D organic / procedural, leaves as inflated alpha cards
│
├── Complex 3D object, one image, no procedural route
│   (statue, full-body character)
│        └─► Image-to-3D API ─► Blender retopo/decimate to low poly
│
└── A mesh already exists (GLB/OBJ/FBX)
         └─► Blender optimize ─► validate ─► export
```

## Hybrids

| Object | Split |
|--------|-------|
| Shop sign on a pole | Pole = procedural cylinder; sign = Inflate `sign` |
| Potted plant | Pot = procedural revolve; leaves = Inflate / alpha cards |
| Vending machine | Body = procedural box + bevel; front = image texture with planar UV |
| Plush on a pedestal | Plush = Inflate `plush`; pedestal = procedural |

## Comparison

| | Inflate | Procedural | Image-to-3D |
|-|---------|------------|-------------|
| Front likeness | Very high | Medium | Medium–high |
| Side/back accuracy | Low (guessed) | High (designed) | Medium (AI guess) |
| Poly control | Very easy | Easy | Hard (decimate/retopo) |
| Deterministic | Yes | Yes | No |
| Later edits | Parameters | Parameters | Manual mesh edits |
| Cost | Free, offline | Free, offline | Often paid API |
| Topology | Clean | Clean | Often messy |

## Priority

1. Inflate, when the object reads from the front (the main use case).
2. Procedural, when the object is made of geometric parts.
3. Image-to-3D, when neither works, then heavy optimization in Blender.

Every route ends the same way: Blender → `quality-control.md` → Sollumz → game.
