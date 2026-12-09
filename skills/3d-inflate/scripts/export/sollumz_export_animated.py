"""Export a rigged, animated model for FiveM with Sollumz: a skinned .ydr (with its skeleton), a clip
dictionary (.ycd.xml, every action = one clip) and a .ytyp whose archetype points at the clip
dictionary. Or, with --ycd-only, just the clip dictionary for an existing skeleton (a GTA V ped).

Run with Blender (Sollumz add-on enabled, with its dependencies):

    blender -b -P scripts/export/sollumz_export_animated.py -- --input out/chest_rig.blend \
        --name treasure_chest --resource out/anim_props --test-command
    blender -b -P scripts/export/sollumz_export_animated.py -- --input out/ped_anims.blend \
        --ycd-only --dict my_emotes --out out/emotes

--input        .blend with one armature (or pass --armature), meshes skinned to it, and actions
               (rig_parts.py + animate_bones.py make one; a ped imported with Sollumz works too)
--name         drawable / archetype name (prop mode)
--dict         clip dictionary name (default: --name). In game: RequestAnimDict('<dict>')
--clips        comma-separated action names to export (default: every action that keys pose bones)
--ycd-only     write only the clip dictionary (animations for a game skeleton, e.g. a ped)
--out DIR / --resource DIR   as in sollumz_export_ydr.py; --resource also writes fxmanifest.lua
--collision mesh|none        a static mesh bound of the rest pose (default mesh)
--autoplay CLIP  with --resource: add client_anim_auto.lua, which loops CLIP on every copy of the prop
               near the player (spawned, map-placed or streamed), each at a random point of the loop.
               For idles that should always run (a swinging sign, a turning fan, a swaying lantern)
--emissive / --emissive-shader / --emissive-strength   glowing materials, as in sollumz_export_ydr.py
--light point|spot (+ --light-*, --corona)   a real light that lights the surroundings, as in
               sollumz_export_ydr.py; --light-bone auto makes it follow the bone that moves the glow;
               --light-each island|bone (+ --light-max N) puts one light on every glowing piece,
               each following its own bone (e.g. every apple on a tree)

Sollumz 2.9 writes clip dictionaries only as CodeWalker XML (<dict>.ycd.xml). FiveM streams
binary .ycd: convert it with CodeWalker (RPF Explorer > Import XML, or
scripts/export/codewalker_xml_to_binary.ps1). The script says so at the end; until then the
resource has the .ydr and .ytyp but the clips will not load.

Bone IDs: Sollumz hashes each bone name into its tag (the root bone is 0); a skeleton imported
from the game keeps its own tags. Animations play only on a skeleton with the same bone tags.
Exit code: 0 = exported and verified, 1 = exported with problems, 2 = error.
The Blender user preferences are never saved.
"""

import argparse
import math
import os
import shutil
import sys
import tempfile
import time

import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sollumz_export_ydr as base  # noqa: E402  (shared material / ytyp / manifest helpers)
import sollumz_lights as lights  # noqa: E402

SOLLUMZ = base.SOLLUMZ
TEMPLATE_ANIM_TEST = os.path.join(os.path.dirname(base.TEMPLATE_MANIFEST), "client_anim_test.lua")
TEMPLATE_ANIM_AUTO = os.path.join(os.path.dirname(base.TEMPLATE_MANIFEST), "client_anim_auto.lua")
ANIM_FLAGS = ("RotX", "RotY", "RotZ", "TransX", "TransY", "TransZ", "ScaleX", "ScaleY", "ScaleZ")


def fail(msg, code=2):
    base.fail(msg, code)


def sz(module):
    return sys.modules[f"{SOLLUMZ}.{module}"]


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser(prog="sollumz_export_animated.py", description=__doc__.split("\n")[0])
    p.add_argument("--input", required=True)
    p.add_argument("--name")
    p.add_argument("--dict")
    p.add_argument("--clips", default="")
    p.add_argument("--armature")
    p.add_argument("--ycd-only", action="store_true")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--out")
    g.add_argument("--resource")
    p.add_argument("--ytyp")
    p.add_argument("--collision", choices=("mesh", "none"), default="mesh")
    p.add_argument("--collision-material", default="WOOD_SOLID_MEDIUM")
    p.add_argument("--lod-dist", type=float, default=100.0)
    p.add_argument("--texture-size", type=int, default=1024)
    p.add_argument("--gen", choices=("gen8", "gen9", "both"), default="gen8")
    p.add_argument("--xml", action="store_true", help="also write CodeWalker XML of the .ydr/.ytyp")
    p.add_argument("--test-command", action="store_true",
                   help="with --resource: add client_anim_test.lua (/animprop, /playanim)")
    p.add_argument("--keep-blend")
    p.add_argument("--autoplay", help="with --resource: loop this clip on every copy of the prop (client_anim_auto.lua)")
    p.add_argument("--emissive", default="none",
                   help="glowing materials: none, all, auto (materials with emission in the source) "
                        "or comma-separated material names (as sollumz_export_ydr.py)")
    p.add_argument("--emissive-shader", choices=sorted(base.EMISSIVE_SHADERS), default="emissive")
    p.add_argument("--emissive-strength", type=float, help="emissiveMultiplier 0-16")
    lights.add_args(p, animated=True)
    a = p.parse_args(argv)
    lights.validate(p, a)
    if not a.ycd_only and not a.name:
        p.error("--name is required (or use --ycd-only)")
    a.dict = (a.dict or a.name or "").lower()
    if not a.dict or " " in a.dict:
        p.error("--dict: give a clip dictionary name without spaces")
    if a.name and (a.name != a.name.lower() or " " in a.name):
        p.error("--name: use lower case without spaces")
    if a.autoplay and (not a.resource or a.ycd_only):
        p.error("--autoplay needs --resource (and a prop, not --ycd-only)")
    return a


def find_armature(name):
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if name:
        ob = bpy.data.objects.get(name)
        if ob is None or ob.type != "ARMATURE":
            fail(f"armature '{name}' not found")
        return ob
    if len(arms) != 1:
        fail(f"expected one armature, found {len(arms)} ({', '.join(o.name for o in arms)}); pass --armature")
    return arms[0]


def bone_actions(arm, wanted):
    """Actions that key this armature's pose bones."""
    fcurves = sz("tools.animationhelper").action_fcurves
    bones = set(arm.data.bones.keys())
    found, skipped = [], []
    for act in bpy.data.actions:
        if wanted and act.name not in wanted:
            continue
        paths = [fc.data_path for fc in fcurves(act)]
        hits = [p for p in paths if p.startswith('pose.bones["') and p.split('"')[1] in bones]
        (found if hits else skipped).append(act)
    if wanted:
        missing = set(wanted) - {a.name for a in found}
        if missing:
            fail(f"--clips not found or not keying this armature: {', '.join(sorted(missing))}")
    return found, skipped


def skinned_meshes(arm):
    out = []
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        if any(m.type == "ARMATURE" and m.object == arm for m in o.modifiers) or o.parent == arm:
            out.append(o)
    return out


def join_skinned(meshes, name):
    bpy.ops.object.select_all(action="DESELECT")
    for m in meshes:
        if m.data.users > 1:
            m.data = m.data.copy()
        m.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.name = name
    return ob


def make_skinned_drawable(arm, ob, name, collision, collision_material):
    """The armature becomes the drawable (as Sollumz imports skinned .ydr), the mesh its model."""
    ST = sz("sollumz_properties").SollumType
    dh = sz("tools.drawablehelper")
    arm.matrix_world = Matrix.Identity(4)
    arm.name = name
    arm.sollum_type = ST.DRAWABLE
    for b in arm.data.bones:
        moving = b.parent is not None
        b.bone_properties.flags.clear()
        if moving:  # let the animation drive rotation and translation of every non-root bone
            for f in ANIM_FLAGS:
                b.bone_properties.flags.add().name = f
    mw = ob.matrix_world.copy()
    ob.parent = arm
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.matrix_world = mw
    dh.convert_obj_to_model(ob)
    ob.name = f"{name}.model"
    if collision == "mesh":
        bh = sz("tools.boundhelper")
        dup = sz("tools.blenderhelper").duplicate_object(ob)
        for m in list(dup.modifiers):
            dup.modifiers.remove(m)
        dup.vertex_groups.clear()
        dup.parent = None
        dup.matrix_world = mw
        comp = bh.convert_obj_to_composite(dup, ST.BOUND_GEOMETRYBVH, bpy.context.scene.sz_default_flag_preset_name)
        comp.parent = arm
        comp.name = f"{name}.col"
        base.set_collision_material(arm, collision_material)
    return arm


def build_clip_dictionary(arm, actions, dict_name):
    ST = sz("sollumz_properties").SollumType
    ycdi = sz("ycd.ycdimport")
    cd, clips_obj, anims_obj = ycdi.create_clip_dictionary_template(dict_name)
    cd.name = dict_name
    ah = sz("tools.animationhelper")
    lines = []
    for act in actions:
        clip = act.name.lower().replace(" ", "_")
        anim = ycdi.create_anim_obj(ST.ANIMATION)
        anim.name = f"{clip}_anim"
        anim.parent = anims_obj
        ap = anim.animation_properties
        ap.target_id_type = "ARMATURE"
        ap.target_id = arm.data
        ap.action = act
        ap.hash = f"{clip}_anim"
        c = ycdi.create_anim_obj(ST.CLIP)
        c.name = clip
        c.parent = clips_obj
        cp = c.clip_properties
        cp.hash = clip
        cp.name = f"{clip}.clip"
        frames = ah.get_action_duration_frames(act)
        secs = ah.get_action_duration_secs(act)
        cp.duration = secs
        ca = cp.animations.add()
        ca.animation = anim
        ca.start_frame = 0.0
        ca.end_frame = frames
        lines.append(f"clip {clip}: {frames:g} frames, {secs:.2f} s, "
                     f"{ah.get_action_export_frame_count(act)} exported frames")
    return cd, lines


def stage_and_copy(stage, out_dir):
    written = []
    for root, _, files in os.walk(stage):
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), stage)
            dst = os.path.join(out_dir, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(os.path.join(root, f), dst)
            written.append(dst)
    return written


def read_back_ycd(path):
    """Import the .ycd.xml with Sollumz; return (clips, animations)."""
    base.clear_scene()
    before = set(bpy.data.objects)
    r = bpy.ops.sollumz.import_assets(directory=os.path.dirname(path), files=[{"name": os.path.basename(path)}])
    new = [o for o in bpy.data.objects if o not in before]
    clips = sorted(o.clip_properties.hash for o in new if o.sollum_type == "sollumz_clip")
    anims = [o for o in new if o.sollum_type == "sollumz_animation"]
    return "FINISHED" in r, clips, len(anims)


def read_back_ydr(path):
    """Import the .ydr; return (ok, bones, skinned tris)."""
    base.clear_scene()
    before = set(bpy.data.objects)
    r = bpy.ops.sollumz.import_assets(directory=os.path.dirname(path), files=[{"name": os.path.basename(path)}])
    new = [o for o in bpy.data.objects if o not in before]
    bones = sum(len(o.data.bones) for o in new if o.type == "ARMATURE")
    tris = 0
    for o in new:
        if o.type == "MESH" and o.sollum_type == "sollumz_drawable_model":
            o.data.calc_loop_triangles()
            tris += len(o.data.loop_triangles)
    return "FINISHED" in r, bones, tris


def write_autoplay(resource, model, dict_name, clip):
    """client_anim_auto.lua: one row per prop; rows of other props already in the file are kept."""
    path = os.path.join(resource, "client_anim_auto.lua")
    rows = {}
    if os.path.isfile(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("{ model = "):
                    rows[line.split('"')[1]] = line
    rows[model] = f'{{ model = "{model}", dict = "{dict_name}", clip = "{clip}" }},'
    with open(TEMPLATE_ANIM_AUTO, encoding="utf-8") as f:
        text = f.read().replace("{{ROWS}}", "\n".join("    " + r for _, r in sorted(rows.items())))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def write_manifest(resource, test_command, autoplay=None):
    """fxmanifest.lua from the prop template, plus the anim client scripts that are in the folder.
    The manifest is rewritten: run fivem_ptfx_resource.py into the same folder afterwards to add
    particle effects to this resource."""
    ytyps = base.write_manifest(resource, False)
    test = os.path.join(resource, "client_anim_test.lua")
    if test_command:
        shutil.copy2(TEMPLATE_ANIM_TEST, test)
    if autoplay:
        write_autoplay(resource, *autoplay)
    path = os.path.join(resource, "fxmanifest.lua")
    for script in ("client_anim_auto.lua", "client_anim_test.lua"):
        if os.path.isfile(os.path.join(resource, script)):
            with open(path, encoding="utf-8") as f:
                text = f.read()
            if script not in text:
                with open(path, "a", encoding="utf-8", newline="\n") as f:
                    f.write(f"client_script '{script}'\n")
    return ytyps


def main():
    a = parse_args()
    t0 = time.time()
    base.check_sollumz()
    if not os.path.isfile(a.input):
        fail(f"input not found: {a.input}")
    out_dir = os.path.join(os.path.abspath(a.resource), "stream") if a.resource else os.path.abspath(a.out)
    os.makedirs(out_dir, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.input))
    arm = find_armature(a.armature)
    wanted = [c.strip() for c in a.clips.split(",") if c.strip()]
    actions, skipped = bone_actions(arm, wanted)
    skipped = [s.name for s in skipped]
    arm_name, n_bones = arm.name, len(arm.data.bones)  # the read-back clears the scene
    if not actions:
        fail(f"no action keys the bones of armature '{arm.name}'")
    fps = bpy.context.scene.render.fps / bpy.context.scene.render.fps_base
    if arm.animation_data:
        arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)

    problems, notes = [], []
    work = tempfile.mkdtemp(prefix="sz_anim_")
    ydr = ytyp = manifest = None
    written = []
    tris_in = 0
    try:
        if not a.ycd_only:
            meshes = skinned_meshes(arm)
            if not meshes:
                fail(f"no mesh is skinned to armature '{arm.name}' (use --ycd-only for animations alone)")
            ob = join_skinned(meshes, a.name)
            tris_in = sum(len(p.vertices) - 2 for p in ob.data.polygons)
            mats = list(ob.data.materials)
            light_plan = lights.plan(ob, a, base.pick_emissive(mats, a.emissive) if mats else set(),
                                     base.emission_color, base.base_color_image)
            notes += light_plan["notes"] if light_plan else []
            notes += base.prepare_materials(ob, a.name, work, 1 << int(math.log2(max(4, a.texture_size))),
                                            emissive=a.emissive, emissive_shader=a.emissive_shader,
                                            emissive_strength=a.emissive_strength)
            base.fix_mesh_attributes(ob)
            drawable = make_skinned_drawable(arm, ob, a.name, a.collision, a.collision_material)
            notes += lights.add(drawable, light_plan, a)
            ytyp_name = a.ytyp or a.name
            arch = base.make_ytyp(drawable, ytyp_name, a.lod_dist)
            arch.clip_dictionary = a.dict
            arch.flags.flag10 = True  # "Has Anim (YCD)"
        cd, clip_lines = build_clip_dictionary(arm, actions, a.dict)
        notes += clip_lines
        if a.keep_blend:
            bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.keep_blend), copy=True)

        stage = os.path.join(work, "export")
        os.makedirs(stage)
        if not base.export(stage, a.gen, a.xml):
            fail("Sollumz export failed (see the log above)")
        written = stage_and_copy(stage, out_dir)
        gen_dir = "gen8" if a.gen == "both" else ""
        ycd = os.path.join(out_dir, gen_dir, f"{a.dict}.ycd.xml")
        if not os.path.isfile(ycd):
            ycd = next((w for w in written if w.endswith(".ycd.xml")), ycd)
        if not os.path.isfile(ycd):
            problems.append(f"missing output {a.dict}.ycd.xml")
        else:
            ok, clips_back, n_anims = read_back_ycd(ycd)
            want = sorted(act.name.lower().replace(" ", "_") for act in actions)
            notes.append(f"read-back ycd: {'ok' if ok else 'FAILED'}, clips: {', '.join(clips_back) or 'none'}, "
                         f"animations: {n_anims}")
            if not ok or clips_back != want:
                problems.append(f"clip dictionary read-back mismatch (want {', '.join(want)})")
        if not a.ycd_only:
            ydr = os.path.join(out_dir, gen_dir, f"{a.name}.ydr")
            ytyp = os.path.join(out_dir, gen_dir, f"{(a.ytyp or a.name)}.ytyp")
            for path in (ydr, ytyp):
                if not os.path.isfile(path):
                    problems.append(f"missing output {path}")
            if os.path.isfile(ydr):
                ok, bones_back, tris_back = read_back_ydr(ydr)
                notes.append(f"read-back ydr: {'ok' if ok else 'FAILED'}, {bones_back} bones, {tris_back} tris")
                lights_back = lights.read_back()
                if lights_back:
                    notes.append(f"read-back lights: {'; '.join(lights_back)}")
                elif a.light != "none":
                    problems.append("no light found in the read-back .ydr")
                if not ok:
                    problems.append("Sollumz could not read the .ydr back")
                if bones_back != n_bones:
                    problems.append(f"read-back skeleton has {bones_back} bones, the rig has {n_bones}")
                if tris_back != tris_in:
                    problems.append(f"read-back triangle count {tris_back} differs from input {tris_in}")
        if a.autoplay and a.autoplay not in [act.name for act in actions]:
            problems.append(f"--autoplay {a.autoplay}: no such clip (clips: {', '.join(act.name for act in actions)})")
        manifest = write_manifest(os.path.abspath(a.resource), a.test_command,
                                  (a.name, a.dict, a.autoplay) if a.autoplay else None)             if a.resource and not a.ycd_only else None
    finally:
        shutil.rmtree(work, ignore_errors=True)

    print("SOLLUMZ ANIMATED EXPORT")
    print(f"input: {a.input}  armature: {arm_name} ({n_bones} bones)  fps: {fps:g}")
    print(f"mode: {'clip dictionary only' if a.ycd_only else 'skinned drawable + clip dictionary + ytyp'}"
          f"  dict: {a.dict}" + (f"  model: {a.name}  tris: {tris_in}" if not a.ycd_only else ""))
    for name in skipped:
        print(f"note: action {name} skipped (does not key this armature's bones)")
    for n in notes:
        print(n)
    for w in sorted(written):
        print(f"wrote: {w}  ({os.path.getsize(w):,} bytes)")
    if manifest is not None:
        print(f"wrote: {os.path.join(os.path.abspath(a.resource), 'fxmanifest.lua')}  (ytyps: {', '.join(manifest)})")
    print(f"next: convert {a.dict}.ycd.xml to a binary {a.dict}.ycd with CodeWalker and put it in "
          f"{'stream/' if a.resource else 'the resource stream/ folder'} (references/rigging-animation.md, YCD to binary)")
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
