import inspect, sand3d as s3d, importlib.metadata as md, re
groups = {"solids":"Solids","profile":"Profiles and paths","edit":"Edits","frames":"Frames and placement",
          "assembly":"Assembly","joints":"Joints","materials":"Materials","shade":"Shading and resolution",
          "lights":"Lights","meshfile":"Export and scene","implicit":"Fields and noise","filling":"Fills",
          "tufts":"Tufts","parts":"Ready-made parts"}
rows = {}
for n in sorted(x for x in dir(s3d) if not x.startswith("_")):
    o = getattr(s3d, n)
    if inspect.ismodule(o) or not callable(o): continue
    mod = (getattr(o, "__module__", "") or "").split(".")
    key = mod[1] if len(mod) > 1 else "core"
    if key.startswith("_"): key = "core"
    try: sig = str(inspect.signature(o))
    except Exception: sig = "(...)"
    sig = re.sub(r"<object object at 0x[0-9A-F]+>", "<default>", sig)
    doc = (inspect.getdoc(o) or "").split("\n\n")[0].replace("\n", " ").replace("|", "/")
    if len(doc) > 160: doc = doc[:157].rsplit(" ",1)[0] + " ..."
    rows.setdefault(groups.get(key, "Other"), []).append((n, sig, doc))
print("# Sand3D API reference (sand3d %s)\n" % md.version("sand3d"))
print("Generated from the installed package with `inspect` (signature and first docstring paragraph),")
print("so names and defaults are real for this version. Re-generate after an upgrade:")
print("`python scripts/sand3d/api_reference.py > references/sand3d/api-reference.md`.")
print("How often each call is used in real programs, with keywords and an example call: `api-usage.md`.")
print("Full docs: https://sand3d.sandflow.ai/ (reference pages per group). Lengths are in the program")
print("unit (millimetres by default, see `units`); angles in degrees.\n")
for g in ["Solids","Profiles and paths","Edits","Frames and placement","Assembly","Joints","Materials",
          "Shading and resolution","Lights","Fields and noise","Fills","Tufts","Ready-made parts","Export and scene","Other"]:
    if g not in rows: continue
    print("## %s\n\n| Call | What it does |\n|------|--------------|" % g)
    for n, sig, doc in rows[g]:
        print("| `%s%s` | %s |" % (n, sig.replace("|","/"), doc))
    print()
