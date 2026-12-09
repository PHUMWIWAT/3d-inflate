"""Particle attach points: empties in the model that say where a particle effect (PTFX) sits on it.
They are read into a small JSON file that scripts/export/fivem_ptfx_resource.py turns into a FiveM
resource which plays the effects on every copy of the model in game. See docs/15.

An attach point is an EMPTY whose name starts with "ptfx" (ptfx_steam, PTFX.flame, ptfx smoke).
    position   where the effect plays, relative to the model origin (bottom centre for props,
               the grip for weapons), or to its bone when the empty is parented to a bone
    rotation   the empty's +Z (draw it as Single Arrow) is the effect's up direction
    custom properties (all optional; in a .glb they travel as glTF "extras"):
        effect    particle effect name (the ParticleEffectRule in Catalyst)  [else --effect]
        dict      particle dictionary (.ypt name, or a game one like "core")  [else --dict]
        scale     size multiplier (also multiplied by the empty's own uniform scale)
        loop      1 = looped effect (default), 0 = one-shot replayed every `interval` ms
        interval  one-shot repeat time in ms (default 2000)
        range     metres from the player within which the effect plays (default 50)
        color     "#rrggbb" or [r, g, b] 0-1 tint (looped only)
        alpha     0-1 (looped only)
        ped_bone  GTA ped bone id (e.g. 57005 right hand) for target ped/player
        evo_<name> evolution value 0-1 set on start, e.g. evo_heat = 0.7 (looped only)

In a build script (inside Blender):
    sys.path.insert(0, "<skill>/scripts/blender"); import ptfx_points
    ptfx_points.add_point("steam", (0, 0.1, 1.2), effect="myfx_steam", dict_name="myfx")

From the command line:
    blender -b -P scripts/blender/ptfx_points.py -- --input out/brew.glb --model brew_station \
        --out out/brew_station.ptfx.json [--target object|vehicle|ped|weapon] [--dict myfx]
sollumz_export_ydr.py writes the same file automatically when the input has ptfx empties.

Exit code: 0 = written, 1 = no attach points found, 2 = error.
"""

import json
import math
import os
import re
import sys

import bpy

FORMAT = "3d-inflate-ptfx/1"
TARGETS = ("object", "vehicle", "ped", "weapon")
NAME = re.compile(r"^ptfx(?:[._ \-]+(.*))?$", re.IGNORECASE)


def _base_name(name):
    return re.sub(r"\.\d{3}$", "", name)  # Blender's duplicate suffix .001


def is_point(ob):
    return ob.type == "EMPTY" and NAME.match(_base_name(ob.name)) is not None


def add_point(name, location, effect=None, dict_name=None, rotation=(0.0, 0.0, 0.0), parent=None, bone=None,
              size=0.15, **props):
    """Create an attach-point empty (Single Arrow, +Z = effect up).
    location (metres) and rotation (degrees, XYZ) are in model space: world space, or the parent
    armature's space when parent is given. parent + bone: the point follows that bone."""
    from mathutils import Euler, Matrix, Vector
    ob = bpy.data.objects.new(f"ptfx_{name}", None)
    ob.empty_display_type = "SINGLE_ARROW"
    ob.empty_display_size = size
    bpy.context.scene.collection.objects.link(ob)
    want = (Matrix.Translation(Vector(location))
            @ Euler([math.radians(r) for r in rotation], "XYZ").to_matrix().to_4x4())
    if parent is not None:
        want = parent.matrix_world @ want
        ob.parent = parent
        if bone:
            ob.parent_type = "BONE"
            ob.parent_bone = bone
        bpy.context.view_layer.update()
    ob.matrix_world = want
    if effect:
        ob["effect"] = effect
    if dict_name:
        ob["dict"] = dict_name
    for k, v in props.items():
        ob[k] = v
    return ob


def _colour(v):
    if v is None:
        return None
    if isinstance(v, str):
        s = v.strip()
        if re.fullmatch(r"#[0-9a-fA-F]{6}", s):
            return [round(int(s[i:i + 2], 16) / 255, 4) for i in (1, 3, 5)]
        raise ValueError(f"color '{v}': use #rrggbb or [r, g, b] 0-1")
    vals = [float(x) for x in v]
    if len(vals) < 3:
        raise ValueError(f"color {vals}: need 3 numbers")
    if max(vals[:3]) > 1.0:  # 0-255 given
        vals = [x / 255 for x in vals]
    return [round(min(max(x, 0.0), 1.0), 4) for x in vals[:3]]


def _prop(ob, key, default=None):
    v = ob.get(key, default)
    if hasattr(v, "to_list"):
        v = v.to_list()
    elif hasattr(v, "to_dict"):
        v = v.to_dict()
    return v


def collect(objects=None, model=None, target="object", default_dict=None, default_effect=None):
    """Read every attach-point empty into the ptfx JSON structure. Raises ValueError on bad data."""
    objects = list(objects if objects is not None else bpy.data.objects)
    bpy.context.view_layer.update()
    points = []
    for ob in sorted((o for o in objects if is_point(o)), key=lambda o: o.name):
        m = NAME.match(_base_name(ob.name))
        label = re.sub(r"[^a-z0-9_]+", "_", (m.group(1) or "point").strip().lower())
        taken = {q["label"] for q in points}
        base, n = label, 2
        while label in taken:
            label, n = f"{base}_{n}", n + 1
        mw = ob.matrix_world.copy()
        bone = None
        if ob.parent is not None and ob.parent_type == "BONE" and ob.parent_bone:
            arm = ob.parent
            ref = arm.matrix_world @ arm.data.bones[ob.parent_bone].matrix_local
            local = ref.inverted() @ mw
            bone = ob.parent_bone
        else:
            local = mw
        loc, rot, scl = local.decompose()
        eul = rot.to_euler("XYZ")
        effect = _prop(ob, "effect", default_effect)
        dict_name = _prop(ob, "dict", default_dict)
        if not effect:
            raise ValueError(f"{ob.name}: no effect name (custom property 'effect' or --effect)")
        if not dict_name:
            raise ValueError(f"{ob.name}: no particle dictionary (custom property 'dict' or --dict)")
        p = {
            "label": label,
            "dict": str(dict_name),
            "effect": str(effect),
            "offset": [round(v, 4) + 0.0 for v in loc],          # + 0.0 turns -0.0 into 0.0
            "rotation": [round(math.degrees(v), 2) + 0.0 for v in eul],
            "scale": round(float(_prop(ob, "scale", 1.0)) * (sum(scl) / 3), 4),
            "loop": bool(int(_prop(ob, "loop", 1))),
        }
        if bone:
            p["bone"] = bone
        for key, cast in (("interval", int), ("range", float), ("alpha", float), ("ped_bone", int)):
            v = _prop(ob, key)
            if v is not None:
                p[key] = cast(v)
        c = _colour(_prop(ob, "color"))
        if c:
            p["color"] = c
        evo = {k[4:]: round(float(ob[k]), 4) for k in ob.keys() if k.startswith("evo_")}
        if evo:
            p["evolutions"] = evo
        points.append(p)
    return {"format": FORMAT, "model": model, "target": target, "attachments": points}


def write(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2)
        f.write("\n")


def summary(data):
    lines = []
    for p in data["attachments"]:
        where = f"bone {p['bone']} " if "bone" in p else ""
        o = p["offset"]
        lines.append(f"ptfx point {p['label']}: {p['dict']}/{p['effect']} at {where}"
                     f"({o[0]:.3f}, {o[1]:.3f}, {o[2]:.3f}) rot {tuple(p['rotation'])} scale {p['scale']:g}"
                     f"{'' if p['loop'] else ' one-shot'}")
    return lines


def _main():
    import argparse
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser(prog="blender -b -P ptfx_points.py --")
    ap.add_argument("--input", required=True, help=".blend, .glb or .gltf holding ptfx empties")
    ap.add_argument("--model", required=True, help="model name in game (the .ydr / archetype name, or a "
                    "vehicle, ped or weapon model name)")
    ap.add_argument("--out", required=True, help="JSON file to write (<model>.ptfx.json)")
    ap.add_argument("--target", choices=TARGETS, default="object",
                    help="what the model is in game: object (prop, default), vehicle, ped or weapon")
    ap.add_argument("--dict", help="default particle dictionary for points without a 'dict' property")
    ap.add_argument("--effect", help="default effect for points without an 'effect' property")
    a = ap.parse_args(argv)
    path = os.path.abspath(a.input)
    ext = os.path.splitext(path)[1].lower()
    if not os.path.isfile(path):
        print(f"ERROR: input not found: {path}", file=sys.stderr)
        sys.exit(2)
    if ext == ".blend":
        bpy.ops.wm.open_mainfile(filepath=path)
    elif ext in (".glb", ".gltf"):
        for ob in list(bpy.data.objects):
            bpy.data.objects.remove(ob, do_unlink=True)
        bpy.ops.import_scene.gltf(filepath=path)
    else:
        print(f"ERROR: unsupported input {ext} (use .blend, .glb or .gltf)", file=sys.stderr)
        sys.exit(2)
    try:
        data = collect(model=a.model, target=a.target, default_dict=a.dict, default_effect=a.effect)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(2)
    if not data["attachments"]:
        print("no ptfx attach points (empties named ptfx_*) found")
        sys.exit(1)
    write(a.out, data)
    for line in summary(data):
        print(line)
    print(f"wrote {os.path.abspath(a.out)} ({len(data['attachments'])} point(s))")


if __name__ == "__main__":
    _main()
