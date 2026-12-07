"""Rig a parted model: one bone per moving part, rigid skin, optional animations from a JSON spec.

Takes the parted source the skill already makes (see SKILL.md, Separate Parts): one mesh per part,
each part's origin at its hinge / pivot, parts parented the way they attach. Builds an armature
whose root bone sits at the model origin and whose other bones sit at the part pivots, follows the
part hierarchy, weights every vertex of a part 100 % to its bone (rigid, as GTA props do) and
saves a .blend for sollumz_export_animated.py.

Run with Blender:

    blender -b -P scripts/blender/rig_parts.py -- --input out/chest.glb --output out/chest_rig.blend \
        --name treasure_chest --anim anims/chest.json --preview out/chest_anim/

--input       GLB / glTF / FBX / OBJ / .blend with the parts
--name        model name; the armature becomes <name> and the root bone <name>_root
--movable     comma-separated name patterns (fnmatch) of parts that get their own bone.
              Default: the parts keyed in --anim, or every part when there is no --anim.
              Other parts ride on the bone of their nearest movable ancestor, else the root.
--ignore      comma-separated patterns of objects to drop (default: *player_ped_ref*,*collision*)
--soft        comma-separated name patterns of movable parts that bend instead of turning stiffly
              (stems, tails, antennae, cloth flaps): each vertex is shared between the parent
              bone and the part's own bone, from 100 % parent at the pivot to 100 % own bone at
              the far end (smoothstep). Other parts stay rigid.
--anim        animation spec JSON (format: scripts/blender/animate_bones.py)
--preview     folder: renders the first and last frame of every clip (workbench) to check motion
--glb         also write a GLB with the rig and every clip (for viewers / other engines)

The model should already pass check_mesh.py. Exit code: 0 = written, 1 = written with warnings,
2 = error. The Blender user preferences are never saved.
"""

import argparse
import fnmatch
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animate_bones  # noqa: E402

MAX_BONES = 128  # keep prop skeletons small; GTA peds use about 100


def fail(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.stdout.flush()
    sys.exit(code)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="rig_parts.py", description=__doc__.split("\n")[0])
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True, help=".blend to write")
    p.add_argument("--name", required=True)
    p.add_argument("--movable", default="")
    p.add_argument("--ignore", default="*player_ped_ref*,*collision*")
    p.add_argument("--soft", default="")
    p.add_argument("--anim")
    p.add_argument("--preview")
    p.add_argument("--glb")
    return p.parse_args(argv)


def patterns(text):
    return [t.strip() for t in text.split(",") if t.strip()]


def matches(name, pats):
    return any(fnmatch.fnmatchcase(name, p) or fnmatch.fnmatchcase(name.lower(), p.lower()) for p in pats)


def load(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
        return
    bpy.ops.wm.read_homefile(use_empty=True)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    else:
        fail(f"unsupported input: {ext}")


def mesh_ancestor(ob, meshes):
    p = ob.parent
    while p is not None and p not in meshes:
        p = p.parent
    return p


def build_armature(name, meshes, movable):
    """Root bone at the origin, one bone per movable part at its pivot, parented like the parts."""
    arm_data = bpy.data.armatures.new(name)
    arm = bpy.data.objects.new(name, arm_data)
    bpy.context.scene.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm_data.edit_bones
    size = max((max(m.dimensions) for m in meshes), default=1.0)
    root = eb.new(f"{name}_root")
    root.head = (0, 0, 0)
    root.tail = (0, 0, max(0.1, 0.25 * size))
    bone_of = {}

    def ensure(ob):
        if ob in bone_of:
            return bone_of[ob]
        parent_mesh = mesh_ancestor(ob, meshes)
        parent_bone = ensure(parent_mesh) if parent_mesh is not None else root.name
        if ob not in movable:
            bone_of[ob] = parent_bone  # rides on the parent's bone
            return parent_bone
        b = eb.new(ob.name)
        head = ob.matrix_world.translation.copy()
        b.head = head
        b.tail = head + Vector((0, 0, max(0.03, 0.3 * max(ob.dimensions))))
        b.roll = 0.0
        b.parent = eb[parent_bone]
        b.use_connect = False
        bone_of[ob] = b.name
        return b.name

    for m in meshes:
        ensure(m)
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm, bone_of


def skin(arm, meshes, bone_of):
    """Bake each part into world space and weight it 100 % to its bone."""
    for m in meshes:
        if m.data.users > 1:
            m.data = m.data.copy()
        mw = m.matrix_world.copy()
        m.parent = None
        m.matrix_world = mw
    for m in meshes:
        m.data.transform(m.matrix_world)
        m.matrix_world = Matrix.Identity(4)
        m.vertex_groups.clear()
        vg = m.vertex_groups.new(name=bone_of[m])
        vg.add(range(len(m.data.vertices)), 1.0, "REPLACE")
        for mod in [md for md in m.modifiers if md.type == "ARMATURE"]:
            m.modifiers.remove(mod)
        mod = m.modifiers.new("Armature", "ARMATURE")
        mod.object = arm
        m.parent = arm
        m.matrix_parent_inverse = Matrix.Identity(4)


def soften(arm, meshes, bone_of, pats):
    """Blend the weights of matching parts from the parent bone (at the pivot) to their own bone."""
    done = []
    for m in meshes:
        if not matches(m.name, pats):
            continue
        b = arm.data.bones.get(bone_of[m])
        if b is None or b.parent is None or b.name != m.name:
            continue  # not a movable part with its own bone
        pivot = b.head_local.copy()
        vs = m.data.vertices
        centre = sum((v.co for v in vs), Vector()) / max(1, len(vs))
        axis = centre - pivot
        if axis.length < 1e-6:
            continue
        axis.normalize()
        far = max((v.co - pivot).dot(axis) for v in vs)
        if far <= 1e-6:
            continue
        own = m.vertex_groups[b.name]
        par = m.vertex_groups.get(b.parent.name) or m.vertex_groups.new(name=b.parent.name)
        for v in vs:
            t = min(1.0, max(0.0, (v.co - pivot).dot(axis) / far))
            w = t * t * (3 - 2 * t)
            own.add([v.index], w, "REPLACE")
            if w < 1.0:
                par.add([v.index], 1.0 - w, "REPLACE")
            else:
                par.remove([v.index])
        done.append(m.name)
    return done


def check_weights(arm, meshes):
    """Every vertex weighted to 1-4 existing bones, weights summing to 1."""
    bones = set(arm.data.bones.keys())
    problems = []
    for m in meshes:
        names = {g.index: g.name for g in m.vertex_groups}
        bad_group = [n for n in names.values() if n not in bones]
        if bad_group:
            problems.append(f"{m.name}: vertex groups without a bone: {', '.join(bad_group)}")
        unweighted = over4 = badsum = 0
        for v in m.data.vertices:
            ws = [g.weight for g in v.groups if names.get(g.group) in bones and g.weight > 0]
            if not ws:
                unweighted += 1
            elif len(ws) > 4:
                over4 += 1
            elif abs(sum(ws) - 1.0) > 0.01:
                badsum += 1
        if unweighted:
            problems.append(f"{m.name}: {unweighted} vertices with no bone weight")
        if over4:
            problems.append(f"{m.name}: {over4} vertices with more than 4 bone weights (GTA limit)")
        if badsum:
            problems.append(f"{m.name}: {badsum} vertices whose weights do not sum to 1")
    return problems


def render_clip_frames(arm, clips, out_dir, meshes):
    """First and last frame of every clip, workbench, three-quarter view."""
    os.makedirs(out_dir, exist_ok=True)
    scn = bpy.context.scene
    try:
        scn.render.engine = "BLENDER_WORKBENCH"
    except TypeError:
        pass
    scn.render.resolution_x = scn.render.resolution_y = 512
    scn.render.film_transparent = False
    try:
        scn.display.shading.color_type = "TEXTURE"
        scn.display.shading.background_type = "VIEWPORT"
        scn.display.shading.background_color = (0.62, 0.64, 0.68)
    except (AttributeError, TypeError):
        pass
    corners = [m.matrix_world @ Vector(c) for m in meshes for c in m.bound_box]
    lo = Vector((min(c.x for c in corners), min(c.y for c in corners), min(c.z for c in corners)))
    hi = Vector((max(c.x for c in corners), max(c.y for c in corners), max(c.z for c in corners)))
    centre, radius = (lo + hi) / 2, max((hi - lo).length / 2, 0.1)
    cam_data = bpy.data.cameras.new("preview_cam")
    cam = bpy.data.objects.new("preview_cam", cam_data)
    scn.collection.objects.link(cam)
    direction = Vector((1.0, -1.4, 0.9)).normalized()  # front is -Y
    cam.location = centre + direction * radius * 4.5  # room for parts that swing out
    cam.rotation_euler = (centre - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.lens = 50
    scn.camera = cam
    written = []
    for clip, (end, _) in clips.items():
        arm.animation_data.action = bpy.data.actions[clip]
        for frame in (0, end // 2, end):
            scn.frame_set(frame)
            path = os.path.join(out_dir, f"{clip}_f{frame:03d}.png")
            scn.render.filepath = path
            bpy.ops.render.render(write_still=True)
            written.append(path)
    arm.animation_data.action = None
    bpy.data.objects.remove(cam, do_unlink=True)
    return written


def main():
    a = parse_args()
    if not os.path.isfile(a.input):
        fail(f"input not found: {a.input}")
    if a.name != a.name.lower() or " " in a.name:
        fail("--name: use lower case without spaces (it becomes the model and bone names)")
    load(os.path.abspath(a.input))
    for o in list(bpy.data.objects):
        if o.type == "ARMATURE":
            fail(f"the input already has an armature ({o.name}); animate it with animate_bones.py instead")
    ignore = patterns(a.ignore)
    for o in list(bpy.data.objects):
        if matches(o.name, ignore):
            bpy.data.objects.remove(o, do_unlink=True)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if not meshes:
        fail("no mesh parts in the input")
    names = [m.name for m in meshes]

    spec = animate_bones.load_spec(a.anim) if a.anim else None
    if a.movable:
        pats = patterns(a.movable)
        movable = {m for m in meshes if matches(m.name, pats)}
    elif spec:
        keyed = {b for c in spec["clips"].values() for b in (c.get("keys") or {})}
        movable = {m for m in meshes if m.name in keyed}
        unknown = keyed - set(names) - {f"{a.name}_root"}
        if unknown:
            fail(f"--anim keys parts that do not exist: {', '.join(sorted(unknown))} (parts: {', '.join(sorted(names))})")
    else:
        movable = set(meshes)
    if len(movable) + 1 > MAX_BONES:
        fail(f"{len(movable) + 1} bones is too many for a prop (max {MAX_BONES}); narrow --movable")

    arm, bone_of = build_armature(a.name, meshes, movable)
    skin(arm, meshes, bone_of)
    softened = soften(arm, meshes, bone_of, patterns(a.soft)) if a.soft else []
    problems = check_weights(arm, meshes)

    clips = animate_bones.apply_spec(arm, spec) if spec else {}
    previews = render_clip_frames(arm, clips, os.path.abspath(a.preview), meshes) if a.preview and clips else []

    out = os.path.abspath(a.output)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    if a.glb:
        bpy.ops.export_scene.gltf(filepath=os.path.abspath(a.glb), export_format="GLB",
                                  export_animations=True, export_animation_mode="ACTIONS",
                                  export_skins=True)

    print("RIG")
    print(f"armature: {arm.name}  bones: {len(arm.data.bones)}")
    for b in arm.data.bones:
        parent = b.parent.name if b.parent else "-"
        h = b.head_local
        print(f"  bone {b.name}  parent {parent}  pivot ({h.x:.3f}, {h.y:.3f}, {h.z:.3f})")
    for m in meshes:
        print(f"  part {m.name} -> bone {bone_of[m]}  ({len(m.data.polygons)} faces)")
    if softened:
        print(f"soft (bend) weights: {', '.join(softened)}")
    for p in previews:
        print(f"preview: {p}")
    print(f"wrote: {out}")
    if a.glb:
        print(f"wrote: {os.path.abspath(a.glb)}")
    for pr in problems:
        print(f"problem: {pr}")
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
