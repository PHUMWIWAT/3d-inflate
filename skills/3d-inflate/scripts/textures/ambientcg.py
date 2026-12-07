"""Search and download CC0 PBR materials from ambientCG (https://ambientcg.com) with its v3 API.

No packages needed (Python 3.8+ standard library only).

    python scripts/textures/ambientcg.py search wood planks --limit 5
    python scripts/textures/ambientcg.py search --id Metal064,Wood099
    python scripts/textures/ambientcg.py get Wood099 --res 1K --out textures/ambientcg
    python scripts/textures/ambientcg.py get Metal064 --res 2K --format PNG --keep-zip

`search` prints one line per asset: id, title, maps, technique, smallest download size.
`get` downloads <ID>_<RES>-<FORMAT>.zip, extracts only the texture maps into <out>/<ID>_<RES>-<FORMAT>/
and writes material.json there (asset id, maps found, normal convention, licence, credit line).
A folder that already has material.json is reused, so `get` is safe to run again (cache).

Map files in an ambientCG zip are named <ID>_<RES>-<FORMAT>_<Map>.<ext>, Map one of: Color,
NormalGL, NormalDX, Roughness, Metalness, AmbientOcclusion, Displacement, Opacity. Blender and glTF
use NormalGL (OpenGL, +Y up); NormalDX is the DirectX variant (green flipped).

Licence: every ambientCG asset is CC0 1.0 (no attribution required; a credit is still written).
API docs: https://docs.ambientcg.com/api/v3/assets/
Exit code: 0 = ok, 1 = nothing found, 2 = error.
"""

import argparse
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile

API = "https://ambientcg.com/api/v3/assets"
USER_AGENT = "3d-inflate-skill/1.0 (ambientcg.py)"
TYPES = ["material", "hdri", "substance", "decal", "atlas", "3d-model", "plain-image", "brush",
         "terrain", "hdri-element"]
SORTS = ["popular", "latest", "downloads", "oldest", "random", "alphabet"]
MAP_NAMES = ["Color", "NormalGL", "NormalDX", "Roughness", "Metalness", "AmbientOcclusion",
             "Displacement", "Opacity"]
MAP_RE = re.compile(r"_(" + "|".join(MAP_NAMES) + r")\.(jpg|jpeg|png|exr)$", re.IGNORECASE)


def fail(msg, code=2):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def http_get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read()
    except urllib.error.HTTPError as e:
        fail(f"HTTP {e.code} for {url}")
    except urllib.error.URLError as e:
        fail(f"cannot reach {url}: {e.reason}")


def query(params):
    url = API + "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    return json.loads(http_get(url).decode("utf-8"))


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def cmd_search(a):
    data = query({"q": " ".join(a.keywords), "id": a.id, "type": a.type, "sort": a.sort,
                  "limit": a.limit, "offset": a.offset,
                  "include": "title,maps,technique,downloads,tags"})
    assets = data.get("assets", [])
    print(f"{data.get('totalResults', len(assets))} result(s), showing {len(assets)}")
    for x in assets:
        dls = [d for d in x.get("downloads", []) if d.get("extension") == "zip"]
        small = min(dls, key=lambda d: d.get("size", 0)) if dls else None
        res = sorted({d["attributes"].split("-")[0] for d in dls}, key=lambda r: int(r[:-1]) if r[:-1].isdigit() else 0)
        print(f"{x['id']:<22} {x.get('title', ''):<26} maps: {','.join(x.get('maps', []))}"
              f"  [{x.get('technique', '')}]  res: {','.join(res)}"
              + (f"  ({small['attributes']} {human(small['size'])})" if small else ""))
    if a.json:
        print(json.dumps(data, indent=1))
    return 0 if assets else 1


def cmd_get(a):
    attr = f"{a.res.upper()}-{a.format.upper()}"
    folder = os.path.join(os.path.abspath(a.out), f"{a.id}_{attr}")
    meta_path = os.path.join(folder, "material.json")
    if os.path.isfile(meta_path) and not a.force:
        meta = json.load(open(meta_path, encoding="utf-8"))
        print(f"cached: {folder}")
        print_meta(meta, folder)
        return 0

    data = query({"id": a.id, "include": "title,maps,downloads,technique,url,tags,dimensions"})
    assets = data.get("assets", [])
    if not assets:
        fail(f"no asset with id {a.id} (ids are case-sensitive, e.g. Wood099)", 1)
    x = assets[0]
    dl = next((d for d in x.get("downloads", []) if d.get("attributes") == attr and d.get("extension") == "zip"), None)
    if dl is None:
        have = ", ".join(d["attributes"] for d in x.get("downloads", []))
        fail(f"{a.id} has no {attr} download. Available: {have or 'none'}", 1)
    if dl.get("size", 0) > a.max_mb * 1024 * 1024:
        fail(f"{a.id} {attr} is {human(dl['size'])}, over --max-mb {a.max_mb}. Pick a lower --res.")

    print(f"downloading {dl['url']} ({human(dl.get('size', 0))})")
    blob = http_get(dl["url"], timeout=600)
    os.makedirs(folder, exist_ok=True)
    if a.keep_zip:
        with open(os.path.join(folder, f"{a.id}_{attr}.zip"), "wb") as f:
            f.write(blob)
    maps = {}
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        for info in z.infolist():
            name = os.path.basename(info.filename)  # never trust paths inside the zip
            m = MAP_RE.search(name)
            if not m or info.is_dir():
                continue
            key = next(k for k in MAP_NAMES if k.lower() == m.group(1).lower())
            with z.open(info) as src, open(os.path.join(folder, name), "wb") as dst:
                dst.write(src.read())
            maps[key] = name
    if "Color" not in maps:
        fail(f"no Color map in {a.id} {attr} (files: {', '.join(maps.values()) or 'none'})")

    meta = {
        "source": "ambientCG",
        "id": x["id"],
        "title": x.get("title", x["id"]),
        "url": x.get("url", f"https://ambientcg.com/a/{x['id']}"),
        "attributes": attr,
        "technique": x.get("technique", ""),
        "tags": x.get("tags", []),
        "maps": maps,
        "normal": "NormalGL" if "NormalGL" in maps else ("NormalDX" if "NormalDX" in maps else None),
        "license": "CC0 1.0 Universal",
        "credit": f"Created using {x.get('title', x['id'])} from ambientCG.com, licensed under the "
                  f"Creative Commons CC0 1.0 Universal License.",
    }
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)
    print_meta(meta, folder)
    return 0


def print_meta(meta, folder):
    print(f"material: {meta['id']} ({meta['title']}) {meta['attributes']}  licence: {meta['license']}")
    for k, v in meta["maps"].items():
        print(f"  {k:<17} {v}")
    print(f"folder: {folder}")


def main():
    p = argparse.ArgumentParser(description="Search and download CC0 PBR materials from ambientCG.")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search", help="find assets")
    s.add_argument("keywords", nargs="*", help="keywords (ANDed), e.g. wood planks")
    s.add_argument("--id", help="comma list of asset ids")
    s.add_argument("--type", default="material", help=f"comma list (ORed) of {', '.join(TYPES)}; '' = any")
    s.add_argument("--sort", choices=SORTS, default="popular")
    s.add_argument("--limit", type=int, default=10, help="1-500")
    s.add_argument("--offset", type=int, default=0)
    s.add_argument("--json", action="store_true", help="also print the raw API answer")
    g = sub.add_parser("get", help="download one material and extract its maps")
    g.add_argument("id", help="asset id, e.g. Wood099 (case-sensitive)")
    g.add_argument("--res", default="1K", help="1K (default, enough for props), 2K, 4K, 8K")
    g.add_argument("--format", default="JPG", choices=["JPG", "PNG", "jpg", "png"])
    g.add_argument("--out", default="textures/ambientcg", help="cache folder (default textures/ambientcg)")
    g.add_argument("--max-mb", type=float, default=200, help="refuse bigger downloads (default 200)")
    g.add_argument("--keep-zip", action="store_true", help="also keep the original zip")
    g.add_argument("--force", action="store_true", help="download again even if cached")
    a = p.parse_args()
    if a.cmd == "search" and not (a.keywords or a.id):
        p.error("search needs keywords or --id")
    sys.exit(cmd_search(a) if a.cmd == "search" else cmd_get(a))


if __name__ == "__main__":
    main()
