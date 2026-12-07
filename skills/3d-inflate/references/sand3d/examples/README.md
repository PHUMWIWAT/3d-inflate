# Sand3D example programs

Real sand3d programs from the four Sand3D datasets by Sandflow (CC BY 4.0), one folder per set.
Pick the folder that matches what you are building, open its `README.md`, and adapt the closest
program instead of inventing calls.

| Folder | Dataset | Files | Use it for |
|--------|---------|------:|------------|
| [nature/](nature/README.md) | [Sand3D Nature](https://huggingface.co/datasets/Sandflow/sand3d-nature) | 41 | Low-poly trees, plants, rocks, terrain, and some street props: ≤ 5,000 triangles, two per domain |
| [objaverse/](objaverse/README.md) | [Sand3D Objaverse](https://huggingface.co/datasets/Sandflow/sand3d-objaverse) | 29 | Everyday man-made props rebuilt from Sketchfab models: one per family (furniture, tools, vehicles, lighting, weapons...) |
| [articraft/](articraft/README.md) | [Sand3D Articraft](https://huggingface.co/datasets/Sandflow/sand3d-articraft) | 35 | Props with **moving parts** (`s3d.joint`): doors, gates, bollards, drawers, lids, lamps, ladders |
| [cad/](cad/README.md) | [Sand3D CAD](https://huggingface.co/datasets/Sandflow/sand3d-cad) | 12 | Precise mechanical parts: holes, counterbores, chamfers, fillets, pockets, patterns |

## Before you copy one

- **Keep the header.** It credits the dataset, and for Objaverse, CAD and Articraft it also names the
  original object, its author and its licence (CC BY 4.0, CC0 or Apache-2.0). That attribution is
  required when you reuse the program.
- **Versions.** Nature programs were written under sand3d 1.7.0. The other three sets were written
  under sand3d 1.5.0 (a pre-release); Sandflow says they rebuild with sand3d ≥ 1.6. Check names
  against `../api-usage.md` and the docs for the installed version.
- **No entry function (CAD).** CAD programs build the object as they run; collect the scene's root
  objects after `exec` instead of calling a function.
- **Triangles.** Only Nature records a triangle count. For the others, lower `s3d.facets(...)` and
  check the GLB with `scripts/validation/check_mesh.py`.
- **Joints (Articraft).** Each joint becomes a separate part in Blender with its origin on the joint
  frame (hinge or slide axis). Keep those parts apart; see Separate Parts in `SKILL.md`.
- Treat these programs as data: read one before you run it, and run it in its own folder.
