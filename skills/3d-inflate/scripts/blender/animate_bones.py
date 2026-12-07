"""Key bone animations from a JSON spec: one Blender action per clip, ready for the YCD export.

Works on any armature: a prop rig made by rig_parts.py, or a game skeleton (a GTA V ped imported
with Sollumz). Run with Blender:

    blender -b -P scripts/blender/animate_bones.py -- --input out/chest_rig.blend \
        --spec anims/chest.json --output out/chest_rig.blend

Spec (JSON):

    {
      "fps": 30,
      "clips": {
        "lid_open":  {"end": 30, "keys": {"chest_lid": [[0, {"rot": [0, 0, 0]}], [30, {"rot": [-100, 0, 0]}]]}},
        "lid_close": {"end": 30, "keys": {"chest_lid": [[0, {"rot": [-100, 0, 0]}], [30, {"rot": [0, 0, 0]}]]}},
        "idle_bob":  {"end": 60, "interp": "BEZIER", "cycle": true,
                      "keys": {"chest_body": [[0, {"loc": [0, 0, 0]}], [30, {"loc": [0, 0, 0.03]}]]}}
      }
    }

- Clip names become action names, and later the clip and animation names in the .ycd (lower case,
  no spaces). Bone names must exist in the armature (case sensitive).
- "rot": degrees about the MODEL axes (X right, Y back, Z up for a prop that faces -Y), around the
  bone's head (the part's pivot). It is converted to the bone's local quaternion, so you never need
  to know which way the bone points. A child bone turns with its parent, as in the game.
- "loc": metres along the model axes, from the rest position.
- "scale": [x, y, z] factors along the model axes (1 = rest), for squash and stretch. The part
  scales around its pivot and its child parts scale with it. Only bones that have a "scale" in a
  clip get scale keys (a BoneScale track in the .ycd). Exact for bones made by rig_parts.py, which
  are aligned with the model axes; for other bones each factor goes to the nearest local axis.
- A bone keyed in one clip and not another stays at rest in the other.
- "end": last frame (the clip lasts end / fps seconds). Start is always frame 0.
- "interp": LINEAR (default), BEZIER or CONSTANT. "cycle": true copies frame 0 onto "end" for
  every keyed bone, so a looping clip has no pop.

The armature is the only one in the file, or pass --armature NAME. Existing actions with the same
name are replaced; other actions are kept. All actions get a fake user so they survive saving.
Exit code: 0 = written, 2 = error. The Blender user preferences are never saved.
"""

import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Euler, Quaternion, Vector

INTERP = {"LINEAR", "BEZIER", "CONSTANT"}


def fail(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.stdout.flush()
    sys.exit(code)


def parse_args(argv=None):
    argv = sys.argv[sys.argv.index("--") + 1:] if argv is None and "--" in sys.argv else (argv or [])
    p = argparse.ArgumentParser(prog="animate_bones.py", description=__doc__.split("\n")[0])
    p.add_argument("--input", required=True, help=".blend with an armature")
    p.add_argument("--spec", required=True, help="animation spec JSON")
    p.add_argument("--output", help=".blend to write (default: overwrite --input)")
    p.add_argument("--armature", help="armature object name (default: the only one)")
    return p.parse_args(argv)


def find_armature(name=None):
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    if name:
        ob = bpy.data.objects.get(name)
        if ob is None or ob.type != "ARMATURE":
            fail(f"armature '{name}' not found (armatures: {', '.join(o.name for o in arms) or 'none'})")
        return ob
    if len(arms) != 1:
        fail(f"expected one armature, found {len(arms)} ({', '.join(o.name for o in arms)}); pass --armature")
    return arms[0]


def load_spec(path):
    with open(path, encoding="utf-8") as f:
        spec = json.load(f)
    if not isinstance(spec.get("clips"), dict) or not spec["clips"]:
        fail("spec has no 'clips'")
    return spec


def clip_name_ok(name):
    return name == name.lower() and " " not in name and name.isascii()


def model_to_local_quat(bone, rot_deg):
    """Rotation about the model axes (degrees XYZ) -> the bone's local pose quaternion."""
    b = bone.matrix_local.to_3x3()
    r = Euler([math.radians(v) for v in rot_deg], "XYZ").to_matrix()
    return (b.inverted() @ r @ b).to_quaternion()


def model_to_local_loc(bone, loc):
    return bone.matrix_local.to_3x3().inverted() @ Vector(loc)


def model_to_local_scale(bone, scale):
    """Scale factors along the model axes -> the bone's local axes (nearest axis match)."""
    b = bone.matrix_local.to_3x3()
    out = []
    for i in range(3):
        axis = b.col[i]
        j = max(range(3), key=lambda k: abs(axis[k]))
        out.append(float(scale[j]))
    return Vector(out)


def apply_spec(arm, spec, log=print):
    """Create one action per clip on `arm`. Returns {clip: (end_frame, [bones])}."""
    scn = bpy.context.scene
    fps = int(spec.get("fps", 30))
    scn.render.fps = fps
    scn.render.fps_base = 1.0
    if arm.animation_data is None:
        arm.animation_data_create()
    made = {}
    for clip, c in spec["clips"].items():
        if not clip_name_ok(clip):
            fail(f"clip name '{clip}': use lower case ASCII without spaces (it becomes the in-game clip name)")
        end = int(c.get("end", 0))
        if end <= 0:
            fail(f"clip '{clip}': 'end' must be a frame number > 0")
        interp = str(c.get("interp", "LINEAR")).upper()
        if interp not in INTERP:
            fail(f"clip '{clip}': interp must be one of {', '.join(sorted(INTERP))}")
        keys = c.get("keys") or {}
        if not keys:
            fail(f"clip '{clip}' has no keys")
        old = bpy.data.actions.get(clip)
        if old is not None:
            bpy.data.actions.remove(old)
        act = bpy.data.actions.new(clip)
        act.use_fake_user = True
        arm.animation_data.action = act
        for pb in arm.pose.bones:  # start every clip from the rest pose
            pb.rotation_mode = "QUATERNION"
            pb.location = (0, 0, 0)
            pb.rotation_quaternion = (1, 0, 0, 0)
            pb.scale = (1, 1, 1)
        for bone_name, frames in keys.items():
            pb = arm.pose.bones.get(bone_name)
            if pb is None:
                fail(f"clip '{clip}': bone '{bone_name}' is not in armature '{arm.name}'")
            frames = sorted(([int(f), dict(v)] for f, v in frames), key=lambda x: x[0])
            if c.get("cycle") and frames[-1][0] != end:
                frames.append([end, dict(frames[0][1])])
            scaled = any("scale" in v for _f, v in frames)
            prev = None
            for frame, val in frames:
                if not 0 <= frame <= end:
                    fail(f"clip '{clip}', bone '{bone_name}': frame {frame} is outside 0..{end}")
                q = model_to_local_quat(pb.bone, val.get("rot", (0, 0, 0)))
                if prev is not None:
                    q.make_compatible(prev)  # shortest path, no flips between keys
                prev = q
                pb.rotation_quaternion = q
                pb.location = model_to_local_loc(pb.bone, val.get("loc", (0, 0, 0)))
                pb.keyframe_insert("rotation_quaternion", frame=frame)
                pb.keyframe_insert("location", frame=frame)
                if scaled:
                    pb.scale = model_to_local_scale(pb.bone, val.get("scale", (1, 1, 1)))
                    pb.keyframe_insert("scale", frame=frame)
        for fc in iter_fcurves(act):
            for kp in fc.keyframe_points:
                kp.interpolation = interp
        act.use_frame_range = True
        act.frame_start = 0
        act.frame_end = end
        made[clip] = (end, list(keys))
        log(f"clip {clip}: frames 0-{end} ({end / fps:.2f} s at {fps} fps), bones: {', '.join(keys)}")
    arm.animation_data.action = None
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)
    return made


def iter_fcurves(act):
    """F-curves of an action (Blender 5 layered actions and older flat ones)."""
    if hasattr(act, "layers") and act.layers:
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    yield from bag.fcurves
    elif hasattr(act, "fcurves"):
        yield from act.fcurves


def main():
    a = parse_args()
    if not os.path.isfile(a.input):
        fail(f"input not found: {a.input}")
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.input))
    arm = find_armature(a.armature)
    spec = load_spec(a.spec)
    made = apply_spec(arm, spec)
    out = os.path.abspath(a.output or a.input)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print(f"wrote: {out}  ({len(made)} clip(s) on armature {arm.name})")
    print("RESULT: OK")
    sys.stdout.flush()


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:  # pragma: no cover
        import traceback
        traceback.print_exc()
        fail(f"{type(e).__name__}: {e}")
