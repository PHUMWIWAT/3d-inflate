# 06 — Choosing the Right Technique

> **Agent version:** the skill reads `references/modeling-techniques.md`. This doc is the design record; update the reference when the rules change.

## Tools / techniques table (from the chat)

| Tool / technique | Job |
|------------------|-----|
| **Sand3D** | Build models with Python (procedural) |
| **Inflate / Extrusion** | Build models from a silhouette |
| **Image-to-3D** | Generate geometry from an image (AI 3D API) |
| **Blender Python** | Edit and manage meshes |
| **Sollumz** | Export assets for GTA V (FiveM) |
| **Sollumz_RDR** | Under study: export for RDR2 (RedM) |

> Key principle: choose the modeling method **based on the input image and the object needed** —
> don't force one tool onto every task.

## Decision tree for the AI

```
What is the input?
│
├── One image, object is "flat" or only viewed from the front
│   (signs, logos, stickers, icons, 2D drawings)
│        └─► Inflate (preset: sign / sticker) or Extrusion
│
├── One image, object is "soft/rounded" with no important side detail
│   (plushies, food, fruit, pillows, cartoon characters)
│        └─► Inflate (preset: plush / food / pillow)
│
├── Clearly geometric object made of parts
│   (tables, chairs, lanterns, barrels, crates, fences, street lights)
│        └─► Procedural: Sand3D or Blender Python (component-based)
│
├── Complex organic object (trees, plants, rocks)
│        └─► Sand3D organic / procedural + Inflate for leaves (alpha cards)
│
├── Complex 3D object that is hard to do procedurally, single image
│   (statues, full-body characters)
│        └─► Image-to-3D API ─► Blender retopo/decimate to low poly
│
└── A mesh already exists (GLB/OBJ/FBX)
         └─► Skip to Blender optimize ─► Export
```

## Combining techniques (hybrid)

Many real assets need more than one method, e.g.:

| Object | How to combine |
|--------|----------------|
| Shop sign on a pole | Pole = procedural (cylinder) + sign = Inflate (sign) |
| Potted plant | Pot = procedural (revolve) + leaves = Inflate/alpha cards |
| Vending machine | Body = procedural (box + bevel) + front = image texture (planar UV) |
| Plush on a pedestal | Plush = Inflate (plush) + pedestal = procedural |

## Technique comparison

| Criterion | Inflate | Procedural (Sand3D/bpy) | Image-to-3D API |
|-----------|---------|-------------------------|-----------------|
| Likeness to image (front) | Very high | Medium | Medium–high |
| Side/back accuracy | Low (guessed) | High (designed) | Medium (AI guess) |
| Poly control | Very easy | Easy | Hard (needs decimate/retopo) |
| Deterministic | Yes | Yes | No |
| Editing later | Tweak parameters | Tweak parameters | Manual mesh edits |
| Cost | Free/offline | Free/offline | Often paid/needs an API |
| Topology | Clean | Clean | Often messy |

## Recommended priority

1. **Inflate** — when the object reads from the front (the project's main use case)
2. **Procedural** — when the object is made of geometric parts
3. **Image-to-3D** — when neither works, followed by heavy optimization in Blender

Every route must end at the same **Blender → Validate → Sollumz → FiveM** steps (see [07](07-fivem-redm-pipeline.md)).
