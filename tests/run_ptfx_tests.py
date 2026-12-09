"""Tests for the particle (PTFX) tools: BC3 DDS, sprite sheets, the FiveM resource generator and,
with Blender, attach points read from a model and written by the Sollumz exporter.

    python tests/run_ptfx_tests.py [--blender PATH] [--out tests/out/ptfx] [--no-blender] [--no-sollumz]

Blender: --blender, else $BLENDER, else `blender` on PATH, else the Steam install on Windows.
Prints one line per case and exits 1 if any case fails.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "skills", "3d-inflate", "scripts")
sys.path.insert(0, os.path.join(SCRIPTS, "export"))
from dds import write_bc3_dds  # noqa: E402

SPRITE = os.path.join(SCRIPTS, "textures", "ptfx_sprite.py")
RESOURCE = os.path.join(SCRIPTS, "export", "fivem_ptfx_resource.py")
POINTS = os.path.join(SCRIPTS, "blender", "ptfx_points.py")
EXPORT = os.path.join(SCRIPTS, "export", "sollumz_export_ydr.py")
MAKE = os.path.join(ROOT, "tests", "make_ptfx_model.py")
STEAM = r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"

results = []


def case(name, ok, detail=""):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def test_bc3(out):
    from PIL import Image
    h, w = 64, 128
    y, x = np.mgrid[0:h, 0:w]
    rgba = np.zeros((h, w, 4), np.uint8)
    rgba[..., 0] = x * 2
    rgba[..., 1] = y * 4
    rgba[..., 2] = 128
    rgba[..., 3] = np.clip(255 - np.hypot(x - 64, y - 32) * 6, 0, 255)
    path = os.path.join(out, "bc3.dds")
    W, H, mips = write_bc3_dds(path, rgba)
    img = np.asarray(Image.open(path).convert("RGBA")).astype(int)   # Pillow's own DXT5 decoder
    da = np.abs(img[..., 3] - rgba[..., 3]).max()
    dc = np.abs(img[..., :3] - rgba[..., :3]).mean()
    case("bc3 dds decodes with Pillow", (W, H, mips) == (128, 64, 5) and da <= 20 and dc <= 6,
         f"{W}x{H}, {mips} mips, max alpha error {da}, mean colour error {dc:.2f}")
    flat = np.full((8, 8, 4), (10, 200, 30, 77), np.uint8)
    write_bc3_dds(os.path.join(out, "flat.dds"), flat)
    img = np.asarray(Image.open(os.path.join(out, "flat.dds")).convert("RGBA")).astype(int)
    case("bc3 flat block", np.abs(img - flat).max() <= 4, f"max error {np.abs(img - flat).max()}")


def test_sprites(out):
    from PIL import Image
    d = os.path.join(out, "sprites")
    for kind in ("soft", "spark", "ring", "smoke"):
        r = run([sys.executable, SPRITE, "--procedural", kind, "--size", "64", "--name", f"t_{kind}", "--out", d])
        ok = r.returncode == 0 and os.path.isfile(os.path.join(d, f"t_{kind}.dds"))
        if ok:
            a = np.asarray(Image.open(os.path.join(d, f"t_{kind}.dds")).convert("RGBA"))[..., 3]
            ok = a.max() > 200 and a[0, 0] < 30   # visible shape, transparent corner
        case(f"procedural sprite {kind}", ok, r.stderr.strip()[-200:])
    frames = os.path.join(out, "frames")
    os.makedirs(frames, exist_ok=True)
    for i in range(6):
        im = Image.new("RGBA", (50, 50), (0, 0, 0, 0))
        im.paste((255, 255, 255, 255), (i * 8, 0, i * 8 + 8, 50))
        im.save(os.path.join(frames, f"f{i:02d}.png"))
    r = run([sys.executable, SPRITE, "--frames", frames, "--cols", "3", "--cell", "40", "--name", "t_sheet", "--out", d])
    info = json.load(open(os.path.join(d, "t_sheet.json"))) if r.returncode == 0 else {}
    c = info.get("catalyst", {})
    case("sprite sheet", r.returncode == 0 and (info.get("rows"), info.get("cols"), info.get("width"),
                                                 info.get("height")) == (2, 4, 256, 128)
         and c.get("texture_frame_max") == 5 and c.get("last_frame") == 5,
         f"rows {info.get('rows')} cols {info.get('cols')} {info.get('width')}x{info.get('height')}")
    r = run([sys.executable, SPRITE, "--procedural", "soft", "--name", "Bad-Name", "--out", d])
    case("sprite rejects a bad name", r.returncode == 2)


def test_resource(out):
    res = os.path.join(out, "my_fx")
    shutil.rmtree(res, ignore_errors=True)
    src = os.path.join(out, "ypt")
    os.makedirs(src, exist_ok=True)
    for n in ("myfx_legacy.ypt", "myfx_enhanced.ypt", "other.ypt"):
        with open(os.path.join(src, n), "wb") as f:
            f.write(b"RSC7fake")
    pts = os.path.join(out, "points")
    os.makedirs(pts, exist_ok=True)
    with open(os.path.join(pts, "brew.ptfx.json"), "w") as f:
        json.dump({"format": "3d-inflate-ptfx/1", "model": "brew_station", "target": "object",
                   "attachments": [{"label": "steam", "dict": "myfx", "effect": "myfx_steam",
                                    "offset": [0, 0.2, 1.1], "rotation": [0, 0, 0], "scale": 1.0, "loop": True,
                                    "evolutions": {"heat": 0.5}, "color": [1, 0.5, 0]}]}, f)
    r = run([sys.executable, RESOURCE, "--resource", res,
             "--ypt", os.path.join(src, "myfx_legacy.ypt"), "--ypt", os.path.join(src, "myfx_enhanced.ypt"),
             "--ypt", os.path.join(src, "other.ypt"), "--points", pts,
             "--attach", "vehicle:adder:core/veh_exhaust_afterburner#exhaust",
             "--attach", "ped:player:core/ent_amb_torch_fire@0.1,0,0~0,90,0#57005*0.5",
             "--attach", "weapon:w_me_clawhammer:myfx/myfx_spark@0,0,0.3!",
             "--depends", "my_props", "--test-command"])
    files = {os.path.relpath(os.path.join(dp, f), res).replace("\\", "/")
             for dp, _, fs in os.walk(res) for f in fs}
    want = {"fxmanifest.lua", "config.lua", "client.lua", "client_ptfx_test.lua", "stream/myfx.ypt",
            "stream_enhanced/myfx.ypt", "stream/other.ypt"}
    case("resource files", r.returncode == 0 and want <= files, (r.stderr or "").strip()[-300:] or
         f"missing {sorted(want - files)}")
    if r.returncode:
        return
    cfg = open(os.path.join(res, "config.lua"), encoding="utf-8").read()
    man = open(os.path.join(res, "fxmanifest.lua"), encoding="utf-8").read()
    checks = {
        "brew prop": 'model = "brew_station"' in cfg and "offset = { 0.0, 0.2, 1.1 }" in cfg,
        "evolution": "heat = 0.5" in cfg,
        "vehicle bone": 'bone = "exhaust"' in cfg,
        "player ped bone": "ped_bone = 57005" in cfg and 'model = "player"' in cfg and "scale = 0.5" in cfg,
        "rotation": "rotation = { 0.0, 90.0, 0.0 }" in cfg,
        "one-shot weapon": 'model = "w_me_clawhammer"' in cfg and "loop = false" in cfg,
        "braces balanced": cfg.count("{") == cfg.count("}"),
        "manifest": "dependency 'my_props'" in man and "'client_ptfx_test.lua'," in man and "game 'gta5'" in man,
        "note game dict": "'core' is not streamed" in r.stdout,
        "note other enhanced": "'other' has no Enhanced" in r.stdout,
    }
    bad = [k for k, v in checks.items() if not v]
    case("resource config.lua and manifest", not bad, f"failed: {bad}" if bad else "")
    for spec, why in (("car:adder:core/x", "unknown target"), ("vehicle:adder:core", "no effect"),
                      ("object:prop:core/fx#57005", "ped bone on an object"),
                      ("vehicle:adder:core/fx@1,2", "two offset numbers"),
                      ("object:player:core/fx", "player on an object")):
        r = run([sys.executable, RESOURCE, "--resource", os.path.join(out, "bad_fx"), "--attach", spec])
        case(f"rejects --attach ({why})", r.returncode == 2, r.stderr.strip()[-120:])
    r = run([sys.executable, RESOURCE, "--resource", os.path.join(out, "bad_fx")])
    case("rejects nothing to do", r.returncode == 2)
    ov = os.path.join(out, "ov_fx")
    r = run([sys.executable, RESOURCE, "--resource", ov, "--points", pts,
             "--override", "steam=brew_fx/brew_cauldron_steam*1.2"])
    cfg = open(os.path.join(ov, "config.lua"), encoding="utf-8").read() if r.returncode == 0 else ""
    case("--override swaps a labelled point", 'dict = "brew_fx"' in cfg and 'effect = "brew_cauldron_steam"' in cfg
         and "scale = 1.2" in cfg and "myfx_steam" not in cfg, r.stderr.strip()[-200:])
    r = run([sys.executable, RESOURCE, "--resource", ov, "--points", pts, "--override", "nope=a/b"])
    case("--override rejects an unknown label", r.returncode == 2 and "labels: steam" in r.stderr)
    # one resource: particles merged into a prop resource's manifest (made by the Sollumz exports)
    prop = os.path.join(out, "prop_res")
    shutil.rmtree(prop, ignore_errors=True)
    os.makedirs(os.path.join(prop, "stream"))
    prop_man = ("-- Generated by 3d-inflate (scripts/export/sollumz_export_ydr.py --resource).\n"
                "fx_version 'cerulean'\ngame 'gta5'\nthis_is_a_map 'yes'\n"
                "data_file 'DLC_ITYP_REQUEST' 'stream/brew_station.ytyp'\nclient_script 'client_anim_auto.lua'\n")
    with open(os.path.join(prop, "fxmanifest.lua"), "w", encoding="utf-8") as f:
        f.write(prop_man)
    for _ in range(2):   # twice: the block is refreshed, not repeated
        r = run([sys.executable, RESOURCE, "--resource", prop, "--points", pts,
                 "--ypt", os.path.join(src, "other.ypt"), "--test-command"])
    man = open(os.path.join(prop, "fxmanifest.lua"), encoding="utf-8").read()
    case("merges into a prop resource (one resource)",
         r.returncode == 0 and "merged:" in r.stdout and "DLC_ITYP_REQUEST" in man and "client_anim_auto.lua" in man
         and man.count("-- [ptfx]") == 1 and "'client.lua'," in man and "'client_ptfx_test.lua'," in man
         and os.path.isfile(os.path.join(prop, "stream", "other.ypt")), (r.stderr or man).strip()[-300:])


def test_ypt_spec():
    sys.path.insert(0, os.path.join(ROOT, "skills", "3d-inflate", "scripts", "export"))
    import ptfx_ypt
    good = {"dict": "my_fx", "effects": [{"name": "my_steam", "from": "core/ent_amb_dry_ice_vent", "size": 0.5,
                                          "tint": [1, 0.9, 0.9], "emitters": "dry_ice",
                                          "emissive": 3}]}
    bad = [{"dict": "My-FX", "effects": good["effects"]},
           {"dict": "my_fx", "effects": [{"name": "a", "from": "ent_amb_steam"}]},
           {"dict": "my_fx", "effects": [{"name": "a", "from": "core/x", "size": 0}]},
           {"dict": "my_fx", "effects": [{"name": "a", "from": "core/x", "tint": [1, 1]}]},
           {"dict": "my_fx", "effects": [{"name": "a", "from": "core/x"}, {"name": "a", "from": "core/y"}]},
           {"dict": "my_fx", "effects": [{"name": "a", "from": "core/x", "emissive": -1}]},
           {"dict": "my_fx", "effects": [{"name": "a", "from": "core/x", "emissive": "bright"}]}]
    errors = 0
    try:
        ptfx_ypt.check_spec(good)
    except ptfx_ypt.Fail:
        errors += 1
    for b in bad:
        try:
            ptfx_ypt.check_spec(b)
            errors += 1
        except ptfx_ypt.Fail:
            pass
    case("ypt spec validation", errors == 0, f"{errors} wrong")


def test_ypt_build(out, codewalker):
    """Needs CodeWalker and the game: builds the brewing station spec and reads it back."""
    spec = os.path.join(ROOT, "examples", "brewing_station", "brew_fx.spec.json")
    r = run([sys.executable, os.path.join(ROOT, "skills", "3d-inflate", "scripts", "export", "ptfx_ypt.py"),
             "--codewalker", codewalker, "--cache", os.path.join(ROOT, "out", "ptfx_cache"),
             "build", spec, "--out", os.path.join(out, "ypt")])
    ypt = os.path.join(out, "ypt", "brew_fx.ypt")
    ok = r.returncode == 0 and "read back OK" in r.stdout and os.path.isfile(ypt) \
        and open(ypt, "rb").read(4) == b"RSC7"
    case("ypt built with CodeWalker from a game template", ok, (r.stderr or r.stdout).strip()[-300:])


def find_blender(arg):
    for cand in (arg, os.environ.get("BLENDER"), shutil.which("blender"), STEAM):
        if cand and os.path.isfile(cand):
            return cand
    return None


def close(a, b, tol=1e-3):
    return all(abs(x - y) <= tol for x, y in zip(a, b))


def test_blender(out, blender, sollumz):
    d = os.path.join(out, "model")
    r = run([blender, "-b", "-P", MAKE, "--", d])
    if r.returncode or not os.path.isfile(os.path.join(d, "ptfx_box.glb")):
        case("build test model", False, (r.stdout + r.stderr)[-500:])
        return
    exp = json.load(open(os.path.join(d, "expected.json")))
    js = os.path.join(d, "box.ptfx.json")
    r = run([blender, "-b", "-P", POINTS, "--", "--input", os.path.join(d, "ptfx_box.glb"), "--model", "ptfx_box",
             "--out", js, "--dict", "myfx"])
    data = json.load(open(js)) if r.returncode == 0 and os.path.isfile(js) else {"attachments": []}
    pts = {p["label"]: p for p in data["attachments"]}
    ok = set(pts) == {"chimney", "side_spark"}
    if ok:
        c, s = pts["chimney"], pts["side_spark"]
        e1, e2 = exp["chimney"], exp["side_spark"]
        ok = (close(c["offset"], e1["offset"]) and close(c["rotation"], e1["rotation"], 0.05)
              and abs(c["scale"] - 1.5) < 1e-3 and c["loop"] and c.get("evolutions") == e1["evolutions"]
              and close(c.get("color", []), e1["color"], 0.01) and c["dict"] == "myfx"
              and close(s["offset"], e2["offset"]) and close(s["rotation"], e2["rotation"], 0.05)
              and s["loop"] is False and s.get("interval") == 1500 and s["dict"] == "myfx")
    case("attach points from .glb (extras, defaults, rotation)", ok, (r.stderr or "").strip()[-300:] or
         json.dumps(pts)[:300])

    js2 = os.path.join(d, "rig.ptfx.json")
    r = run([blender, "-b", "-P", POINTS, "--", "--input", os.path.join(d, "ptfx_rig.blend"), "--model", "ptfx_rig",
             "--out", js2, "--dict", "myfx"])
    data = json.load(open(js2)) if r.returncode == 0 and os.path.isfile(js2) else {"attachments": []}
    lid = next((p for p in data["attachments"] if p["label"] == "lid_glow"), None)
    ok = lid is not None and lid.get("bone") == "lid" and abs(math.hypot(*lid["offset"]) - 0.1) < 1e-3
    case("attach point on a bone (.blend)", ok, (r.stderr or "").strip()[-300:] or json.dumps(lid))

    r = run([blender, "-b", "-P", POINTS, "--", "--input", os.path.join(d, "ptfx_box.glb"), "--model", "x",
             "--out", os.path.join(d, "none.json")])
    case("points without dict fail clearly", r.returncode == 2 and "dict" in r.stderr, r.stderr.strip()[-150:])

    if not sollumz:
        return
    res = os.path.join(out, "props_res")
    shutil.rmtree(res, ignore_errors=True)
    r = run([blender, "-b", "-P", EXPORT, "--", "--input", os.path.join(d, "ptfx_box.glb"), "--name", "ptfx_box",
             "--resource", res, "--ptfx-dict", "myfx"])
    js3 = os.path.join(res, "ptfx", "ptfx_box.ptfx.json")
    ok = r.returncode == 0 and os.path.isfile(js3) and os.path.isfile(os.path.join(res, "stream", "ptfx_box.ydr"))
    if ok:
        data = json.load(open(js3))
        ok = {p["label"] for p in data["attachments"]} == {"chimney", "side_spark"} and data["model"] == "ptfx_box"
    tail = [ln for ln in r.stdout.splitlines() if ln.startswith(("ptfx point", "read-back", "problem", "RESULT"))]
    case("sollumz export writes <resource>/ptfx/<name>.ptfx.json", ok, "; ".join(tail)[-400:] or r.stderr[-300:])
    if ok:
        r = run([sys.executable, RESOURCE, "--resource", os.path.join(out, "props_fx"), "--points",
                 os.path.join(res, "ptfx"), "--depends", "props_res"])
        case("resource from the exported points", r.returncode == 0, r.stderr.strip()[-200:])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--blender")
    p.add_argument("--out", default=os.path.join(ROOT, "tests", "out", "ptfx"))
    p.add_argument("--no-blender", action="store_true")
    p.add_argument("--no-sollumz", action="store_true")
    p.add_argument("--codewalker", help="CodeWalker folder for the .ypt build case (else CODEWALKER_DIR)")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    test_bc3(a.out)
    test_sprites(a.out)
    test_resource(a.out)
    test_ypt_spec()
    cw = a.codewalker or os.environ.get("CODEWALKER_DIR")
    if cw and os.path.isfile(os.path.join(cw, "CodeWalker.Core.dll")):
        test_ypt_build(a.out, cw)
    else:
        print("SKIP  ypt build (set CODEWALKER_DIR or --codewalker; needs GTA V)")
    if not a.no_blender:
        blender = find_blender(a.blender)
        if blender:
            test_blender(a.out, blender, not a.no_sollumz)
        else:
            print("SKIP  blender cases (Blender not found)")
    print(f"{sum(results)}/{len(results)} passed")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
