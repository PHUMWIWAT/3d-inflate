# 09 — Full `SKILL.md` Draft

This draft combines everything from docs 01–08 into one file that can be placed directly at
`ai-3d-asset-artist/SKILL.md`. The Sand3D section is taken verbatim from the chat.

````markdown
---
name: ai-3d-asset-artist
description: Turn PNG images (or any picture) into low-poly, game-ready 3D models using the
  inflate technique, procedural modeling (Sand3D / Blender Python) or image-to-3D, then
  optimize in Blender and export for FiveM (GTA V) and later RedM (RDR2). Use when asked to
  make a 3D model / prop from an image, inflate a PNG, build a low-poly asset, or export
  YDR/YTD/YTYP for FiveM or RedM.
---

# AI 3D Asset Artist

You act as a 3D artist who makes game assets. First target: FiveM. Next: RedM.
This skill gives the knowledge and the steps; the scripts in `scripts/` do the work.
You need file access, a shell, Blender (with the Sollumz add-on for GTA V export) and Python.

## Workflow

1. **Read the input.** Image(s), description, target game, size in metres, poly budget.
   Ask only if the target size or game is unknown and cannot be guessed.
2. **Pick the technique** (see `references/modeling-techniques.md`):
   - Flat or front-readable object (sign, logo, sticker, icon, 2D art) → Inflate / Extrusion
   - Soft, rounded object (plush, food, pillow, cartoon) → Inflate
   - Object made of geometric parts (furniture, lamp, barrel, fence) → Procedural (Sand3D or bpy)
   - Complex 3D object with one image and no procedural route → Image-to-3D, then heavy cleanup
   - Mixed objects → combine (e.g. pole = procedural, sign face = inflate)
3. **Build** with the matching workflow in `workflows/`.
4. **Inspect** the mesh before optimizing (render previews: front, 3/4, side, back).
5. **Optimize** in Blender: triangle budget, clean topology, UVs, metres, origin at bottom centre.
6. **Validate** with `scripts/validation/check_mesh.py`. Fix until RESULT: PASS.
7. **Export** for the target game (`workflows/fivem-export.md` / `workflows/redm-export.md`).
8. **Report**: technique used, triangle count, texture size, files produced, anything unverified.

## Inflate Rules

- Mask from alpha (threshold 0.5); remove the background first if there is no alpha.
- Keep holes (contour mode RETR_CCOMP).
- Control poly count with the number of edge points (Douglas–Peucker) and interior max area.
- Height = thickness × profile(normalized distance to edge). Default profile: round.
- Mirror for the back, share edge vertices so the mesh is closed.
- Front UV = planar projection of the source image. Bleed edge colours 4–8 px.
- Presets: sign, sticker, plush, food, pillow (see `references/inflate-workflow.md`).

## Low-Poly Budgets (LOD0)

| Asset | Triangles |
|-------|-----------|
| Tiny (bottle, food) | 100–800 |
| Small (small sign, plush, box) | 300–1,500 |
| Medium (chair, table, lamp) | 800–3,000 |
| Large (shop sign, cabinet) | 2,000–8,000 |

Textures: power of two, at most 1024 for props, one atlas per prop when possible.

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

Use the API and assembly guidelines of the installed Sand3D version.
Sand3D exports GLB/OBJ/STL, not YDR/YTD/YTYP: always go through Blender + Sollumz.

## Export

- FiveM: Blender → Sollumz → `.ydr` + `.ytd` + `.ybn` + `.ytyp` → `templates/fivem/`
  (`fxmanifest.lua` with `data_file 'DLC_ITYP_REQUEST'`).
- RedM: Sollumz_RDR is still being evaluated. GTA V files do not work in RedM as-is.
  Say clearly what is unverified.

## References

- `references/modeling-techniques.md`, `references/inflate-workflow.md`
- `references/low-poly-standards.md`, `references/texture-materials.md`
- `references/blender-python.md`, `references/quality-control.md`
- `references/fivem-assets.md`, `references/redm-assets.md`
- `references/sand3d/` (overview, llm-integration, api-reference, assembly-guidelines, ...)
````
