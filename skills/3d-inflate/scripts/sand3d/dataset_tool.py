#!/usr/bin/env python3
"""Mine the Sand3D datasets by Sandflow (CC BY 4.0) for the skill.

Maintainer tool: users of the skill do not need to run it. The skill already ships its
output (references/sand3d/api-usage.md and references/sand3d/examples/<dataset>/).

Needs: python -m pip install pyarrow
Data:  each dataset's parquet files, one folder per dataset, named after it:
         nature     https://huggingface.co/datasets/Sandflow/sand3d-nature/tree/main/data/nature
         objaverse  https://huggingface.co/datasets/Sandflow/sand3d-objaverse/tree/main/data/objaverse
         cad        https://huggingface.co/datasets/Sandflow/sand3d-cad/tree/main/data/cad
         articraft  https://huggingface.co/datasets/Sandflow/sand3d-articraft/tree/main/data/articraft
       e.g. docs/parquet/nature/*.parquet (git-ignored)

Commands:
  stats    --data DIR [--data DIR ...] [--out api-usage.md]
           which s3d functions the programs call, how often (per dataset), with which
           keywords, plus one real call each, material presets and joint kinds
  examples --data DIR --out DIR [filters]    write curated programs as .py files + README.md
  search   --data DIR [filters] [--show N]   list matching rows; --show prints N programs

Filters: --family seating --text lantern --source cadfs --split train|val
         --min-score 0.9 (semantic score, nature) --min-fscore 0.95 (shape match)
         --articulated / --rigid --min-chars 600 --max-chars 3000
         nature only: --style low-poly --domain trees --max-tris 5000

Rows of the objaverse, cad and articraft sets adapt third-party objects: every example
file keeps that row's `attribution` and `source_license`, as the dataset licence asks.
"""
import argparse
import ast
import collections
import glob
import os
import re
import sys

DATASETS = {
    "nature": "Sand3D Nature",
    "objaverse": "Sand3D Objaverse",
    "cad": "Sand3D CAD",
    "articraft": "Sand3D Articraft",
}
WANTED = ["id", "source", "source_group", "family", "split", "entry", "program", "n_joints",
          "f_score", "source_license", "attribution", "license_status", "sand3d_version",
          "prompt", "domain", "subject", "style", "semantic_score", "triangles"]
DEFAULTS = {"prompt": "", "domain": "", "subject": "", "style": "", "entry": "", "family": "",
            "semantic_score": None, "triangles": None, "f_score": None, "n_joints": 0,
            "source_license": None, "attribution": None, "license_status": "ok", "source": ""}


def dataset_of(data_dir):
    name = os.path.basename(os.path.normpath(data_dir)).lower()
    if name not in DATASETS:
        sys.exit("name the folder after its dataset (%s), not %r" % (", ".join(DATASETS), name))
    return name


def url_of(ds):
    return "https://huggingface.co/datasets/Sandflow/sand3d-%s" % ds


def credit_of(ds):
    return "%s dataset by Sandflow, CC BY 4.0" % DATASETS[ds]


def load_rows(data_dir):
    try:
        import pyarrow.parquet as pq
    except ImportError:
        sys.exit("pyarrow is missing: python -m pip install pyarrow")
    ds = dataset_of(data_dir)
    files = sorted(glob.glob(os.path.join(glob.escape(data_dir), "*.parquet")))
    if not files:
        sys.exit("no .parquet files in %s" % data_dir)
    rows = []
    for f in files:
        names = set(pq.read_schema(f).names)
        for r in pq.read_table(f, columns=[c for c in WANTED if c in names]).to_pylist():
            for k, v in DEFAULTS.items():
                if r.get(k) is None and v is not None:
                    r[k] = v
                r.setdefault(k, v)
            if r["license_status"] != "ok":
                continue
            r["dataset"] = ds
            r["family"] = str(r["family"])
            rows.append(r)
    return rows


def add_filters(p):
    p.add_argument("--style", help="nature: realistic | stylized | low-poly | toy-like")
    p.add_argument("--domain", help="nature only")
    p.add_argument("--family", help="one family or a comma-separated list")
    p.add_argument("--source", help="e.g. zero-to-cad | cadfs (cad)")
    p.add_argument("--text", help="substring of prompt, subject, family or entry (case ignored)")
    p.add_argument("--split", help="train | val")
    p.add_argument("--max-tris", type=int, help="nature only: rows without a count are dropped")
    p.add_argument("--min-score", type=float, help="semantic score (nature)")
    p.add_argument("--min-fscore", type=float, help="shape match to the source object")
    p.add_argument("--articulated", action="store_true", help="only rows with joints")
    p.add_argument("--rigid", action="store_true", help="only rows without joints")
    p.add_argument("--min-chars", type=int, help="program length, to skip trivial ones")
    p.add_argument("--max-chars", type=int)


def apply_filters(rows, a):
    out = []
    text = a.text.lower() if a.text else None
    for r in rows:
        if a.style and r["style"] != a.style:
            continue
        if a.domain and r["domain"] != a.domain:
            continue
        if a.family and r["family"] not in a.family.split(","):
            continue
        if a.source and r["source"] != a.source:
            continue
        if a.split and r["split"] != a.split:
            continue
        if a.max_tris is not None and (r["triangles"] is None or r["triangles"] > a.max_tris):
            continue
        if a.min_score is not None and (r["semantic_score"] or 0) < a.min_score:
            continue
        if a.min_fscore is not None and (r["f_score"] or 0) < a.min_fscore:
            continue
        if a.articulated and not r["n_joints"]:
            continue
        if a.rigid and r["n_joints"]:
            continue
        if a.min_chars is not None and len(r["program"]) < a.min_chars:
            continue
        if a.max_chars is not None and len(r["program"]) > a.max_chars:
            continue
        if text and text not in " ".join((r["prompt"], r["subject"], r["family"], r["entry"])).lower():
            continue
        out.append(r)
    return out


# ---------------------------------------------------------------- stats

def s3d_calls(src):
    """Yield (name, keyword names, positional count, source text, node) for each s3d.X(...) call."""
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        f = node.func
        parts = []
        while isinstance(f, ast.Attribute):
            parts.append(f.attr)
            f = f.value
        if not (isinstance(f, ast.Name) and f.id == "s3d" and parts):
            continue
        name = ".".join(reversed(parts))
        kws = [k.arg for k in node.keywords if k.arg]
        yield name, kws, len(node.args), ast.get_source_segment(src, node) or "", node


def kw_literal(node, key):
    for k in node.keywords:
        if k.arg == key and isinstance(k.value, ast.Constant) and isinstance(k.value.value, str):
            return k.value.value
    return None


def cmd_stats(a):
    rows = []
    for d in a.data:
        rows.extend(load_rows(d))
    order = [d for d in DATASETS if any(r["dataset"] == d for r in rows)]
    per_ds = collections.Counter(r["dataset"] for r in rows)
    used_by = collections.Counter()
    used_by_ds = collections.defaultdict(collections.Counter)
    calls = collections.Counter()
    kw = collections.defaultdict(collections.Counter)
    example = {}
    presets = collections.Counter()
    joints = collections.Counter()
    joint_axes = collections.Counter()
    preset_re = re.compile(r"s3d\.material\([^,()]+,\s*['\"]([\w-]+)['\"]")
    for r in rows:
        presets.update(preset_re.findall(r["program"]))
        seen = set()
        for name, kws, npos, text, node in s3d_calls(r["program"]):
            calls[name] += 1
            seen.add(name)
            for k in kws:
                kw[name][k] += 1
            if name == "joint":
                joints[kw_literal(node, "kind") or "?"] += 1
                axis = kw_literal(node, "axis")
                if axis:
                    joint_axes[axis] += 1
            one_line = " ".join(text.split())
            if 25 <= len(one_line) <= 110 and "\n" not in text:
                best = example.get(name)
                score = abs(len(one_line) - 60)
                if best is None or score < best[0]:
                    example[name] = (score, one_line)
        used_by.update(seen)
        used_by_ds[r["dataset"]].update(seen)

    n = len(rows)
    versions = collections.Counter(r["sand3d_version"] for r in rows)
    sources = ", ".join("[%s](%s) (%d)" % (DATASETS[d], url_of(d), per_ds[d]) for d in order)
    lines = [
        "# Sand3D API — what real programs use",
        "",
        "Generated by `scripts/sand3d/dataset_tool.py stats` from %d programs of the Sand3D" % n,
        "datasets by Sandflow, CC BY 4.0: %s. Written under sand3d %s." % (
            sources, ", ".join(sorted(versions))),
        "",
        "Use it to pick real function names and keyword arguments. It shows usage, not full",
        "signatures: check `llms.html` or `help(s3d.<name>)` for the installed version. The",
        "per-dataset share shows where a function is at home (`joint` lives in Articraft).",
        "",
        "| Function | Programs | Share per dataset | Calls | Common keywords | Real call |",
        "|----------|---------:|-------------------|------:|-----------------|-----------|",
    ]
    for name, cnt in used_by.most_common():
        if cnt < a.min_programs:
            continue
        common = ", ".join("`%s`" % k for k, _ in kw[name].most_common(6)) or "—"
        ex = example.get(name, (0, ""))[1].replace("|", "\\|")
        share = ", ".join("%s %d%%" % (d, round(100 * used_by_ds[d][name] / per_ds[d]))
                          for d in order if used_by_ds[d][name])
        lines.append("| `s3d.%s` | %d (%d%%) | %s | %d | %s | %s |" % (
            name, cnt, round(100 * cnt / n), share, calls[name], common,
            ("`%s`" % ex) if ex else "—"))
    lines += [
        "",
        "## Material presets",
        "",
        "Second argument of `s3d.material(part, \"<preset>\", color=..., roughness=...)`, with the",
        "number of calls. Use one of these names; do not invent new ones.",
        "",
        ", ".join("`%s` (%d)" % (p, c) for p, c in presets.most_common() if c >= 5),
    ]
    if joints:
        lines += [
            "",
            "## Joints",
            "",
            "`s3d.joint(name, child, frame, kind=..., axis=..., range=(lo, hi))` makes a part move",
            "(Articraft). Kinds by calls: %s." % ", ".join("`%s` (%d)" % kv for kv in joints.most_common()),
            "Axes by calls: %s." % ", ".join("`%s` (%d)" % kv for kv in joint_axes.most_common(8)),
            "Revolute ranges are in degrees, prismatic ranges in millimetres. For FiveM, a joint maps",
            "to a separate part whose origin sits on the joint frame (see Separate Parts in SKILL.md).",
        ]
    lines += [
        "",
        "## Notes",
        "",
        "- `s3d.assembly(name, *parts, **anchors)`: its keywords are named anchor frames (`tip=`,",
        "  `left=`, ...), not options.",
        "- Units are millimetres.",
    ]
    text = "\n".join(lines) + "\n"
    if a.out:
        with open(a.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print("wrote %s (%d functions)" % (a.out, sum(1 for c in used_by.values() if c >= a.min_programs)))
    else:
        sys.stdout.write(text)


# ---------------------------------------------------------------- examples

def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")[:60]


def quality(r):
    return r["semantic_score"] if r["semantic_score"] is not None else (r["f_score"] or 0)


def group_of(r):
    return r["domain"] or r["family"]


def pick_examples(rows, per_group, limit):
    """Best rows first (score, then short program), spread over domains (nature) or families."""
    rows = sorted(rows, key=lambda r: (-quality(r), len(r["program"]), r["id"]))
    by_group = collections.defaultdict(list)
    for r in rows:
        by_group[group_of(r)].append(r)
    picked = []
    # round-robin over groups, so a --limit still spreads over many groups
    queues = {g: by_group[g] for g in sorted(by_group)}
    taken = collections.defaultdict(set)
    for _ in range(per_group):
        for g, q in queues.items():
            for r in q:
                if r["family"] in taken[g] or r in picked:
                    continue
                taken[g].add(r["family"])
                picked.append(r)
                break
    return picked[:limit] if limit else picked


def header(r):
    ds = r["dataset"]
    out = ["# Source: %s — %s" % (credit_of(ds), url_of(ds))]
    if ds != "nature" and r["attribution"]:
        out.append("# Original object: %s" % " ".join(r["attribution"].split()))
        out.append("# Original licence: %s" % (r["source_license"] or "see the dataset"))
    out.append("# Asset id: %s   sand3d %s" % (r["id"], r["sand3d_version"]))
    if r["domain"]:
        out.append("# Domain / family / style: %s / %s / %s" % (r["domain"], r["family"], r["style"]))
        out.append("# Triangles: %s   semantic score: %s" % (r["triangles"], r["semantic_score"]))
    else:
        out.append("# Family: %s   source: %s   joints: %d   f-score: %s" % (
            r["family"], r["source"], r["n_joints"] or 0, r["f_score"]))
    if r["entry"]:
        out.append("# Entry function: %s()" % r["entry"])
    else:
        out.append("# Entry function: none, the program builds the object as it runs")
    if r["prompt"]:
        out.append("# Prompt: %s" % " ".join(r["prompt"].split()))
    return "\n".join(out) + "\n\n"


def file_name(r, used):
    base = slug(r["entry"] or r["family"] or r["id"])
    if r["dataset"] == "cad":
        base = slug("%s_%s" % (r["source"], r["id"].split("-")[-1]))
    name, i = base, 2
    while name in used:
        name, i = "%s_%d" % (base, i), i + 1
    used.add(name)
    return name + ".py"


def cmd_examples(a):
    rows = apply_filters(load_rows(a.data), a)
    ds = dataset_of(a.data)
    picked = pick_examples(rows, a.per_group, a.limit)
    os.makedirs(a.out, exist_ok=True)
    index = [
        "# Sand3D example programs — %s" % DATASETS[ds],
        "",
        "Real programs from the [%s](%s) dataset (%s). Keep the header of each file when you copy" % (
            DATASETS[ds], url_of(ds), credit_of(ds)),
        "or adapt one: it carries the credit%s." % (
            "" if ds == "nature" else " and the original object's attribution and licence"),
        "",
        "Picked by `scripts/sand3d/dataset_tool.py examples` (filters: %s), best score first," % describe_filters(a),
        "then shortest, spread over %s." % ("domains and families" if ds == "nature" else "families"),
        "",
        "| File | Family | Joints | Chars | What it shows |",
        "|------|--------|-------:|------:|---------------|",
    ]
    used = set()
    skip = {"assembly", "material", "at", "group", "facets"}
    for r in picked:
        name = file_name(r, used)
        with open(os.path.join(a.out, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(header(r) + r["program"].rstrip() + "\n")
        calls = list(s3d_calls(r["program"]))
        shown = sorted({c[0] for c in calls} - skip)
        kinds = sorted({kw_literal(c[4], "kind") or "?" for c in calls if c[0] == "joint"})
        index.append("| [%s](%s) | %s | %s | %d | %s |" % (
            name, name, r["family"],
            ("%d (%s)" % (r["n_joints"], ", ".join(kinds))) if r["n_joints"] else "0",
            len(r["program"]), ", ".join("`%s`" % u for u in shown[:8]) or "—"))
    with open(os.path.join(a.out, "README.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(index) + "\n")
    print("wrote %d examples to %s (from %d matching rows)" % (len(picked), a.out, len(rows)))


def describe_filters(a):
    parts = []
    for k in ("style", "domain", "family", "source", "text", "split"):
        v = getattr(a, k)
        if v:
            parts.append("%s=%s" % (k, v))
    for k, fmt in (("max_tris", "tris<=%d"), ("min_score", "score>=%s"), ("min_fscore", "f-score>=%s"),
                   ("min_chars", "chars>=%d"), ("max_chars", "chars<=%d")):
        v = getattr(a, k)
        if v is not None:
            parts.append(fmt % v)
    if a.articulated:
        parts.append("articulated")
    if a.rigid:
        parts.append("rigid")
    return ", ".join(parts) or "none"


# ---------------------------------------------------------------- search

def cmd_search(a):
    rows = apply_filters(load_rows(a.data), a)
    rows.sort(key=lambda r: (-quality(r), len(r["program"])))
    print("%d rows" % len(rows))
    for r in rows[:a.limit]:
        print("%s  %-32s %-12s joints=%-2d tris=%-7s score=%-5s chars=%-6d %s" % (
            r["id"], r["family"][:32], r["style"] or r["source"], r["n_joints"] or 0,
            r["triangles"], round(quality(r), 3), len(r["program"]), r["entry"]))
    for r in rows[:a.show]:
        print("\n" + "=" * 78)
        print(header(r) + r["program"])


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("stats")
    s.add_argument("--data", required=True, action="append", help="repeat for several datasets")
    s.add_argument("--out")
    s.add_argument("--min-programs", type=int, default=20, help="hide functions used by fewer programs")
    s.set_defaults(func=cmd_stats)

    e = sub.add_parser("examples")
    e.add_argument("--data", required=True)
    e.add_argument("--out", required=True)
    e.add_argument("--per-group", "--per-domain", dest="per_group", type=int, default=2,
                   help="programs per domain (nature) or family (other sets)")
    e.add_argument("--limit", type=int, default=0)
    add_filters(e)
    e.set_defaults(func=cmd_examples)

    q = sub.add_parser("search")
    q.add_argument("--data", required=True)
    q.add_argument("--limit", type=int, default=30)
    q.add_argument("--show", type=int, default=0)
    add_filters(q)
    q.set_defaults(func=cmd_search)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
