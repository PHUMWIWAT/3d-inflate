#!/usr/bin/env python3
"""Make GTA V particle dictionaries (.ypt) without Catalyst: clone effects from the user's own game,
tune them, and build the .ypt with CodeWalker (headless, through CodeWalker.Core.dll).

    python scripts/export/ptfx_ypt.py search --dict core --match steam
    python scripts/export/ptfx_ypt.py build SPEC.json --out out/my_fx_ypt
    python scripts/export/ptfx_ypt.py extract core,scr_amb_chop        (search and build do this as needed)

A spec (JSON):

    {"dict": "brew_fx",
     "effects": [
       {"name": "brew_cauldron_steam", "from": "core/ent_amb_dry_ice_vent",
        "emitters": "dry_ice",          # optional regex: keep only matching event emitters
        "rate": 1.5, "life": 1.3, "speed": 1.0, "size": 1.6, "spread": 18.0,
        "alpha": 0.8, "tint": [0.85, 1.0, 0.85]}
     ]}

Every tweak is a multiplier on the template's values (1 = unchanged); tint multiplies the colour.
  rate    spawn rate (per second and per metre)      life    particle lifetime
  speed   launch speed                               size    sprite width and height over life
  spread  size of the area particles are born in     alpha   opacity
  emissive  not a multiplier: the particles' own glow (0 = none, 1-5 typical), so a lit effect
            stays bright at night (fireflies, embers, sparks); sets the colour's emissive intensity
Effects keep the template's textures: textures of `core` are referenced (core is always loaded),
textures embedded in another dictionary are copied in. Rule names are made unique per effect.

Needs Windows PowerShell, CodeWalker (--codewalker or CODEWALKER_DIR: the folder with
CodeWalker.Core.dll) and the GTA V Legacy folder (--gta or GTA5_DIR; else found from CodeWalker's
settings or Steam / Rockstar / Epic folders). The .ypt is for GTA V Legacy (FiveM's default build).
Exit codes: 0 OK, 2 error. Ends with "RESULT: OK".
"""
import argparse
import copy
import glob
import json
import os
import re
import shutil
import string
import subprocess
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
PS1 = os.path.join(HERE, "codewalker_ypt.ps1")
NAME_RE = re.compile(r"^[a-z0-9_]{1,63}$")
TWEAKS = ("rate", "life", "speed", "size", "spread", "alpha")


class Fail(Exception):
    pass


# ---------------------------------------------------------------- locating tools and the game

def find_codewalker(arg):
    cands = [arg, os.environ.get("CODEWALKER_DIR")]
    for c in cands:
        if c and os.path.isfile(os.path.join(c, "CodeWalker.Core.dll")):
            return os.path.abspath(c)
    raise Fail("CodeWalker not found: pass --codewalker <folder with CodeWalker.Core.dll> or set CODEWALKER_DIR")


def find_gta(arg, codewalker):
    def ok(p):
        return p and os.path.isfile(os.path.join(p, "x64a.rpf")) and os.path.isfile(os.path.join(p, "GTA5.exe"))

    if arg:
        if ok(arg):
            return os.path.abspath(arg)
        raise Fail(f"--gta {arg}: no GTA5.exe and x64a.rpf there (the GTA V Legacy folder is needed)")
    if ok(os.environ.get("GTA5_DIR")):
        return os.environ["GTA5_DIR"]
    cfg = os.path.join(codewalker, "CodeWalker.exe.config")
    if os.path.isfile(cfg):
        m = re.search(r'name="GTAFolder"[^>]*>\s*<value>([^<]+)</value>', open(cfg, encoding="utf-8", errors="ignore").read())
        if m and ok(m[1].strip()):
            return m[1].strip()
    rel = ["SteamLibrary/steamapps/common/Grand Theft Auto V",
           "Program Files (x86)/Steam/steamapps/common/Grand Theft Auto V",
           "Program Files/Rockstar Games/Grand Theft Auto V",
           "Program Files/Epic Games/GTAV", "Epic Games/GTAV"]
    for d in string.ascii_uppercase[2:]:
        for r in rel:
            p = f"{d}:/{r}"
            if ok(p):
                return p
    raise Fail("GTA V (Legacy) folder not found: pass --gta <folder with GTA5.exe> or set GTA5_DIR")


def run_ps(args, codewalker):
    cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", PS1, "-CodeWalker", codewalker] + args
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out = (r.stdout or "") + (r.stderr or "")
    if r.returncode != 0 or "RESULT: OK" not in out:
        err = [l for l in out.splitlines() if l.startswith(("ERROR", "  inner"))] or out.strip().splitlines()[-5:]
        raise Fail("CodeWalker step failed: " + " | ".join(err))
    return out


def template_xml(dict_name, a, tools):
    path = os.path.join(a.cache, dict_name, dict_name + ".ypt.xml")
    if not os.path.isfile(path):
        cw = tools["cw"]
        gta = tools.setdefault("gta", find_gta(a.gta, cw))
        print(f"extracting {dict_name}.ypt from the game ({gta}) ...")
        run_ps(["-Mode", "extract", "-Gta", gta, "-Names", dict_name, "-Out", os.path.abspath(a.cache)], cw)
    return path


# ---------------------------------------------------------------- reading a dictionary

class Dict:
    def __init__(self, path):
        self.path = path
        self.root = ET.parse(path).getroot()
        self.name = self.root.findtext("Name")
        self.effects = {i.findtext("Name"): i for i in self.root.find("EffectRuleDictionary")}
        self.emitters = {i.findtext("Name"): i for i in self.root.find("EmitterRuleDictionary")}
        self.particles = {i.findtext("Name"): i for i in self.root.find("ParticleRuleDictionary")}
        td = self.root.find("TextureDictionary")
        self.textures = {i.findtext("Name"): i for i in (td if td is not None else [])}


def kfp_values(node, tag_or_name):
    """Keyframe values of a KFP element (by tag) or of a KeyframeProps item (by Name suffix)."""
    k = node.find(tag_or_name)
    if k is None:
        k = next((i for i in node if (i.findtext("Name") or "").endswith(":" + tag_or_name)), None)
    if k is None or k.find("Keyframes") is None:
        return []
    return [kf.find("KeyframeValue") for kf in k.find("Keyframes")]


def behaviour(prule, kind):
    return next((b for b in prule.find("AllBehaviours") if b.find("Type").get("value") == kind), None)


def rule_textures(prule):
    out = []
    for v in prule.find("ShaderVars"):
        t = v.findtext("TextureName")
        if v.find("Type").get("value") == "Texture" and t:
            out.append((v, t))
    return out


def fmt(x):
    s = f"{x:.6g}"
    return "0" if s in ("-0", "0") else s


def describe(d, eff):
    rows = []
    for ev in eff.find("EventEmitters"):
        er, pr = d.emitters.get(ev.findtext("EmitterRule")), d.particles.get(ev.findtext("ParticleRule"))
        if er is None or pr is None:
            continue
        rate = [float(v.get("x")) for v in kfp_values(er.find("KeyframeProps"), "m_spawnRateOverTimeKFP")]
        life = [(float(v.get("x")), float(v.get("y"))) for v in kfp_values(er.find("KeyframeProps"), "m_particleLifeKFP")]
        size = []
        b = behaviour(pr, "Size")
        if b is not None:
            size = [float(v.get("x")) for v in kfp_values(b, "WhdMaxKFP")]
        tex = [t for _, t in rule_textures(pr)]
        rows.append(f"    {ev.findtext('EmitterRule')}: {pr.findtext('ShaderTechnique')}, tex {','.join(tex) or '-'}, "
                    f"rate {fmt(max(rate)) if rate else '-'}/s, life {fmt(life[0][0]) + '-' + fmt(life[0][1]) if life else '-'} s, "
                    f"size {fmt(min(size)) + '-' + fmt(max(size)) if size else '-'} m")
    loops = eff.find("NumLoops").get("value")
    kind = "looped" if loops.upper() == "0XFFFFFFFF" else "one-shot"
    return f"  {eff.findtext('Name')} ({kind}, {len(eff.find('EventEmitters'))} emitters)\n" + "\n".join(rows)


# ---------------------------------------------------------------- building

def scale_values(values, axes, f):
    for v in values:
        for ax in axes:
            if v.get(ax) is not None:
                v.set(ax, fmt(float(v.get(ax)) * f))


def apply_tweaks(spec, er, pr):
    kp = er.find("KeyframeProps")
    if "rate" in spec:
        scale_values(kfp_values(kp, "m_spawnRateOverTimeKFP") + kfp_values(kp, "m_spawnRateOverDistKFP"), "xy", spec["rate"])
    if "life" in spec:
        scale_values(kfp_values(kp, "m_particleLifeKFP"), "xy", spec["life"])
    if "speed" in spec:
        scale_values(kfp_values(kp, "m_speedScalarKFP"), "xy", spec["speed"])
    if "spread" in spec:
        dom = er.find("CreationDomainObj")
        if dom is not None:
            scale_values(kfp_values(dom, "SizeOuterKFP") + kfp_values(dom, "SizeInnerKFP"), "xyz", spec["spread"])
    b = behaviour(pr, "Size")
    if "size" in spec and b is not None:
        scale_values(kfp_values(b, "WhdMinKFP") + kfp_values(b, "WhdMaxKFP"), "xy", spec["size"])
    c = behaviour(pr, "Colour")
    if c is not None:
        vals = kfp_values(c, "RGBAMinKFP") + kfp_values(c, "RGBAMaxKFP")
        if "alpha" in spec:
            scale_values(vals, "w", spec["alpha"])
        if "tint" in spec:
            for ax, f in zip("xyz", spec["tint"]):
                scale_values(vals, ax, f)
        for v in vals:
            for ax in "xyzw":
                if v.get(ax) is not None:
                    v.set(ax, fmt(min(max(float(v.get(ax)), 0.0), 1.0)))
        if "emissive" in spec:
            set_emissive(c, float(spec["emissive"]))


def set_emissive(colour, value):
    """Replace the colour behaviour's emissive intensity curve with one constant key."""
    k = colour.find("EmissiveIntensityKFP")
    if k is None:
        raise Fail("emissive: this effect's colour behaviour has no EmissiveIntensityKFP")
    keys = k.find("Keyframes")
    if keys is None:
        keys = ET.SubElement(k, "Keyframes")
    for item in list(keys):
        keys.remove(item)
    item = ET.SubElement(keys, "Item")
    ET.SubElement(item, "KeyframeTime", {"x": "0", "y": "0", "z": "0", "w": "0"})
    ET.SubElement(item, "KeyframeValue", {"x": fmt(value), "y": fmt(value), "z": "0", "w": "0"})


def check_spec(spec):
    if not isinstance(spec, dict) or not isinstance(spec.get("effects"), list) or not spec["effects"]:
        raise Fail("spec needs \"dict\" and a non-empty \"effects\" list")
    if not NAME_RE.match(str(spec.get("dict", ""))):
        raise Fail(f"dict name {spec.get('dict')!r}: use lower case letters, digits and _ (this becomes <dict>.ypt)")
    seen = set()
    for e in spec["effects"]:
        n = str(e.get("name", ""))
        if not NAME_RE.match(n) or n in seen:
            raise Fail(f"effect name {n!r}: missing, repeated, or not lower case letters, digits and _")
        seen.add(n)
        if not re.fullmatch(r"[a-z0-9_]+/[a-z0-9_]+", str(e.get("from", ""))):
            raise Fail(f"{n}: \"from\" must be DICT/EFFECT from the game, e.g. core/ent_amb_dry_ice_vent")
        for t in TWEAKS:
            if t in e and not (isinstance(e[t], (int, float)) and 0 < e[t] <= 100):
                raise Fail(f"{n}: {t} must be a number above 0 (a multiplier, 1 = unchanged)")
        if "tint" in e and not (isinstance(e["tint"], list) and len(e["tint"]) == 3
                                and all(isinstance(x, (int, float)) and 0 <= x <= 4 for x in e["tint"])):
            raise Fail(f"{n}: tint must be [r, g, b] multipliers, e.g. [0.85, 1.0, 0.85]")
        if "emissive" in e and not (isinstance(e["emissive"], (int, float)) and 0 <= e["emissive"] <= 50):
            raise Fail(f"{n}: emissive must be a number from 0 to 50 (the glow itself, not a multiplier)")
        if "emitters" in e:
            try:
                re.compile(e["emitters"])
            except re.error as err:
                raise Fail(f"{n}: emitters regex: {err}")


def build(spec, a, tools):
    check_spec(spec)
    dname = spec["dict"]
    out_dir = os.path.abspath(a.out)
    work = os.path.join(out_dir, dname)
    if os.path.isdir(work):
        shutil.rmtree(work)
    os.makedirs(work)

    root = ET.Element("ParticleEffectsList")
    ET.SubElement(root, "Name").text = dname
    effs, ems, pts = (ET.SubElement(root, t) for t in ("EffectRuleDictionary", "EmitterRuleDictionary", "ParticleRuleDictionary"))
    ET.SubElement(root, "DrawableDictionary")
    texd = ET.SubElement(root, "TextureDictionary")
    refs = {}            # new rule name -> times referenced
    textures = {}        # embedded texture name -> source folder
    report = []

    def clone_effect(d, src_name, new_name, e, depth=0):
        if depth > 4:
            raise Fail(f"{new_name}: effects spawn effects more than 4 deep in {d.name}")
        src = d.effects.get(src_name)
        if src is None:
            raise Fail(f"no effect {src_name} in {d.name} (try: search --dict {d.name} --match ...)")
        eff = copy.deepcopy(src)
        eff.find("Name").text = new_name
        evs = eff.find("EventEmitters")
        keep = re.compile(e["emitters"]) if (depth == 0 and "emitters" in e) else None
        for ev in list(evs):
            if keep and not keep.search(ev.findtext("EmitterRule") or ""):
                evs.remove(ev)
        if not len(evs):
            raise Fail(f"{new_name}: no event emitters left after \"emitters\": {e.get('emitters')}")
        subs = 0
        for i, ev in enumerate(evs):
            old_er, old_pr = ev.findtext("EmitterRule"), ev.findtext("ParticleRule")
            er, pr = copy.deepcopy(d.emitters[old_er]), copy.deepcopy(d.particles[old_pr])
            if pr.find("Drawables") is not None and len(pr.find("Drawables")):
                raise Fail(f"{src_name} draws 3D models (particle rule {old_pr}); pick a sprite effect as template")
            ner, npr = f"{new_name}_e{i}", f"{new_name}_p{i}"
            er.find("Name").text, pr.find("Name").text = ner, npr
            ev.find("EmitterRule").text, ev.find("ParticleRule").text = ner, npr
            refs[ner] = refs.get(ner, 0) + 1
            refs[npr] = refs.get(npr, 0) + 1
            apply_tweaks(e if depth == 0 else {}, er, pr)
            for var, tname in rule_textures(pr):
                external = var.find("ExternalReference")
                if external.get("value") == "0":
                    if d.name.lower() == "core":
                        external.set("value", "1")        # core is always loaded: reference it
                    elif tname in d.textures:
                        if tname not in textures:
                            texd.append(copy.deepcopy(d.textures[tname]))
                            textures[tname] = os.path.dirname(d.path)
                    else:
                        raise Fail(f"{old_pr} uses texture {tname}, not found in {d.name}")
            for tag in ("EffectSpawnerAtRatio", "EffectSpawnerOnCollision"):
                sp = pr.find(tag)
                child = sp.findtext("EffectRule") if sp is not None else None
                if child:
                    subs += 1
                    cname = f"{new_name}_s{subs}"
                    clone_effect(d, child, cname, e, depth + 1)
                    sp.find("EffectRule").text = cname
                    refs[cname] = refs.get(cname, 0) + 1
            ems.append(er)
            pts.append(pr)
        effs.append(eff)
        return eff

    for e in spec["effects"]:
        sd, se = e["from"].split("/")
        d = tools["dicts"].get(sd)
        if d is None:
            d = tools["dicts"][sd] = Dict(template_xml(sd, a, tools))
        clone_effect(d, se, e["name"], e)
        tw = ", ".join(f"{t} x{fmt(e[t])}" for t in TWEAKS if t in e)
        if "tint" in e:
            tw += (", " if tw else "") + "tint " + "/".join(fmt(x) for x in e["tint"])
        if "emissive" in e:
            tw += (", " if tw else "") + f"emissive {fmt(e['emissive'])}"
        report.append(f"effect {e['name']} <- {e['from']}" + (f" ({tw})" if tw else ""))

    for coll in (effs, ems, pts):
        for item in coll:
            item.find("RefCount").set("value", str(1 + refs.get(item.findtext("Name"), 0)))
    for tname, folder in textures.items():
        fn = d_file = None
        for item in texd:
            if item.findtext("Name") == tname:
                fn = item.findtext("FileName")
        d_file = os.path.join(folder, fn or tname + ".dds")
        if not os.path.isfile(d_file):
            raise Fail(f"texture file {d_file} missing")
        shutil.copy2(d_file, work)

    ET.indent(root, space=" ")
    xml_path = os.path.join(work, dname + ".ypt.xml")
    ET.ElementTree(root).write(xml_path, encoding="UTF-8", xml_declaration=True)
    ypt = os.path.join(out_dir, dname + ".ypt")
    run_ps(["-Mode", "build", "-Xml", xml_path, "-Out", ypt], tools["cw"])

    # read the .ypt back and check every effect is in it
    check_dir = os.path.join(work, "_check")
    run_ps(["-Mode", "dump", "-Ypt", ypt, "-Out", check_dir], tools["cw"])
    back = Dict(os.path.join(check_dir, dname + ".ypt.xml"))
    missing = [e["name"] for e in spec["effects"] if e["name"] not in back.effects]
    if missing:
        raise Fail(f"built {ypt} but these effects did not read back: {', '.join(missing)}")
    shutil.rmtree(check_dir, ignore_errors=True)

    print("PTFX YPT BUILD")
    for r in report:
        print(r)
    for name in [e["name"] for e in spec["effects"]]:
        print(describe(back, back.effects[name]))
    print(f"textures: {len(textures)} embedded, others from core")
    print(f"wrote {ypt} ({os.path.getsize(ypt)} bytes, GTA V Legacy; read back OK)")
    print(f"xml: {xml_path}")
    print(f"use: fivem_ptfx_resource.py --ypt {ypt} --override <point>={dname}/<effect>")
    print("RESULT: OK")


# ---------------------------------------------------------------- commands

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--codewalker", help="folder with CodeWalker.Core.dll (else CODEWALKER_DIR)")
    p.add_argument("--gta", help="GTA V Legacy folder (else GTA5_DIR, CodeWalker settings, common folders)")
    p.add_argument("--cache", default=os.path.join("out", "ptfx_cache"),
                   help="where game dictionaries are extracted as XML (default out/ptfx_cache; do not commit)")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("extract", help="extract game dictionaries to XML")
    s.add_argument("dicts", help="comma-separated, e.g. core,scr_amb_chop")
    s = sub.add_parser("search", help="list effects of a game dictionary")
    s.add_argument("--dict", default="core")
    s.add_argument("--match", default="", help="regex on the effect name")
    s.add_argument("--limit", type=int, default=40)
    s = sub.add_parser("build", help="build a .ypt from a spec")
    s.add_argument("spec", help="spec .json")
    s.add_argument("--out", required=True, help="output folder: <dict>.ypt and <dict>/ (XML)")
    a = p.parse_args()

    try:
        if os.name != "nt" or not shutil.which("powershell"):
            raise Fail("needs Windows PowerShell (CodeWalker is a Windows .NET program)")
        tools = {"cw": find_codewalker(a.codewalker), "dicts": {}}
        if a.cmd == "extract":
            for n in a.dicts.split(","):
                n = n.strip().lower()
                if n:
                    path = template_xml(n, a, tools)
                    print(f"{n}: {len(Dict(path).effects)} effects in {path}")
            print("RESULT: OK")
        elif a.cmd == "search":
            d = Dict(template_xml(a.dict.lower(), a, tools))
            pat = re.compile(a.match)
            names = sorted(n for n in d.effects if pat.search(n))
            print(f"{d.name}: {len(names)} of {len(d.effects)} effects match {a.match!r}")
            for n in names[:a.limit]:
                print(describe(d, d.effects[n]))
            if len(names) > a.limit:
                print(f"  ... {len(names) - a.limit} more (--limit)")
            print("RESULT: OK")
        else:
            with open(a.spec, encoding="utf-8") as f:
                spec = json.load(f)
            build(spec, a, tools)
        return 0
    except (Fail, json.JSONDecodeError, OSError) as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
