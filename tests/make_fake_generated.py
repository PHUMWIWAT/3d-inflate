"""Write a GLB that looks like image-to-3D output, for tests/run_image_to_3d_tests.py.

Dense (about 66k triangles), textured, two small holes in the sphere, three materials (one fully metallic), meshes parented to a
rotated and scaled empty, tens of units tall, front marked by a cube "nose" pointing at +X rotated
20 degrees about Z. Run inside Blender:

    blender -b -P tests/make_fake_generated.py -- tests/out/i23d/raw.glb
"""
import math
import sys

import bmesh
import bpy

out = sys.argv[sys.argv.index("--") + 1]
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)

img = bpy.data.images.new("grid", 2048, 2048)
img.generated_type = "COLOR_GRID"
img.pack()


def mat(name, metal):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = img
    m.node_tree.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = metal
    return m


bpy.ops.object.empty_add(location=(3, 2, 1))
root = bpy.context.object
bpy.ops.mesh.primitive_uv_sphere_add(segments=256, ring_count=128, radius=10, location=(0, 0, 30))
s = bpy.context.object
s.data.materials.append(mat("body", 0.0))
s.parent = root
# Real generated meshes (seen on Tripo) have small open holes: cut two into the sphere.
bm = bmesh.new()
bm.from_mesh(s.data)
bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in (5000, 5001, 5257, 9000)], context="FACES")
bm.to_mesh(s.data)
bm.free()
bpy.ops.mesh.primitive_cylinder_add(vertices=256, radius=6, depth=20, location=(0, 0, 10))
c = bpy.context.object
c.data.materials.append(mat("base", 1.0))
c.parent = root
bpy.ops.mesh.primitive_cube_add(size=6, location=(14, 0, 30))  # the "nose" marks the front (+X)
k = bpy.context.object
k.data.materials.append(mat("nose", 0.0))
k.parent = root
root.rotation_euler = (0, 0, math.radians(20))
root.scale = (1.3, 1.3, 1.3)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB")
