"""Build a FiveM resource that plays particle effects (PTFX) attached to models: props, vehicles,
peds (or every player) and held weapons. Plain Python 3.8+, no packages, no Blender.

    # attach points exported with the model (sollumz_export_ydr.py writes <prop resource>/ptfx/*.ptfx.json)
    python scripts/export/fivem_ptfx_resource.py --resource out/my_fx --ypt out/catalyst/myfx_legacy.ypt \
        --ypt out/catalyst/myfx_enhanced.ypt --points out/my_props/ptfx --depends my_props --test-command

    # quick attachments from the command line (no Blender), here with game effects from "core"
    python scripts/export/fivem_ptfx_resource.py --resource out/car_fx \
        --attach "vehicle:adder:core/veh_exhaust_afterburner#exhaust" \
        --attach "ped:player:core/ent_amb_torch_fire@0.1,0,0#57005*0.5"

--attach TARGET:MODEL:DICT/EFFECT[@x,y,z][~rx,ry,rz][#bone][*scale][!]
    TARGET  object | vehicle | ped | weapon       MODEL  model name (ped: 'player' = every player)
    #bone   entity bone name (vehicles: exhaust, wheel_lf, ...; animated props: your bone name),
            or a number = ped bone id (57005 right hand, 18905 left hand, 31086 head, 24818 spine)
    !       one-shot, replayed every 2 s, instead of looped
--ypt FILE  a Catalyst export. <name>_legacy.ypt -> stream/<name>.ypt, <name>_enhanced.ypt ->
            stream_enhanced/<name>.ypt, other names -> stream/ (Legacy). The dictionary name scripts
            use is <name> without the suffix, so one script works for both game builds.

Writes <resource>/fxmanifest.lua, config.lua, client.lua (templates/fivem/client_ptfx.lua),
client_ptfx_test.lua (--test-command), stream/ and stream_enhanced/. A resource folder that exists
is updated: those files are rewritten, other files are kept.

One resource for model + effects: point --resource at the prop resource that sollumz_export_ydr.py or
sollumz_export_animated.py wrote. Its fxmanifest.lua (made by another tool) is kept and the particle
scripts are added to it in a marked block; the .ypt goes into the same stream/. Run this after the
model export (the model export rewrites the manifest).

Dictionaries that no --ypt provides are assumed to be game ones ("core", "scr_..."), with a note.
In game: ensure the resource after the prop resource; /ptfx_debug shows the attach points.
See docs/15 and references/fivem-particles.md.

Exit code: 0 = written, 2 = error.
"""

import argparse
import glob
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.normpath(os.path.join(HERE, "..", "..", "templates", "fivem"))
FORMAT = "3d-inflate-ptfx/1"
TARGETS = ("object", "vehicle", "ped", "weapon")
NAME_RE = re.compile(r"^[A-Za-z0-9_\-]{1,63}$")
ATTACH_RE = re.compile(
    r"^(?P<target>[a-z]+):(?P<model>[^:]+):(?P<dict>[^/]+)/(?P<effect>[^@~#*!]+)"
    r"(?:@(?P<off>[^~#*!]+))?(?:~(?P<rot>[^#*!]+))?(?:#(?P<bone>[^*!]+))?(?:\*(?P<scale>[^!]+))?(?P<once>!)?$")


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(2)


def floats(text, n, what):
    try:
        v = [float(x) for x in text.split(",")]
    except ValueError:
        v = []
    if len(v) != n:
        fail(f"{what}: expected {n} comma-separated numbers, got '{text}'")
    return v


def parse_attach(spec):
    m = ATTACH_RE.match(spec.strip())
    if not m:
        fail(f"--attach '{spec}': expected TARGET:MODEL:DICT/EFFECT[@x,y,z][~rx,ry,rz][#bone][*scale][!]")
    att = {"target": m["target"], "model": m["model"], "dict": m["dict"], "effect": m["effect"].strip(),
           "offset": floats(m["off"], 3, "offset") if m["off"] else [0.0, 0.0, 0.0],
           "rotation": floats(m["rot"], 3, "rotation") if m["rot"] else [0.0, 0.0, 0.0],
           "scale": float(m["scale"]) if m["scale"] else 1.0, "loop": not m["once"]}
    if m["bone"]:
        bone = m["bone"].strip()
        if bone.isdigit():
            att["ped_bone"] = int(bone)
        else:
            att["bone"] = bone
    return att


def load_points(path):
    files = sorted(glob.glob(os.path.join(glob.escape(path), "*.ptfx.json"))) if os.path.isdir(path) else [path]
    if not files:
        fail(f"no *.ptfx.json files in {path}")
    out = []
    for f in files:
        try:
            with open(f, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError) as e:
            fail(f"{f}: {e}")
        if data.get("format") != FORMAT:
            fail(f"{f}: not a {FORMAT} file (format = {data.get('format')!r})")
        model, target = data.get("model"), data.get("target", "object")
        for p in data.get("attachments", []):
            att = dict(p)
            att.setdefault("model", model)
            att.setdefault("target", target)
            out.append((f, att))
    return out


def validate(att, where):
    for key in ("target", "model", "dict", "effect"):
        if not att.get(key):
            fail(f"{where}: missing '{key}'")
    if att["target"] not in TARGETS:
        fail(f"{where}: target '{att['target']}' is not one of {', '.join(TARGETS)}")
    if att["model"] == "player" and att["target"] != "ped":
        fail(f"{where}: model 'player' only works with target ped")
    for key in ("dict", "effect"):
        if not NAME_RE.match(att[key]):
            fail(f"{where}: {key} '{att[key]}' must be 1-63 characters of letters, digits, _ and -")
    for key in ("offset", "rotation"):
        v = att.get(key, [0, 0, 0])
        if len(v) != 3:
            fail(f"{where}: {key} needs 3 numbers")
    if "bone" in att and "ped_bone" in att:
        fail(f"{where}: give either bone (entity bone name) or ped_bone (ped bone id), not both")
    if "ped_bone" in att and att["target"] not in ("ped",):
        fail(f"{where}: ped_bone only works with target ped")
    if float(att.get("scale", 1.0)) <= 0:
        fail(f"{where}: scale must be > 0")


def lua(v, indent=0):
    pad = "    " * indent
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        f = float(v)
        return repr(round(f, 6)) if not f.is_integer() else f"{f:.1f}"
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, (list, tuple)):
        if all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in v):
            return "{ " + ", ".join(lua(x) for x in v) + " }"
        return "{\n" + "".join(f"{pad}    {lua(x, indent + 1)},\n" for x in v) + pad + "}"
    if isinstance(v, dict):
        items = []
        for k, x in v.items():
            key = k if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", k) else "[" + lua(k) + "]"
            items.append(f"{pad}    {key} = {lua(x, indent + 1)},\n")
        return "{\n" + "".join(items) + pad + "}"
    raise TypeError(f"cannot write {type(v).__name__} to Lua")


KEYS = ("target", "model", "dict", "effect", "offset", "rotation", "scale", "loop", "interval", "range",
        "bone", "ped_bone", "color", "alpha", "evolutions", "label")


def config_lua(atts, scan_ms, default_range, debug):
    rows = [{k: a[k] for k in KEYS if k in a} for a in atts]
    return ("-- Generated by 3d-inflate (scripts/export/fivem_ptfx_resource.py). Edit freely.\n"
            "-- One row per attach point; see the header of client.lua for the fields.\n"
            "Config = {\n"
            f"    ScanInterval = {int(scan_ms)},   -- ms between scans for matching entities\n"
            f"    DefaultRange = {float(default_range):.1f},  -- metres from the player\n"
            f"    Debug = {lua(debug)},          -- markers at attach points (also /ptfx_debug)\n"
            f"    Attachments = {lua(rows, 1)},\n"
            "}\n")


def ypt_plan(paths):
    """-> list of (src, folder, dict name)."""
    plan, seen = [], {}
    for p in paths:
        if not os.path.isfile(p):
            fail(f"--ypt not found: {p}")
        base = os.path.splitext(os.path.basename(p))[0]
        if not p.lower().endswith(".ypt"):
            fail(f"--ypt {p}: not a .ypt file")
        m = re.fullmatch(r"(.+)_(legacy|enhanced)", base, re.IGNORECASE)
        name, folder = (m[1], "stream_enhanced" if m[2].lower() == "enhanced" else "stream") if m else (base, "stream")
        if not NAME_RE.match(name):
            fail(f"--ypt {p}: dictionary name '{name}' must be letters, digits, _ and -")
        key = (folder, name.lower())
        if key in seen:
            fail(f"--ypt {p} and {seen[key]} both become {folder}/{name}.ypt")
        seen[key] = p
        plan.append((p, folder, name))
    return plan


MANIFEST_MARK = "-- Generated by 3d-inflate (scripts/export/fivem_ptfx_resource.py)."
MERGE_BEGIN = "-- [ptfx] particle effects, added by scripts/export/fivem_ptfx_resource.py"
MERGE_END = "-- [/ptfx]"


def merge_manifest(text, test):
    """Add (or refresh) the particle scripts in another tool's manifest, e.g. a prop resource made by
    sollumz_export_ydr.py / sollumz_export_animated.py, so the model and its effects are one resource."""
    if MERGE_BEGIN in text and MERGE_END in text:
        head, rest = text.split(MERGE_BEGIN, 1)
        text = head.rstrip("\n") + "\n" + rest.split(MERGE_END, 1)[1].lstrip("\n")
    scripts = ["config.lua", "client.lua"] + (["client_ptfx_test.lua"] if test else [])
    block = [MERGE_BEGIN, "client_scripts {"] + [f"    '{s}'," for s in scripts] + ["}", MERGE_END]
    return text.rstrip("\n") + "\n\n" + "\n".join(block) + "\n"


def manifest(name, test, depends, description):
    scripts = ["config.lua", "client.lua"] + (["client_ptfx_test.lua"] if test else [])
    lines = [MANIFEST_MARK,
             "-- Particle dictionaries: stream/*.ypt (GTA V Legacy) and stream_enhanced/*.ypt (Enhanced).",
             "fx_version 'cerulean'", "game 'gta5'", "lua54 'yes'", "",
             f"description '{description}'", ""]
    for d in depends:
        lines.append(f"dependency '{d}'")
    if depends:
        lines.append("")
    lines.append("client_scripts {")
    lines += [f"    '{s}'," for s in scripts]
    lines.append("}")
    return "\n".join(lines) + "\n"


def main():
    p = argparse.ArgumentParser(prog="fivem_ptfx_resource.py")
    p.add_argument("--resource", required=True, help="resource folder to create or update")
    p.add_argument("--ypt", action="append", default=[], help="Catalyst .ypt export (repeat for each)")
    p.add_argument("--points", action="append", default=[],
                   help="a *.ptfx.json file or a folder of them (repeat)")
    p.add_argument("--attach", action="append", default=[], help="attachment spec, see the header (repeat)")
    p.add_argument("--override", action="append", default=[],
                   help="LABEL=DICT/EFFECT[*scale]: give the --points attach point LABEL another effect, "
                        "e.g. cauldron_steam=brew_fx/brew_cauldron_steam*1 (repeat)")
    p.add_argument("--depends", action="append", default=[],
                   help="resource that must start first, e.g. the prop resource (repeat)")
    p.add_argument("--scan-ms", type=int, default=1000, help="ms between entity scans (default 1000)")
    p.add_argument("--range", type=float, default=50.0, help="default play range in metres (default 50)")
    p.add_argument("--debug", action="store_true", help="markers at attach points from the start")
    p.add_argument("--test-command", action="store_true",
                   help="add client_ptfx_test.lua: /ptfx, /ptfx_once, /ptfx_hand, /ptfx_stop, /ptfx_list")
    a = p.parse_args()

    res = os.path.abspath(a.resource)
    rname = os.path.basename(res)
    if not re.fullmatch(r"[A-Za-z0-9_\-]+", rname):
        fail(f"resource folder name '{rname}' must be letters, digits, _ and -")
    if a.scan_ms < 100:
        fail("--scan-ms must be at least 100")
    atts = []
    for path in a.points:
        for f, att in load_points(path):
            validate(att, f)
            atts.append(att)
    for spec in a.override:
        m = re.fullmatch(r"\s*([a-z0-9_]+)\s*=\s*([^/\s]+)/([^*\s]+)(?:\*([0-9.]+))?\s*", spec)
        if not m:
            fail(f"--override '{spec}': expected LABEL=DICT/EFFECT[*scale]")
        hit = [att for att in atts if att.get("label") == m[1]]
        if not hit:
            labels = sorted({att.get("label", "?") for att in atts})
            fail(f"--override '{spec}': no attach point labelled '{m[1]}' (labels: {', '.join(labels) or 'none'})")
        for att in hit:
            att["dict"], att["effect"] = m[2], m[3]
            if m[4]:
                att["scale"] = float(m[4])
            validate(att, f"--override '{spec}'")
    for spec in a.attach:
        att = parse_attach(spec)
        validate(att, f"--attach '{spec}'")
        atts.append(att)
    plan = ypt_plan(a.ypt)
    if not atts and not plan:
        fail("nothing to do: give --points, --attach and/or --ypt")

    os.makedirs(res, exist_ok=True)
    written = []
    for folder in ("stream", "stream_enhanced"):
        os.makedirs(os.path.join(res, folder), exist_ok=True)
    for src, folder, name in plan:
        dst = os.path.join(res, folder, name + ".ypt")
        shutil.copy2(src, dst)
        written.append(dst)

    def put(rel, text):
        path = os.path.join(res, rel)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        written.append(path)

    with open(os.path.join(TEMPLATES, "client_ptfx.lua"), encoding="utf-8") as f:
        put("client.lua", f.read())
    test_path = os.path.join(res, "client_ptfx_test.lua")
    if a.test_command:
        with open(os.path.join(TEMPLATES, "client_ptfx_test.lua"), encoding="utf-8") as f:
            put("client_ptfx_test.lua", f.read())
    test = os.path.isfile(test_path)
    put("config.lua", config_lua(atts, a.scan_ms, a.range, a.debug))
    mpath = os.path.join(res, "fxmanifest.lua")
    merged = False
    if os.path.isfile(mpath):
        with open(mpath, encoding="utf-8") as f:
            old = f.read()
        merged = MANIFEST_MARK not in old
    if merged:   # a prop resource (sollumz_export_*.py): keep its manifest, add the particle scripts
        put("fxmanifest.lua", merge_manifest(old, test))
    else:
        put("fxmanifest.lua", manifest(rname, test, a.depends, "Particle effects attached to models (3d-inflate)"))

    streamed = {name.lower() for _, _, name in plan}
    for folder in ("stream", "stream_enhanced"):
        for f in os.listdir(os.path.join(res, folder)):
            if f.lower().endswith(".ypt"):
                streamed.add(os.path.splitext(f)[0].lower())
    legacy = {os.path.splitext(f)[0].lower() for f in os.listdir(os.path.join(res, "stream")) if f.endswith(".ypt")}
    enhanced = {os.path.splitext(f)[0].lower()
                for f in os.listdir(os.path.join(res, "stream_enhanced")) if f.endswith(".ypt")}

    print("FIVEM PTFX RESOURCE")
    print(f"resource: {res}")
    for w in written:
        print(f"wrote: {w}  ({os.path.getsize(w):,} bytes)")
    for att in atts:
        where = (f" bone {att['bone']}" if "bone" in att else "") + \
                (f" ped bone {att['ped_bone']}" if "ped_bone" in att else "")
        o = att.get("offset", [0, 0, 0])
        print(f"attach: {att['target']} {att['model']}{where} -> {att['dict']}/{att['effect']} "
              f"at ({o[0]:g}, {o[1]:g}, {o[2]:g}) scale {float(att.get('scale', 1.0)):g}"
              f"{'' if att.get('loop', True) else ' one-shot'}")
    for d in sorted({att["dict"].lower() for att in atts} - streamed):
        print(f"note: dictionary '{d}' is not streamed by this resource: assumed to be a game dictionary")
    for d in sorted(legacy ^ enhanced):
        side = "Enhanced (stream_enhanced/)" if d in legacy else "Legacy (stream/)"
        print(f"note: '{d}' has no {side} build: clients on that build will not see it")
    if merged:
        print(f"merged: particle scripts added to the existing manifest (model + effects in one resource)")
        print(f"server.cfg: ensure {rname}")
    else:
        print(f"server.cfg: ensure {rname}" + (f"  (after: {', '.join(a.depends)})" if a.depends else ""))
    if test:
        print("test in game: /ptfx <dict> <effect>, /ptfx_debug, /ptfx_list, /ptfx_stop")
    print("RESULT: OK")


if __name__ == "__main__":
    main()
