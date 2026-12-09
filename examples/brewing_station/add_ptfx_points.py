"""Add particle attach points to the brewing station: steam over the cauldron and a thin wisp from
the retort flask. Uses the game's own effect core/ent_amb_steam, so the in-game test needs no .ypt.

    blender -b -P examples/brewing_station/add_ptfx_points.py -- out/brewing_station

Reads examples/brewing_station/brewing_station.glb and writes:
    <out>/brewing_station_ptfx.glb       the model with the ptfx_* empties (feed it to sollumz_export_ydr.py)
    <out>/brewing_station.ptfx.json      the attach points (feed it to fivem_ptfx_resource.py)
Positions come from the model itself: the top of the green brew (material brew_green) and the
mouth of the retort flask (part retort_flask), so they follow any rebuild.
"""
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "skills", "3d-inflate", "scripts", "blender"))
import ptfx_points  # noqa: E402

out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(out, exist_ok=True)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(HERE, "brewing_station.glb"))
bpy.context.view_layer.update()


def faces_with(material):
    pts, area = Vector(), 0.0
    top = -1e9
    for ob in bpy.data.objects:
        if ob.type != "MESH":
            continue
        idx = {i for i, m in enumerate(ob.data.materials) if m and m.name.startswith(material)}
        for poly in ob.data.polygons:
            if poly.material_index in idx:
                c = ob.matrix_world @ poly.center
                pts += c * poly.area
                area += poly.area
                top = max(top, max((ob.matrix_world @ ob.data.vertices[v].co).z for v in poly.vertices))
    if area == 0:
        sys.exit(f"no faces with material {material}")
    c = pts / area
    return Vector((c.x, c.y, top))


def top_of(name):
    ob = next((o for o in bpy.data.objects if o.name.startswith(name) and o.type == "MESH"), None)
    if ob is None:
        sys.exit(f"no part {name}")
    vs = [ob.matrix_world @ v.co for v in ob.data.vertices]
    zmax = max(v.z for v in vs)
    rim = [v for v in vs if v.z > zmax - 0.01]
    c = sum(rim, Vector()) / len(rim)
    return Vector((c.x, c.y, zmax))


brew = faces_with("brew_green")
flask = top_of("retort_flask")
ptfx_points.add_point("cauldron_steam", tuple(brew + Vector((0, 0, 0.02))), effect="ent_amb_steam",
                      dict_name="core", scale=0.35, range=40.0)
ptfx_points.add_point("flask_wisp", tuple(flask + Vector((0, 0, 0.01))), effect="ent_amb_steam",
                      dict_name="core", scale=0.12, range=25.0)

data = ptfx_points.collect(model="brewing_station", target="object")
ptfx_points.write(os.path.join(out, "brewing_station.ptfx.json"), data)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(out, "brewing_station_ptfx.glb"), export_format="GLB",
                          use_selection=True, export_extras=True, export_yup=True)
for line in ptfx_points.summary(data):
    print(line)
print("wrote", os.path.join(out, "brewing_station_ptfx.glb"))
