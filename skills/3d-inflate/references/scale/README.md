# Scale Reference — Player Ped

A life-size player character, used to check that a prop is the right size **before** it goes to Sollumz / FiveM.
It is a reference only: it is never exported into a resource.

| File | Use |
|------|-----|
| `player_ped_ref.glb` | Portable mesh for any agent/tool (Blender, trimesh, three.js) |
| `player_ped_ref.blend` | Same mesh, ready to *Append* into a Blender scene |
| `player_ped_ref.json` | Measurements in machine-readable form |
| `preview_front.png`, `preview_side.png` | What it looks like |

Source: `docs/model-person.blend` in the source repo (not installed with the skill) (object `MODEL F`), cleaned with transforms applied.

## Facts

- Units: **metres** (1 Blender unit = 1 m = 1 GTA unit)
- Height **1.818 m**, arm span 1.176 m (A-pose), depth 0.308 m
- Origin: **bottom centre, between the feet; Z = 0 is the ground**
- Faces **−Y** in Blender (front view)
- 12,036 tris, single mesh, no rig, neutral grey material (the original texture was missing)

> GTA V note: a ped's entity position (`GetEntityCoords(PlayerPedId())`) is about **1.0 m above the ground**
> (pelvis). Props use a ground-level origin, as this file does; subtract ~1.0 m from the ped Z when spawning
> against the ground (or use `PlaceObjectOnGroundProperly`).

## How to use

Quickest — preview renders with the ped beside the prop:

```bash
blender -b -P scripts/blender/render_preview.py -- --input out/chair.glb --out out/preview/ --with-ped
```

By hand in Blender (Python):

```python
import bpy
path = "references/scale/player_ped_ref.blend"
with bpy.data.libraries.load(path) as (src, dst):
    dst.objects = ["player_ped_ref"]
for ob in dst.objects:
    bpy.context.scene.collection.objects.link(ob)
    ob.location.x = 1.5            # stand it next to the prop
    ob.hide_render = True          # reference only
# ... compare, then delete before export:
# bpy.data.objects.remove(bpy.data.objects["player_ped_ref"])
```

Or import the GLB: `bpy.ops.import_scene.gltf(filepath="references/scale/player_ped_ref.glb")`.

Quick sanity sizes against a 1.82 m player:

| Prop | Typical height |
|------|----------------|
| Door handle | 0.9–1.0 m |
| Table / counter | 0.75 / 0.9 m |
| Chair seat | 0.45 m |
| Door | 2.0–2.1 m |
| Street lamp | 4–6 m |

QC rule: put the ped next to every finished prop and take a front render; if the prop looks wrong next to the
player, fix the scale before running Sollumz.
