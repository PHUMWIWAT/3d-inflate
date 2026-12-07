"""Build a FiveM add-on weapon resource from an exported weapon model and a weapon meta template.

Plain Python 3.8+, no packages. It does not run Blender: export the model first with
sollumz_export_ydr.py (see "Steps" below).

    python scripts/export/fivem_addon_weapon.py --template <templates>/WEAPON_HAMMER \
        --name WEAPON_CLAWHAMMER --model w_me_clawhammer --ydr out/w_me_clawhammer.ydr \
        --label "Claw Hammer" --resource out/weapon_clawhammer --test-command   # /give_clawhammer

Template folder: one weapon from a template set such as "FiveM-AddonWeaponTemplates"
(WEAPON_HAMMER, WEAPON_KNIFE, WEAPON_WRENCH, WEAPON_REVOLVER, ...), holding meta/*.meta files with
these placeholders:
    WEAPON_IN_GAME_NAME_HERE  -> --name        (e.g. WEAPON_CLAWHAMMER)
    WEAPON_MODEL_NAME_HERE    -> --model       (the .ydr name, e.g. w_me_clawhammer)
    NEW_ORDER_NUMBER_HERE     -> --order       (weapon wheel order, unique per weapon)
    SLOT_NAME_HERE            -> --slot        (default SLOT_<name without WEAPON_>)
The templates are not part of this skill (no licence to redistribute them): pass the folder you
downloaded. Pick the template whose animations and handling fit the new weapon: a hammer-like
weapon on WEAPON_HAMMER, a knife on WEAPON_KNIFE, and so on.

Writes:
    <resource>/fxmanifest.lua
    <resource>/meta/*.meta            (placeholders replaced)
    <resource>/stream/<model>.ydr     (and <model>.ytd when --ytd is given)
    <resource>/client.lua             (only with --label or --test-command)

Steps:
    1. model in the weapon pose (see references/fivem-weapons.md): origin at the grip, +X forward
    2. blender -b -P scripts/export/sollumz_export_ydr.py -- --input w.glb --name w_me_x --out out/w
    3. python scripts/export/fivem_addon_weapon.py --template ... --ydr out/w/w_me_x.ydr ...
    4. in game: /give_<short name> (with --test-command), or GiveWeaponToPed(ped, `WEAPON_X`, 1, false, true)

Exit code: 0 = written, 2 = error.
"""

import argparse
import glob
import os
import re
import shutil
import sys

PLACEHOLDERS = ("WEAPON_IN_GAME_NAME_HERE", "WEAPON_MODEL_NAME_HERE", "NEW_ORDER_NUMBER_HERE", "SLOT_NAME_HERE")

# data_file type for each meta file name (FiveM resource manifest)
DATA_FILES = {
    "weaponcomponents.meta": "WEAPONCOMPONENTSINFO_FILE",
    "weaponarchetypes.meta": "WEAPON_METADATA_FILE",
    "pedpersonality.meta": "PED_PERSONALITY_FILE",
    "weaponanimations.meta": "WEAPON_ANIMATIONS_FILE",
}
# weapon.meta, weapons.meta and weapon_<x>.meta are all WEAPONINFO_FILE; order matters: components
# and archetypes before weapon info.
ORDER = ["WEAPONCOMPONENTSINFO_FILE", "WEAPON_METADATA_FILE", "PED_PERSONALITY_FILE",
         "WEAPON_ANIMATIONS_FILE", "WEAPONINFO_FILE"]


def fail(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(2)


def parse_args():
    p = argparse.ArgumentParser(prog="fivem_addon_weapon.py")
    p.add_argument("--template", required=True, help="one template weapon folder (holds meta/*.meta)")
    p.add_argument("--name", required=True, help="weapon name, e.g. WEAPON_CLAWHAMMER")
    p.add_argument("--model", required=True, help="model (.ydr) name, e.g. w_me_clawhammer")
    p.add_argument("--ydr", required=True, help="the exported model .ydr")
    p.add_argument("--ytd", help="optional texture dictionary (only if the texture is not embedded)")
    p.add_argument("--resource", required=True, help="resource folder to create (replaced if it exists)")
    p.add_argument("--order", type=int, default=10001, help="weapon wheel order number (unique)")
    p.add_argument("--slot", help="slot name (default SLOT_<name without WEAPON_>)")
    p.add_argument("--label", help="name shown in game; sets HumanNameHash and adds AddTextEntry")
    p.add_argument("--test-command", action="store_true",
                   help="client.lua: /give_<name without WEAPON_, lower case> gives the weapon")
    a = p.parse_args()
    if not re.fullmatch(r"WEAPON_[A-Z0-9_]{1,40}", a.name):
        p.error("--name must look like WEAPON_MY_HAMMER (upper case, digits, _)")
    if not re.fullmatch(r"[a-z0-9_]{1,63}", a.model):
        p.error("--model must be 1-63 characters of a-z, 0-9 and _ (lowercase)")
    a.slot = a.slot or "SLOT_" + a.name[len("WEAPON_"):]
    return a


def data_file_type(fname):
    f = fname.lower()
    if f in DATA_FILES:
        return DATA_FILES[f]
    if f.startswith("weapon") and f.endswith(".meta"):
        return "WEAPONINFO_FILE"
    return None


def main():
    a = parse_args()
    tdir = os.path.abspath(a.template)
    metas = sorted(glob.glob(os.path.join(tdir, "meta", "*.meta"))) or sorted(glob.glob(os.path.join(tdir, "*.meta")))
    if not metas:
        fail(f"no .meta files in {tdir} or {tdir}/meta")
    if not os.path.isfile(a.ydr):
        fail(f"model not found: {a.ydr}")

    res = os.path.abspath(a.resource)
    if os.path.isdir(res):
        shutil.rmtree(res)
    os.makedirs(os.path.join(res, "meta"))
    os.makedirs(os.path.join(res, "stream"))

    short = a.name[len("WEAPON_"):]
    label_key = "WT_" + short[:20] if a.label else None
    values = {"WEAPON_IN_GAME_NAME_HERE": a.name, "WEAPON_MODEL_NAME_HERE": a.model,
              "NEW_ORDER_NUMBER_HERE": str(a.order), "SLOT_NAME_HERE": a.slot}
    entries = []
    for src in metas:
        fname = os.path.basename(src)
        kind = data_file_type(fname)
        if kind is None:
            print(f"skipped (unknown meta type): {fname}")
            continue
        with open(src, encoding="utf-8-sig") as f:
            text = f.read()
        found = [ph for ph in PLACEHOLDERS if ph in text]
        for ph, val in values.items():
            text = text.replace(ph, val)
        if label_key and kind == "WEAPONINFO_FILE":
            text = re.sub(r"<HumanNameHash>[^<]*</HumanNameHash>", f"<HumanNameHash>{label_key}</HumanNameHash>", text)
        left = re.findall(r"[A-Z_]+_HERE\b", text)
        if left:
            fail(f"{fname}: unknown placeholders left: {sorted(set(left))}")
        with open(os.path.join(res, "meta", fname), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        entries.append((ORDER.index(kind), kind, "meta/" + fname))
        print(f"meta: {fname:28s} {kind:28s} replaced: {', '.join(found) or '-'}")

    shutil.copy2(a.ydr, os.path.join(res, "stream", a.model + ".ydr"))
    if a.ytd:
        shutil.copy2(a.ytd, os.path.join(res, "stream", a.model + ".ytd"))

    entries.sort()
    files = ",\n".join(f"    '{p}'" for _, _, p in entries)
    data = "\n".join(f"data_file '{k}' '{p}'" for _, k, p in entries)
    client = a.label or a.test_command
    lines = ["fx_version 'cerulean'", "game 'gta5'", "",
             f"description 'Add-on weapon {a.name} ({a.model})'", "",
             "files {", files, "}", "", data, ""]
    if client:
        lines += ["client_script 'client.lua'", ""]
    with open(os.path.join(res, "fxmanifest.lua"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    if client:
        lua = []
        if a.label:
            safe = a.label.replace("\\", "\\\\").replace("'", "\\'")
            lua.append(f"AddTextEntry('{label_key}', '{safe}')")
        if a.test_command:
            lua += ["", f"RegisterCommand('give_{short.lower()}', function()",
                    f"    GiveWeaponToPed(PlayerPedId(), `{a.name}`, 1, false, true)",
                    "end, false)"]
        with open(os.path.join(res, "client.lua"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lua) + "\n")

    print(f"resource: {res}")
    print(f"weapon: {a.name}  model: {a.model}  slot: {a.slot}  order: {a.order}"
          + (f"  label: {label_key} = {a.label}" if a.label else ""))
    print("RESULT: OK (not tested in game; add 'ensure <resource>' to server.cfg)")


if __name__ == "__main__":
    main()
