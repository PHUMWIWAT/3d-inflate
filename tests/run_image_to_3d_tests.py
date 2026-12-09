"""Test image_to_3d_cleanup.py on a fake generated model, then check_mesh.py on each result.

    python tests/run_image_to_3d_tests.py [--blender PATH] [--out tests/out/i23d]

Blender: --blender, else $BLENDER, else `blender` on PATH, else the Steam install on Windows.
Prints one line per case and exits 1 if any case fails.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "3d-inflate", "scripts")
CLEANUP = os.path.join(SKILL, "blender", "image_to_3d_cleanup.py")
CHECK = os.path.join(SKILL, "validation", "check_mesh.py")
FAKE = os.path.join(ROOT, "tests", "make_fake_generated.py")
STEAM = r"C:\Program Files (x86)\Steam\steamapps\common\Blender\blender.exe"

# id, cleanup args, max tris, expected size (W, D, H) in metres, expected part count, textures
# The nose sits along -Y after --rotate-z -110, so depth > width.
CASES = [
    ("rebake_remesh", "--height-m 1.0 --rotate-z -110 --max-tris 3000 --rebake --remesh 0.01 "
     "--texture-size 512", 3000, (0.50, 0.675, 1.0), 1, 2),
    ("keep_uv_split", "--width-m 0.8 --rotate-z -110 --max-tris 5000 --texture-size 512 "
     "--split loose", 5000, (0.80, 1.08, 1.6), 3, 1),
    ("rebake_colour_only", "--height-m 2.0 --rotate-z -110 --max-tris 2000 --rebake "
     "--no-normal-map --texture-size 256", 2000, (1.0, 1.35, 2.0), 1, 1),
    # sphere + cylinder touch (one group); the nose cube floats apart (a second group)
    ("split_groups", "--height-m 1.0 --rotate-z -110 --max-tris 4000 --texture-size 256 "
     "--split groups", 4000, (0.50, 0.675, 1.0), 2, 1),
]


def find_blender(arg):
    for cand in (arg, os.environ.get("BLENDER"), shutil.which("blender"), STEAM):
        if cand and os.path.isfile(cand):
            return cand
    sys.exit("Blender not found: pass --blender or set BLENDER")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--blender")
    p.add_argument("--out", default=os.path.join(ROOT, "tests", "out", "i23d"))
    a = p.parse_args()
    blender = find_blender(a.blender)
    os.makedirs(a.out, exist_ok=True)
    raw = os.path.join(a.out, "raw.glb")
    r = subprocess.run([blender, "-b", "-P", FAKE, "--", raw], capture_output=True, text=True)
    if r.returncode or not os.path.isfile(raw):
        print(r.stdout[-2000:], r.stderr[-2000:])
        sys.exit("could not build the fake generated model")

    failed = 0
    for cid, args, max_tris, size, parts, ntex in CASES:
        out = os.path.join(a.out, cid, cid + ".glb")
        cmd = [blender, "-b", "-P", CLEANUP, "--", "--input", raw, "--output", out, "--json"]
        r = subprocess.run(cmd + args.split(), capture_output=True, text=True)
        line = next((ln for ln in r.stdout.splitlines() if ln.startswith("{")), None)
        if r.returncode or not line:
            print(f"FAIL {cid}: cleanup exit {r.returncode}\n{r.stderr[-1500:]}")
            failed += 1
            continue
        res = json.loads(line)
        problems = []
        if res["tris_out"] > max_tris:
            problems.append(f"tris {res['tris_out']} > {max_tris}")
        if any(abs(got - want) > 0.02 * max(size) for got, want in zip(res["size_m"], size)):
            problems.append(f"size {res['size_m']} != {list(size)}")
        if len(res["parts"]) != parts:
            problems.append(f"parts {len(res['parts'])} != {parts}")
        if len(res["textures"]) != ntex:
            problems.append(f"textures {res['textures']}")
        c = subprocess.run([sys.executable, CHECK, out, "--max-tris", str(max_tris)],
                           capture_output=True, text=True)
        if c.returncode:
            problems.append("check_mesh FAIL:\n" + c.stdout[-1200:])
        status = "FAIL" if problems else "PASS"
        failed += bool(problems)
        print(f"{status} {cid}: tris {res['tris_in']} -> {res['tris_out']}, size {res['size_m']}, "
              f"parts {len(res['parts'])}" + ("".join("\n  " + x for x in problems)))
    # --extract-groups: one GLB per group, each with its own origin at its bottom centre
    gdir = os.path.join(a.out, "groups")
    shutil.rmtree(gdir, ignore_errors=True)
    r = subprocess.run([blender, "-b", "-P", CLEANUP, "--", "--input", raw, "--rotate-z", "-110",
                        "--extract-groups", gdir, "--name", "piece", "--json"],
                       capture_output=True, text=True)
    line = next((ln for ln in r.stdout.splitlines() if ln.startswith("{")), None)
    files = json.loads(line)["groups"] if line else []
    names = [os.path.basename(g["file"]) for g in files]
    ok = r.returncode == 0 and names == ["piece_01.glb", "piece_02.glb"]
    for g in files if ok else []:
        c = subprocess.run([sys.executable, CHECK, g["file"]], capture_output=True, text=True)
        ok = ok and c.returncode == 0
    failed += not ok
    tail = "" if ok else "\n" + r.stderr[-800:]
    print(f"{'PASS' if ok else 'FAIL'} extract_groups: {names}{tail}")
    total = len(CASES) + 1
    print(f"{total - failed}/{total} passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
