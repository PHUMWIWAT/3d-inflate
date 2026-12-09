"""Build a small test model with particle attach points, for tests/run_ptfx_tests.py.

    blender -b -P tests/make_ptfx_model.py -- OUT_DIR

Writes OUT_DIR/ptfx_box.glb (a 1 m box with two ptfx empties: one at the top, one tilted on the
side) and OUT_DIR/ptfx_rig.blend (the box parented to an armature, with an empty parented to the
bone "lid"). Expected values are in OUT_DIR/expected.json.
"""
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "skills", "3d-inflate", "scripts", "blender"))
import ptfx_points  # noqa: E402

out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
os.makedirs(out, exist_ok=True)
# clear the startup scene (never read_factory_settings: it resets the user preferences in memory)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 0.5))
box = bpy.context.active_object
box.name = "ptfx_box_mesh"
mat = bpy.data.materials.new("Box")
mat.use_nodes = True
box.data.materials.append(mat)

ptfx_points.add_point("chimney", (0.0, 0.2, 1.0), effect="myfx_smoke", dict_name="myfx", scale=1.5,
                      evo_heat=0.7, color="#ff8000")
ptfx_points.add_point("Side Spark", (0.5, 0.0, 0.5), effect="myfx_spark", rotation=(0.0, 90.0, 0.0),
                      loop=0, interval=1500)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=os.path.join(out, "ptfx_box.glb"), export_format="GLB",
                          use_selection=True, export_extras=True, export_yup=True)

# rig: one bone "lid" from (0, 0, 1) up to (0, 0, 1.3); point 0.1 m above the bone head
arm_data = bpy.data.armatures.new("rig")
arm = bpy.data.objects.new("rig", arm_data)
bpy.context.scene.collection.objects.link(arm)
bpy.context.view_layer.objects.active = arm
bpy.ops.object.mode_set(mode="EDIT")
b = arm_data.edit_bones.new("lid")
b.head, b.tail = (0, 0, 1.0), (0, 0, 1.3)
bpy.ops.object.mode_set(mode="OBJECT")
ptfx_points.add_point("lid_glow", (0.0, 0.0, 1.1), effect="myfx_glow", dict_name="myfx", parent=arm, bone="lid")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "ptfx_rig.blend"))

# bone "lid" points along +Z, so bone space: Y = along the bone, offset 0.1 m along the bone
expected = {
    "chimney": {"offset": [0.0, 0.2, 1.0], "rotation": [0.0, 0.0, 0.0], "scale": 1.5, "loop": True,
                "evolutions": {"heat": 0.7}, "color": [1.0, 0.502, 0.0]},
    "side_spark": {"offset": [0.5, 0.0, 0.5], "rotation": [0.0, 90.0, 0.0], "loop": False, "interval": 1500},
    "lid_glow": {"bone": "lid", "offset_len": 0.1},
}
with open(os.path.join(out, "expected.json"), "w") as f:
    json.dump(expected, f)
print("built", out)
