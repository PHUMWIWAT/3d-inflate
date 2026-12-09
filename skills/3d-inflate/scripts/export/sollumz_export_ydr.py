"""Export a model (GLB/OBJ/FBX) as a FiveM prop with Sollumz: .ydr (mesh + embedded BC1 texture +
embedded collision) and a .ytyp archetype. Optionally writes a ready-to-start FiveM resource.

Run with Blender (Sollumz add-on installed and enabled, with its dependencies):
    blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/sign.glb --name my_sign --out out/fivem
    blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/bear.glb --name bear_plush \
        --resource out/my_props --ytyp my_props

--out DIR       writes DIR/<name>.ydr and DIR/<name>.ytyp
--resource DIR  writes a whole resource: DIR/fxmanifest.lua + DIR/stream/<name>.ydr/.ytyp
                (run again with another prop to add it: other stream files are kept and the
                manifest is regenerated to list every .ytyp in stream/)

The model should already be game-ready: metres, origin at the bottom centre, Z up, within budget
(run scripts/validation/check_mesh.py first). Every mesh in the file becomes one drawable model.
Textures: the base colour image of each material is converted to a BC1 DDS with mips and embedded.
Collision: --collision mesh (default) embeds a copy of the render mesh as a BVH bound; none = no
collision. The export is read back with Sollumz to confirm it loads.
Glow: --emissive none|all|auto|<material names> converts the chosen materials to an opaque emissive
shader (--emissive-shader, --emissive-strength = emissiveMultiplier 0-16). See docs/11, Part A.
PBR: --normal-maps auto (default) embeds a material's normal map (glTF/OpenGL, green flipped to the
DirectX convention GTA uses) as BumpSampler; --spec auto (default) builds a grey spec map from its
roughness/metalness images as SpecSampler and sets specularFalloffMult from the mean roughness.
Shader per material: normal_spec.sps, normal.sps, spec.sps or default.sps. See
references/pbr-ambientcg.md. Materials without those maps export exactly as before.
Light: --light point|spot embeds a real Sollumz light that lights up the surroundings (an emissive
shader only brightens its own surface), placed at the glowing faces and coloured like them, with a
corona halo (--corona). See sollumz_lights.py and docs/11, A7.

Weapon: --weapon-skeleton gives the drawable the GTA melee weapon skeleton (Gun_Root, Gun_GripR,
Gun_Main_Bone, the same bones, tags and flags as working add-on weapons) with the whole mesh
weighted to Gun_Main_Bone. The model must be in the weapon pose (scripts/blender/weapon_pose.py:
origin at the grip, head along +Z). See references/fivem-weapons.md.

Particles: empties named ptfx_* in the input are particle attach points (scripts/blender/ptfx_points.py).
They are not part of the drawable; their positions go to <name>.ptfx.json (next to the .ydr with
--out, in <resource>/ptfx/ with --resource) for scripts/export/fivem_ptfx_resource.py. --ptfx-dict /
--ptfx-effect fill in points without their own 'dict' / 'effect' property. See docs/15.

Exit code: 0 = exported and verified, 1 = exported with problems (see output), 2 = error.
The Blender user preferences are never saved.
"""

import argparse
import math
import os
import re
import shutil
import sys
import tempfile
import time

import bpy
import numpy as np
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "blender"))
from dds import write_bc1_dds  # noqa: E402
import sollumz_lights as lights  # noqa: E402
import ptfx_points  # noqa: E402

SOLLUMZ = "bl_ext.user_default.sollumz"
TEMPLATE_MANIFEST = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                                  "templates", "fivem", "fxmanifest.lua"))
TEMPLATE_TEST = os.path.join(os.path.dirname(TEMPLATE_MANIFEST), "client_spawn_test.lua")
# opaque (bucket 0) emissive shaders only: the texture is BC1 (no alpha), see docs/11 A3 and A8
EMISSIVE_SHADERS = {"emissive": "emissive.sps", "emissivestrong": "emissivestrong.sps",
                    "emissivenight": "emissivenight.sps"}
# GTA melee weapon skeleton, as in working add-on weapon .ydr files:
# name, parent, head, tail, bone tag (hash the game looks bones up by)
WEAPON_BONES = (("Gun_Root", None, (0.0, 0.0, 0.0), (0.0, 0.05, 0.0), 0),
                ("Gun_GripR", "Gun_Root", (-0.0456, 0.002, 0.0123), (-0.0535, 0.0137, 0.0602), 18308),
                ("Gun_Main_Bone", "Gun_GripR", (0.0, 0.0, 0.0), (0.0, 0.05, 0.0), 3360))
WEAPON_BONE_FLAGS = ("RotX", "RotY", "RotZ", "TransX", "TransY", "TransZ")


def fail(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.stdout.flush()
    sys.exit(code)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="blender -b -P sollumz_export_ydr.py --")
    p.add_argument("--input", required=True, help="model file (.glb/.gltf/.obj/.fbx)")
    p.add_argument("--name", required=True, help="model name in game (a-z, 0-9, _), e.g. my_sign")
    dest = p.add_mutually_exclusive_group(required=True)
    dest.add_argument("--out", help="folder for the .ydr and .ytyp")
    dest.add_argument("--resource", help="FiveM resource folder to create or extend")
    p.add_argument("--ytyp", help="ytyp name (default: <name>). A ytyp of the same name is replaced, "
                   "so give each prop its own")
    p.add_argument("--collision", choices=["mesh", "none"], default="mesh")
    p.add_argument("--collision-material", default="DEFAULT",
                   help="GTA surface, e.g. DEFAULT, WOOD_SOLID_MEDIUM, PLASTIC, METAL_SOLID_MEDIUM, CLOTH")
    p.add_argument("--lod-dist", type=float, default=100.0, help="metres before the prop stops drawing")
    p.add_argument("--gen", choices=["gen8", "gen9", "both"], default="gen8",
                   help="gen8 = GTA V Legacy (FiveM). gen9 = Enhanced")
    p.add_argument("--xml", action="store_true", help="also write CodeWalker XML (for inspection)")
    p.add_argument("--test-command", action="store_true",
                   help="with --resource: add client_spawn_test.lua (/spawnprop <model>, /delprops)")
    p.add_argument("--emissive", default="none",
                   help="glowing materials: none, all, auto (materials that have emission in the source "
                        "file) or a comma list of material names, e.g. Sign,Bulb")
    p.add_argument("--emissive-shader", choices=sorted(EMISSIVE_SHADERS), default="emissive",
                   help="emissive (default brightness 1), emissivestrong (16), emissivenight (1, night glow "
                        "by name, untested in game)")
    p.add_argument("--emissive-strength", type=float,
                   help="emissiveMultiplier 0-16 (default: the shader's own default)")
    p.add_argument("--normal-maps", choices=["auto", "off"], default="auto",
                   help="auto: materials with a normal map get normal.sps / normal_spec.sps")
    p.add_argument("--spec", choices=["auto", "off"], default="auto",
                   help="auto: materials with a roughness image get a spec map (spec / normal_spec.sps)")
    p.add_argument("--bumpiness", type=float, help="normal map strength in game (shader default 1)")
    p.add_argument("--texture-size", type=int, default=1024, help="max texture side")
    p.add_argument("--keep-blend", help="save the prepared scene to this .blend (debugging)")
    p.add_argument("--weapon-skeleton", action="store_true",
                   help="add the melee weapon skeleton (Gun_Root, Gun_GripR, Gun_Main_Bone) for an "
                        "add-on weapon; the model must be in the weapon pose (weapon_pose.py)")
    p.add_argument("--ptfx-dict", help="particle dictionary for ptfx_* attach points without a 'dict' property")
    p.add_argument("--ptfx-effect", help="particle effect for ptfx_* attach points without an 'effect' property")
    lights.add_args(p)
    a = p.parse_args(argv)
    lights.validate(p, a)
    if not re.fullmatch(r"[a-z0-9_]{1,63}", a.name):
        p.error("--name must be 1-63 characters of a-z, 0-9 and _ (lowercase)")
    if a.ytyp and not re.fullmatch(r"[a-z0-9_]{1,63}", a.ytyp):
        p.error("--ytyp must be 1-63 characters of a-z, 0-9 and _ (lowercase)")
    if a.emissive_strength is not None and not 0 <= a.emissive_strength <= 16:
        p.error("--emissive-strength must be between 0 and 16")
    return a


def check_sollumz():
    import addon_utils
    loaded, enabled = addon_utils.check(SOLLUMZ)
    if not enabled:
        fail("the Sollumz add-on is not enabled in this Blender (expected module bl_ext.user_default.sollumz). "
             "Install it from https://github.com/Sollumz/Sollumz/releases and enable it.")
    deps = sys.modules.get(SOLLUMZ + ".dependencies")
    if deps is None or not getattr(deps, "IS_SZIO_NATIVE_AVAILABLE", False):
        fail("Sollumz cannot write binary files: install its dependencies (szio, PyMateria) from the add-on "
             "preferences (Edit > Preferences > Add-ons > Sollumz > Install Dependencies).")


def clear_scene():
    for ob in list(bpy.data.objects):
        bpy.data.objects.remove(ob, do_unlink=True)
    for coll in (bpy.data.meshes, bpy.data.materials, bpy.data.images):
        for block in list(coll):
            if block.users == 0:
                coll.remove(block)


def import_model(path):
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    else:
        fail(f"unsupported input type {ext} (use .glb, .gltf, .obj or .fbx)")
    meshes = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    if not meshes:
        fail(f"no meshes found in {path}")
    return meshes


def join_and_apply(meshes, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    # unparent (glTF can add empties) and bake every transform into the mesh
    mw = ob.matrix_world.copy()
    ob.parent = None
    ob.matrix_world = mw
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in list(bpy.data.objects):
        if o is not ob:
            bpy.data.objects.remove(o, do_unlink=True)
    ob.name = name
    ob.data.name = name
    return ob


def base_color_image(mat):
    if not mat or mat.node_tree is None:
        return None
    bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        return None
    link = next(iter(bsdf.inputs["Base Color"].links), None)
    node = link.from_node if link else None
    while node is not None and node.type != "TEX_IMAGE":  # skip mix/colour nodes in between
        inp = next((i for i in node.inputs if i.is_linked), None)
        node = inp.links[0].from_node if inp else None
    return node.image if node is not None else None


def linked_image(socket):
    """Follow a shader input upstream to its image. Returns (image, channel) where channel is 0-2 when
    the value comes through a Separate Color node (glTF packs roughness in G, metalness in B), else None."""
    if socket is None or not socket.is_linked:
        return None, None
    link = socket.links[0]
    channel = None
    node = link.from_node
    if node.type in ("SEPARATE_COLOR", "SEPRGB"):
        channel = list(node.outputs).index(link.from_socket)
    while node is not None and node.type != "TEX_IMAGE":
        inp = next((i for i in node.inputs if i.is_linked), None)
        node = inp.links[0].from_node if inp else None
    return (node.image if node is not None else None), channel


def normal_image(mat):
    bsdf = _bsdf(mat)
    if bsdf is None or not bsdf.inputs["Normal"].is_linked:
        return None
    nm = bsdf.inputs["Normal"].links[0].from_node
    if nm.type != "NORMAL_MAP":
        return None
    return linked_image(nm.inputs["Color"])[0]


def gta_normal(img, max_side):
    """glTF normal maps are OpenGL (+Y); GTA V reads DirectX (-Y, Sollumz flips green for its preview)."""
    rgb = image_to_rgb(img, max_side)
    if rgb is not None:
        rgb[:, :, 1] = 255 - rgb[:, :, 1]
    return rgb


def channel_of(img, channel, max_side):
    rgb = image_to_rgb(img, max_side)
    if rgb is None:
        return None
    return (rgb[:, :, channel] if channel is not None else rgb[:, :, 0]).astype(np.float32) / 255.0


def spec_from_pbr(mat, max_side):
    """Grey spec map (red = intensity, specMapIntMask 1,0,0) and specularFalloffMult from roughness/metalness.
    Returns (rgb, falloff) or None when the material has no roughness image."""
    bsdf = _bsdf(mat)
    if bsdf is None:
        return None
    r_img, r_ch = linked_image(bsdf.inputs["Roughness"])
    if r_img is None:
        return None
    rough = channel_of(r_img, r_ch, max_side)
    if rough is None:
        return None
    m_img, m_ch = linked_image(bsdf.inputs["Metallic"])
    metal = channel_of(m_img, m_ch, max_side) if m_img is not None else None
    if metal is None or metal.shape != rough.shape:
        metal = np.full_like(rough, float(bsdf.inputs["Metallic"].default_value))
    spec = np.clip((1.0 - rough) ** 1.5 * (0.35 + 0.65 * metal), 0.0, 1.0)
    grey = (spec * 255 + 0.5).astype(np.uint8)
    falloff = float(np.clip((1.0 - rough.mean()) * 512.0, 8.0, 512.0))  # inverse of Sollumz preview mapping
    return np.repeat(grey[:, :, None], 3, axis=2), falloff


def set_param(mat, name, value):
    node = mat.node_tree.nodes.get(name)
    if node is None:
        return False
    node.set_float(value)
    return True


def embed(mat, sampler, img):
    node = mat.node_tree.nodes.get(sampler)
    if node is None or node.type != "TEX_IMAGE":
        return False
    node.image = img
    node.texture_properties.embedded = True
    return True


def image_to_rgb(img, max_side):
    w, h = img.size
    if w == 0 or h == 0:
        return None
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    rgb = (np.clip(px.reshape(h, w, 4)[::-1, :, :3], 0, 1) * 255 + 0.5).astype(np.uint8)  # top row first
    while max(rgb.shape[:2]) > max_side:
        rgb = rgb[::2, ::2]
    return rgb


def _bsdf(mat):
    if not mat or mat.node_tree is None:
        return None
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)


def emission_color(mat):
    """The source material's emission colour (RGB 0-1), or None if it does not glow.
    glTF emissive materials import as Principled 'Emission Color' with 'Emission Strength' > 0."""
    bsdf = _bsdf(mat)
    if bsdf is None or "Emission Color" not in bsdf.inputs or "Emission Strength" not in bsdf.inputs:
        return None
    strength = bsdf.inputs["Emission Strength"]
    if not strength.is_linked and strength.default_value <= 0:
        return None
    col = bsdf.inputs["Emission Color"]
    if col.is_linked:
        return (1.0, 1.0, 1.0)  # emission texture: the base colour image is used as the glow
    rgb = tuple(col.default_value[:3])
    return rgb if max(rgb) > 0.001 else None


def pick_emissive(materials, spec):
    """Indices of the materials that get an emissive shader, from --emissive."""
    spec = spec.strip()
    if spec.lower() == "none":
        return set()
    if spec.lower() == "all":
        return set(range(len(materials)))
    if spec.lower() == "auto":
        return {i for i, m in enumerate(materials) if emission_color(m) is not None}
    wanted = [s.strip() for s in spec.split(",") if s.strip()]
    names = [m.name if m else "" for m in materials]
    missing = [w for w in wanted if w not in names]
    if missing:
        fail(f"--emissive: no material named {', '.join(missing)}. Materials in the model: "
             f"{', '.join(names) or '(none)'}")
    return {i for i, n in enumerate(names) if n in wanted}


def solid_rgb(color):
    return np.full((4, 4, 3), [int(max(0.0, min(1.0, c)) * 255 + 0.5) for c in color[:3]], np.uint8)


def set_emissive_multiplier(mat, value):
    """Shader parameter nodes are named after the parameter; set_float clamps to Shaders.xml min/max."""
    node = mat.node_tree.nodes.get("emissiveMultiplier")
    if node is None:
        return False
    node.set_float(value)
    return True


def prepare_materials(ob, name, work, max_side, emissive="none", emissive_shader="emissive",
                      emissive_strength=None, normal_maps="auto", spec="auto", bumpiness=None,
                      expected=None):
    """Convert every material to a Sollumz shader whose diffuse texture is an embedded BC1 DDS.
    Materials picked by --emissive get an emissive shader instead of default.sps. Their glow colour is
    the diffuse texture (Sollumz has no separate emissive map), so an untextured emissive material gets
    a small solid-colour texture from its emission colour (or base colour)."""
    MaterialConverter = sys.modules[SOLLUMZ + ".ydr.operators.materials"].MaterialConverter
    notes = []
    if not ob.data.materials:
        mat = bpy.data.materials.new(f"{name}_mat")
        if mat.node_tree is None:  # Blender < 5 creates materials without nodes
            mat.use_nodes = True
        ob.data.materials.append(mat)
        notes.append("model had no material: added a plain one")
    materials = list(ob.data.materials)
    glow = pick_emissive(materials, emissive)
    if emissive.strip().lower() == "auto" and not glow:
        notes.append("emissive auto: no material has emission in the source file, nothing glows")
    for i, mat in enumerate(materials):
        tex_name = f"{name}_d" if i == 0 else f"{name}_d{i}"
        path = os.path.join(work, tex_name + ".dds")
        img = base_color_image(mat)
        dds_img = None
        if img is not None:
            rgb = image_to_rgb(img, max_side)
            if rgb is not None:
                w, h, mips = write_bc1_dds(path, rgb)
                dds_img = bpy.data.images.load(path)
                dds_img.name = tex_name
                notes.append(f"texture {tex_name}: {w}x{h} BC1, {mips} mips")
        if dds_img is None and i in glow:
            bsdf = _bsdf(mat)
            color = emission_color(mat) or (tuple(bsdf.inputs["Base Color"].default_value[:3])
                                            if bsdf is not None else (1.0, 1.0, 1.0))
            write_bc1_dds(path, solid_rgb(color))
            dds_img = bpy.data.images.load(path)
            dds_img.name = tex_name
            notes.append(f"texture {tex_name}: 4x4 solid glow colour "
                         f"({', '.join(f'{c:.2f}' for c in color)}) for untextured emissive {mat.name}")
        if dds_img is None:
            notes.append(f"material {mat.name}: no base colour image, exported untextured")
        src_name = mat.name
        sfx = "" if i == 0 else str(i)
        nrm_img = spec_img = None
        falloff = None
        if i not in glow and normal_maps == "auto":
            src = normal_image(mat)
            rgb = gta_normal(src, max_side) if src is not None else None
            if rgb is not None:
                p = os.path.join(work, f"{name}_n{sfx}.dds")
                w, h, mips = write_bc1_dds(p, rgb)
                nrm_img = bpy.data.images.load(p)
                nrm_img.name = f"{name}_n{sfx}"
                nrm_img.colorspace_settings.name = "Non-Color"
                notes.append(f"texture {name}_n{sfx}: {w}x{h} BC1 normal (green flipped to DirectX), {mips} mips")
        if i not in glow and spec == "auto":
            got = spec_from_pbr(mat, max_side)
            if got is not None:
                rgb, falloff = got
                p = os.path.join(work, f"{name}_s{sfx}.dds")
                w, h, mips = write_bc1_dds(p, rgb)
                spec_img = bpy.data.images.load(p)
                spec_img.name = f"{name}_s{sfx}"
                spec_img.colorspace_settings.name = "Non-Color"
                notes.append(f"texture {name}_s{sfx}: {w}x{h} BC1 spec from roughness/metalness, {mips} mips")
        if i in glow:
            shader = EMISSIVE_SHADERS[emissive_shader]
        elif nrm_img is not None and spec_img is not None:
            shader = "normal_spec.sps"
        elif nrm_img is not None:
            shader = "normal.sps"
        elif spec_img is not None:
            shader = "spec.sps"
        else:
            shader = "default.sps"
        if expected is not None and shader not in expected:
            expected.append(shader)
        new_mat = MaterialConverter(ob, mat).convert(shader)
        if nrm_img is not None:
            embed(new_mat, "BumpSampler", nrm_img)
            if bumpiness is not None:
                set_param(new_mat, "bumpiness", bumpiness)
        if spec_img is not None:
            embed(new_mat, "SpecSampler", spec_img)
            set_param(new_mat, "specularFalloffMult", falloff)
        if shader != "default.sps" and i not in glow:
            notes.append(f"pbr: {src_name} -> {shader}"
                         + (f", specularFalloffMult {falloff:.0f}" if falloff is not None else "")
                         + (f", bumpiness {bumpiness:g}" if bumpiness is not None and nrm_img is not None else ""))
        for node in new_mat.node_tree.nodes:
            if node.type == "TEX_IMAGE" and node.name == "DiffuseSampler":
                if dds_img is not None:
                    node.image = dds_img
                    node.texture_properties.embedded = True
        if i in glow:
            if emissive_strength is not None and not set_emissive_multiplier(new_mat, emissive_strength):
                fail(f"{shader} has no emissiveMultiplier parameter")
            node = new_mat.node_tree.nodes.get("emissiveMultiplier")
            value = node.get("X") if node is not None else None
            notes.append(f"emissive: {src_name} -> {shader}, emissiveMultiplier "
                         f"{'?' if value is None else format(value, 'g')}")
    return notes


def fix_mesh_attributes(ob):
    """Sollumz shaders read UVs from 'UVMap 0' and vertex colours from 'Color 1'; rename/add them."""
    mh = sys.modules[SOLLUMZ + ".tools.meshhelper"]
    mh.mesh_rename_uv_maps_by_order(ob.data)
    mh.mesh_add_missing_uv_maps(ob.data)
    mh.mesh_add_missing_color_attrs(ob.data)


def set_collision_material(drawable, material_name):
    cm = sys.modules[SOLLUMZ + ".ybn.collision_materials"]
    names = [m.name for m in cm.collisionmats]
    if material_name not in names:
        fail(f"unknown collision material {material_name}; e.g. DEFAULT, WOOD_SOLID_MEDIUM, PLASTIC, "
             f"METAL_SOLID_MEDIUM, CONCRETE, CLOTH, RUBBER (full list in Sollumz ybn/collision_materials.py)")
    mat = cm.create_collision_material_from_index(names.index(material_name))
    count = 0
    for o in drawable.children_recursive:
        if o.type == "MESH" and "bound" in str(o.sollum_type):
            o.data.materials.clear()
            o.data.materials.append(mat)
            count += 1
    return count


def make_drawable(ob, collision):
    scn = bpy.context.scene
    scn.auto_create_embedded_col = collision == "mesh"
    scn.create_seperate_drawables = False
    scn.center_drawable_to_selection = False
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    r = bpy.ops.sollumz.converttodrawable()
    if "FINISHED" not in r:
        fail("Sollumz could not convert the mesh to a drawable")
    drawable = ob.parent
    if drawable is None:
        fail("Sollumz conversion did not create a drawable")
    return drawable


def make_weapon_drawable(ob, name, collision):
    """Armature drawable with the melee weapon skeleton; the mesh becomes its model, weighted 100 %
    to Gun_Main_Bone, and a copy of it the embedded collision (as make_drawable does)."""
    ST = sys.modules[SOLLUMZ + ".sollumz_properties"].SollumType
    dh = sys.modules[SOLLUMZ + ".tools.drawablehelper"]
    arm = bpy.data.objects.new(name, bpy.data.armatures.new(name))
    bpy.context.collection.objects.link(arm)
    bpy.ops.object.select_all(action="DESELECT")
    arm.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for bname, parent, head, tail, _ in WEAPON_BONES:
        eb = arm.data.edit_bones.new(bname)
        eb.head, eb.tail = head, tail
        if parent:
            eb.parent = arm.data.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    for bname, _, _, _, tag in WEAPON_BONES:
        bp = arm.data.bones[bname].bone_properties
        bp.tag = tag
        bp.flags.clear()
        for f in WEAPON_BONE_FLAGS:
            bp.flags.add().name = f
    arm.sollum_type = ST.DRAWABLE

    ob.vertex_groups.clear()
    for bname, *_ in WEAPON_BONES:  # every bone has a group, as in the game's weapons
        ob.vertex_groups.new(name=bname)
    ob.vertex_groups["Gun_Main_Bone"].add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    mod = ob.modifiers.new("Armature", "ARMATURE")
    mod.object = arm
    mw = ob.matrix_world.copy()
    ob.parent = arm
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_world = mw
    dh.convert_obj_to_model(ob)
    ob.name = f"{name}.model"
    if collision == "mesh":
        bh = sys.modules[SOLLUMZ + ".tools.boundhelper"]
        dup = sys.modules[SOLLUMZ + ".tools.blenderhelper"].duplicate_object(ob)
        for m in list(dup.modifiers):
            dup.modifiers.remove(m)
        dup.vertex_groups.clear()
        dup.parent = None
        dup.matrix_world = mw
        comp = bh.convert_obj_to_composite(dup, ST.BOUND_GEOMETRYBVH,
                                           bpy.context.scene.sz_default_flag_preset_name)
        comp.parent = arm
        comp.name = f"{name}.col"
    return arm


def make_ytyp(drawable, ytyp_name, lod_dist):
    scn = bpy.context.scene
    bpy.ops.sollumz.createytyp()
    ytyp = scn.ytyps[scn.ytyp_index]
    ytyp.name = ytyp_name
    bpy.ops.object.select_all(action="DESELECT")
    drawable.select_set(True)
    bpy.context.view_layer.objects.active = drawable
    bpy.ops.sollumz.createarchetypefromselected()
    if not ytyp.archetypes:
        fail("Sollumz did not create an archetype")
    arch = ytyp.archetypes[-1]
    arch.lod_dist = lod_dist
    arch.hd_texture_dist = min(lod_dist, 100.0)
    return arch


def export(out_dir, gen, xml):
    bpy.ops.object.select_all(action="SELECT")
    formats = {"NATIVE", "CWXML"} if xml else {"NATIVE"}
    versions = {"gen8": {"GEN8"}, "gen9": {"GEN9"}, "both": {"GEN8", "GEN9"}}[gen]
    r = bpy.ops.sollumz.export_assets(
        directory=out_dir, direct_export=True, use_custom_settings=True,
        target_formats=formats, target_versions=versions, limit_to_selected=False,
        export_ytyps=True, export_ytyps_include="ALL",
    )
    return "FINISHED" in r


def read_back(ydr_path):
    """Import the written .ydr with Sollumz and report what came back."""
    clear_scene()
    before = set(bpy.data.objects)
    r = bpy.ops.sollumz.import_assets(directory=os.path.dirname(ydr_path),
                                      files=[{"name": os.path.basename(ydr_path)}])
    new = [o for o in bpy.data.objects if o not in before]
    tris = 0
    bounds = 0
    textured = False
    shaders = []
    samplers = set()
    for o in new:
        if o.type == "MESH":
            if o.sollum_type == "sollumz_drawable_model":
                o.data.calc_loop_triangles()
                tris += len(o.data.loop_triangles)
                for m in o.data.materials:
                    if m and any(n.type == "TEX_IMAGE" and n.image for n in m.node_tree.nodes):
                        textured = True
                    if m:
                        samplers |= {n.name for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
                    if m and m.shader_properties.filename not in shaders:
                        shaders.append(m.shader_properties.filename)
            elif "bound" in str(o.sollum_type):
                bounds += 1
        elif "bound" in str(o.sollum_type):
            bounds += 1
    return "FINISHED" in r, tris, bounds, textured, shaders, samplers


def write_manifest(resource, test_command):
    stream = os.path.join(resource, "stream")
    ytyps = sorted(f for f in os.listdir(stream) if f.endswith(".ytyp"))
    with open(TEMPLATE_MANIFEST, encoding="utf-8") as f:
        text = f.read()
    entries = "\n".join(f"data_file 'DLC_ITYP_REQUEST' 'stream/{y}'" for y in ytyps)
    files = ",\n".join(f"    'stream/{y}'" for y in ytyps)
    test_file = os.path.join(resource, "client_spawn_test.lua")
    if test_command:
        shutil.copy2(TEMPLATE_TEST, test_file)
    client = "\nclient_script 'client_spawn_test.lua'\n" if os.path.isfile(test_file) else ""
    text = text.replace("{{FILES}}", files).replace("{{DATA_FILES}}", entries).replace("{{CLIENT}}", client)
    with open(os.path.join(resource, "fxmanifest.lua"), "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    return ytyps


def main():
    a = parse_args()
    t0 = time.time()
    check_sollumz()
    if not os.path.isfile(a.input):
        fail(f"input not found: {a.input}")
    out_dir = os.path.join(os.path.abspath(a.resource), "stream") if a.resource else os.path.abspath(a.out)
    ytyp_name = a.ytyp or a.name  # one ytyp per prop, so adding props never overwrites another's archetype
    os.makedirs(out_dir, exist_ok=True)
    max_side = 1 << int(math.log2(max(4, a.texture_size)))

    clear_scene()
    meshes = import_model(os.path.abspath(a.input))
    # particle attach points must be read before join_and_apply deletes every other object
    try:
        ptfx = ptfx_points.collect(model=a.name, target="weapon" if a.weapon_skeleton else "object",
                                   default_dict=a.ptfx_dict, default_effect=a.ptfx_effect)
    except ValueError as e:
        fail(f"ptfx attach point: {e}")
    ob = join_and_apply(meshes, a.name)
    tris_in = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    dims = tuple(ob.dimensions)
    lowest = min((ob.matrix_world @ v.co).z for v in ob.data.vertices)

    work = tempfile.mkdtemp(prefix="sz_export_")
    problems = []
    try:
        expected = []
        mats = list(ob.data.materials)
        light_plan = lights.plan(ob, a, pick_emissive(mats, a.emissive) if mats else set(),
                                 emission_color, base_color_image)
        notes = (light_plan["notes"] if light_plan else []) + prepare_materials(ob, a.name, work, max_side, a.emissive, a.emissive_shader,
                                  a.emissive_strength, a.normal_maps, a.spec, a.bumpiness, expected)
        fix_mesh_attributes(ob)
        if a.weapon_skeleton:
            drawable = make_weapon_drawable(ob, a.name, a.collision)
            notes.append("skeleton: Gun_Root, Gun_GripR, Gun_Main_Bone (mesh weighted to Gun_Main_Bone)")
        else:
            drawable = make_drawable(ob, a.collision)
        drawable.name = a.name
        if a.collision == "mesh":
            n = set_collision_material(drawable, a.collision_material)
            notes.append(f"collision: {n} mesh bound(s), material {a.collision_material}")
        notes += lights.add(drawable, light_plan, a)
        make_ytyp(drawable, ytyp_name, a.lod_dist)
        if a.keep_blend:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.keep_blend), copy=True)

        # export into a temp folder, then copy: keeps other props already in the destination
        stage = os.path.join(work, "export")
        os.makedirs(stage)
        if not export(stage, a.gen, a.xml):
            fail("Sollumz export failed (see the log above)")
        written = []
        for root, _, files in os.walk(stage):
            for f in files:
                rel = os.path.relpath(os.path.join(root, f), stage)
                dst = os.path.join(out_dir, rel)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(os.path.join(root, f), dst)
                written.append(dst)
        gen_dir = "gen8" if a.gen == "both" else ""
        ydr = os.path.join(out_dir, gen_dir, f"{a.name}.ydr")
        ytyp = os.path.join(out_dir, gen_dir, f"{ytyp_name}.ytyp")
        for path in (ydr, ytyp):
            if not os.path.isfile(path):
                problems.append(f"missing output {path}")
        ok, tris_back, bounds, textured, shaders, samplers = (False, 0, 0, False, [], set())
        lights_back = []
        if os.path.isfile(ydr):
            ok, tris_back, bounds, textured, shaders, samplers = read_back(ydr)
            if a.weapon_skeleton:
                got = {b.name: b.bone_properties.tag for o in bpy.data.objects if o.type == "ARMATURE"
                       for b in o.data.bones}
                want = {n: t for n, _, _, _, t in WEAPON_BONES}
                if got != want:
                    problems.append(f"read-back skeleton {got} differs from {want}")
                else:
                    notes.append("read-back skeleton: ok (3 bones, tags 0 / 18308 / 3360)")
            lights_back = lights.read_back()
            if a.light != "none" and not lights_back:
                problems.append("no light found in the read-back .ydr")
            for tag, sampler in (("_n", "BumpSampler"), ("_s", "SpecSampler")):
                if any(n.startswith(f"texture {a.name}{tag}") for n in notes) and sampler not in samplers:
                    problems.append(f"{sampler} has no texture in the read-back .ydr")
            want = EMISSIVE_SHADERS[a.emissive_shader]
            if any(n.startswith("emissive: ") for n in notes) and want not in shaders:
                problems.append(f"{want} missing in the read-back .ydr (shaders: {', '.join(shaders)})")
            for sh in expected:
                if sh not in shaders:
                    problems.append(f"{sh} missing in the read-back .ydr (shaders: {', '.join(shaders)})")
            if not ok:
                problems.append("Sollumz could not read the .ydr back")
            if tris_back != tris_in:
                problems.append(f"read-back triangle count {tris_back} differs from input {tris_in}")
            if a.collision == "mesh" and bounds == 0:
                problems.append("no collision found in the read-back .ydr")
            if any(n.startswith("texture ") for n in notes) and not textured:
                problems.append("texture missing in the read-back .ydr")
        manifest = write_manifest(os.path.abspath(a.resource), a.test_command) if a.resource else None
        if ptfx["attachments"]:
            pdir = os.path.join(os.path.abspath(a.resource), "ptfx") if a.resource else out_dir
            ppath = os.path.join(pdir, f"{a.name}.ptfx.json")
            ptfx_points.write(ppath, ptfx)
            notes += ptfx_points.summary(ptfx)
            written.append(ppath)
    finally:
        shutil.rmtree(work, ignore_errors=True)

    print("SOLLUMZ EXPORT")
    print(f"input: {a.input}")
    print(f"model: {a.name}  ytyp: {ytyp_name}  target: {a.gen}  collision: {a.collision}  lodDist: {a.lod_dist:g}")
    print(f"tris: {tris_in}  dimensions (m): {dims[0]:.3f} x {dims[1]:.3f} x {dims[2]:.3f}  (X x Y x Z)")
    if abs(lowest) > 0.01:
        print(f"note: lowest point is at Z = {lowest:.3f}, not 0 (origin not at the bottom centre)")
    for n in notes:
        print(n)
    for w in sorted(written):
        print(f"wrote: {w}  ({os.path.getsize(w):,} bytes)")
    if manifest is not None:
        print(f"wrote: {os.path.join(os.path.abspath(a.resource), 'fxmanifest.lua')}  (ytyps: {', '.join(manifest)})")
    print(f"read-back: {'ok' if ok else 'FAILED'}, {tris_back} tris, {bounds} bound object(s), "
          f"texture {'embedded' if textured else 'none'}, shaders: {', '.join(shaders) or 'none'}"
          + (f", maps: {', '.join(sorted(samplers))}" if samplers else "")
          + (f", lights: {'; '.join(lights_back)}" if lights_back else ""))
    for pr in problems:
        print(f"problem: {pr}")
    print(f"time: {time.time() - t0:.1f} s")
    print("RESULT: " + ("OK" if not problems else "PROBLEMS"))
    sys.stdout.flush()
    sys.exit(0 if not problems else 1)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:  # pragma: no cover
        import traceback
        traceback.print_exc()
        fail(f"{type(e).__name__}: {e}")
