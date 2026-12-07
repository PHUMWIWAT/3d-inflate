"""Run inflate_from_png.py on every test image, then check_mesh.py on each result.

    python tests/make_test_images.py
    python tests/run_inflate_tests.py [--out tests/out] [--only 05,06]

Prints one line per case and exits 1 if any case fails to build or fails check_mesh.
"""

import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "tests", "images")
INFLATE = os.path.join(ROOT, "skills", "3d-inflate", "scripts", "blender", "inflate_from_png.py")
CHECK = os.path.join(ROOT, "skills", "3d-inflate", "scripts", "validation", "check_mesh.py")

# id, image, inflate args, check_mesh args
CASES = [
    ("01", "01_circle_face.png", "--preset plush --height-m 0.4", "--type small"),
    ("02", "02_star.png", "--preset sign --width-m 0.6", "--type small"),
    ("03", "03_ring_hole.png", "--preset food --width-m 0.12 --orient flat --back-scale 0.3", "--type tiny"),
    ("04", "04_island_in_hole.png", "--preset plush --width-m 0.5", "--type small"),
    ("05", "05_text_sign.png", "--preset sign --width-m 2.0 --edge-points 600 --max-tris 3000", "--type medium"),
    ("06", "06_text_only.png", "--preset sign --width-m 1.5 --edge-points 300", "--type small"),
    ("07", "07_heart_no_alpha.png", "--preset pillow --width-m 0.45", "--type small"),
    ("08", "08_tree_thin_trunk.png", "--preset plush --height-m 1.2 --max-tris 1500", "--type small"),
    ("09", "09_stick_figure.png", "--preset plush --height-m 1.0 --edge-points 120", "--type small"),
    ("10", "10_three_pieces.png", "--preset food --width-m 0.6", "--type small"),
    ("11", "11_pillow_gradient.png", "--preset pillow --width-m 0.5 --back color", "--type small"),
    ("12", "12_leaf_antialiased.png", "--preset sticker --width-m 0.3 --orient flat", "--type tiny"),
    ("13", "13_tiny_32px.png", "--preset food --width-m 0.08", "--type tiny"),
    ("14", "14_large_2048_specks.png", "--preset plush --width-m 0.8 --max-tris 800", "--type tiny"),
    ("15", "15_poster_card.png", "--preset sign --width-m 1.6 --bg none", "--type small"),
    ("16", "16_touches_edge.png", "--preset sign --width-m 1.0", "--type tiny"),
    ("17", "17_bear_front.png", "--preset plush --height-m 0.5 --back image:{img}/18_bear_back.png", "--type small"),
    ("18", "17_bear_front.png", "--preset plush --height-m 0.5 --output-ext obj", "--type small"),
    ("19", "19_burger.png", "--preset food --width-m 0.14", "--type tiny"),
    ("20", "20_police_badge.png", "--preset sticker --width-m 0.12 --orient flat", "--type tiny"),
    ("21", "21_cat_plush.png", "--preset plush --height-m 0.45", "--type small"),
    ("22", "22_cactus_pot.png", "--preset plush --height-m 0.9 --max-tris 1500", "--type small"),
    ("23", "23_shop_sign.png", "--preset sign --width-m 1.8 --edge-points 500 --max-tris 3000", "--type medium"),
]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", default=os.path.join(ROOT, "tests", "out"))
    p.add_argument("--only", help="comma-separated case ids")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    only = set(a.only.split(",")) if a.only else None
    failed = 0
    for cid, img, args, check in CASES:
        if only and cid not in only:
            continue
        args = args.replace("{img}", IMG)
        ext = "obj" if "--output-ext obj" in args else "glb"
        args = args.replace("--output-ext obj", "")
        out = os.path.join(a.out, f"{cid}_{os.path.splitext(img)[0]}.{ext}")
        cmd = [sys.executable, INFLATE, "--input", os.path.join(IMG, img), "--output", out, "--json"] + args.split()
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 2:
            print(f"{cid} BUILD-ERROR {img}: {r.stderr.strip()}")
            failed += 1
            continue
        info = json.loads(r.stdout)
        c = subprocess.run([sys.executable, CHECK, out, "--json"] + check.split(), capture_output=True, text=True)
        try:
            res = json.loads(c.stdout)
            verdict = res.get("result", "?")
            bad = [k["check"] + "=" + k["value"] for k in res.get("checks", []) if k.get("status") in ("FAIL", "WARN")]
        except Exception:
            verdict, bad = f"exit {c.returncode}", [c.stdout.strip()[-200:] + c.stderr.strip()[-200:]]
        ok = r.returncode == 0 and c.returncode == 0
        failed += 0 if ok else 1
        d = info["dimensions_m"]
        print(f"{cid} {'PASS' if ok else 'FAIL'} {img:28s} tris {info['tris']:5d} "
              f"pts {info['edge_points']:4d} out/holes {info['outlines']}/{info['holes']} "
              f"dims {d[0]:.3f}x{d[1]:.3f}x{d[2]:.3f} check={verdict} {' '.join(bad)}")
    print(f"\n{'ALL PASS' if not failed else f'{failed} FAILED'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
