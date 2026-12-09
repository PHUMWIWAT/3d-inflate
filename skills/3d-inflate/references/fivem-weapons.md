# FiveM Add-on Weapons

An add-on weapon is a new weapon (`WEAPON_MY_HAMMER`) that sits next to the game's weapons and
replaces none of them. It is a resource with:

| Part | What it is |
|------|------------|
| `stream/<model>.ydr` | The model (`w_me_*` melee, `w_pi_*` pistol, ...) exported with Sollumz. The texture is embedded |
| `meta/weapon.meta` | `CWeaponInfo`: name, model, slot, damage, fire type, group, flags, HUD stats, display-name key (`WEAPONINFO_FILE`) |
| `meta/weaponarchetypes.meta` | Model archetype: `modelName`, `txdName`, `lodDist` (`WEAPON_METADATA_FILE`) |
| `meta/weaponanimations.meta` | Which clip sets the ped uses: how it holds, swings and moves (`WEAPON_ANIMATIONS_FILE`) |
| `meta/pedpersonality.meta` | Unholster and movement clips per weapon (`PED_PERSONALITY_FILE`); some templates have none |
| `meta/weaponcomponents.meta` | Attachments (clips, scopes, suppressors); guns only (`WEAPONCOMPONENTSINFO_FILE`) |
| `fxmanifest.lua` | Lists the metas as `files` and `data_file` entries |

Writing these metas by hand is the hard part, so start from a template: a working add-on
weapon whose names are placeholders. One such set is "FiveM-AddonWeaponTemplates", which has
one folder per base weapon (BAT, BATTLEAXE, BOTTLE, DAGGER, GOLFCLUB, HAMMER, KNIFE, KNUCKLE,
MACHETE, NIGHTSTICK, POOLCUE, SWITCHBLADE, WRENCH, REVOLVER, REVOLVER_MK2, STUNGUN, STUNGUN_MP,
GRENADELAUNCHER, ACIDPACKAGE). Its placeholders are `WEAPON_IN_GAME_NAME_HERE`,
`WEAPON_MODEL_NAME_HERE`, `NEW_ORDER_NUMBER_HERE` and `SLOT_NAME_HERE`. The skill does not ship
those templates: the user supplies the folder.

## Choose the template

The template decides how the weapon is **held and animated**, so pick the base weapon nearest
in shape and size:

| New weapon | Template |
|------------|----------|
| Hammer, mallet, hatchet, spanner-sized tool | `WEAPON_HAMMER`, `WEAPON_WRENCH` |
| Knife, dagger, short blade | `WEAPON_KNIFE`, `WEAPON_DAGGER`, `WEAPON_SWITCHBLADE` |
| Machete, cleaver | `WEAPON_MACHETE` |
| Bat, pipe, crowbar, long club | `WEAPON_BAT`, `WEAPON_GOLFCLUB`, `WEAPON_NIGHTSTICK` |
| Two-handed axe, long pole | `WEAPON_BATTLEAXE`, `WEAPON_POOLCUE` |
| Sword, long blade | `WEAPON_MACHETE` (one-handed slash) |
| Mace, heavy club | `WEAPON_BAT` (two-handed), `WEAPON_NIGHTSTICK` (one-handed) |
| Bottle or glass | `WEAPON_BOTTLE` |
| Pistol or revolver | `WEAPON_REVOLVER` (needs bones, see below) |
| Throwable | `WEAPON_ACIDPACKAGE` |

## Model: the weapon pose

Melee templates have empty `<AttachPoints />` and no bones, so a melee weapon is a plain
drawable. Build it in this pose:

- **Origin at the grip point**, the centre of where the right hand closes. The game puts the
  model's origin in the hand.
- **+X forward**: from the hand towards the head or tip.
- **Working side towards -Z**: the knife's edge and the hammer's striking face point down.
- Metres, real size, Z up.

`examples/hand_tools/build_hand_tools.py` writes `<tool>_weapon.glb` in this pose
(`POSE` = per-tool rotation). For any model that stands upright (an image-to-3D weapon after
`image_to_3d_cleanup.py`, a prop GLB), `scripts/blender/weapon_pose.py` does it:

```bash
blender -b -P scripts/blender/weapon_pose.py -- --input out/sword.glb --output out/sword_weapon.glb     --grip 0.88 --head down --edge none     # axe with its bit on -X: --edge=-x (with "=")
```

`--grip` is the height above the lowest point where the hand closes (the middle of the handle,
or nearer the pommel on a long weapon); the script finds the handle's centre at that height.
`--head` says whether the head points up or down in the input; `--edge` names the input axis the
working side faces (it ends at -Z), `none` for symmetric weapons (a blade's wide axis becomes Z,
so its edges point up and down). To find the grip, print the width per height band: the handle
is the long narrow run, a guard or head is where the width jumps. **This pose has not been tested in game.** The game's own models
are inside encrypted RPF archives and could not be read here. If the weapon sits wrong in the
hand, rotate the model (for example `Matrix.Rotation(pi, 4, "X")` for an upside-down weapon) and
re-export. The metas do not need to change.

Guns are more work: the revolver template refers to bones (`gun_root`, `gun_gripr`, `WAPClip`,
`gun_cylinder`), and muzzle flash and bullets need a muzzle bone. That needs a Sollumz skeleton.
It is **not covered yet**. Do not ship a gun as a plain drawable and call it done.

## Steps

```bash
# 1. model in the weapon pose -> YDR (the .ytyp it also writes is not used by weapons)
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/hammer_weapon.glb \
    --name w_me_clawhammer --out out/weapons
# 2. resource from the template
python scripts/export/fivem_addon_weapon.py --template <templates>/WEAPON_HAMMER \
    --name WEAPON_CLAWHAMMER --model w_me_clawhammer --ydr out/weapons/w_me_clawhammer.ydr \
    --label "Claw Hammer" --order 10002 --resource out/weapon_clawhammer --test-command
```

The exporter prints `note: lowest point is at Z = ...`. That is expected for a weapon, because
its origin is the grip and not the bottom.

`fivem_addon_weapon.py`:
- copies `meta/*.meta`, replaces the four placeholders and fails if any `*_HERE` is left
- `--label` sets `HumanNameHash` to `WT_<name>` and writes `AddTextEntry` in `client.lua`, so
  the weapon wheel shows the name
- `--order` must be unique across the server's add-on weapons; the slot defaults to `SLOT_<name>`
- `--test-command` adds `/give_<name>` (for example `/give_clawhammer`), which runs
  `GiveWeaponToPed`
- writes `fxmanifest.lua` with `game 'gta5'` and only the metas that exist. Some templates list a
  `weaponcomponents.meta` they do not have.

Then add `ensure weapon_clawhammer` to `server.cfg`, join, and run `/give_clawhammer`.

## Check in game (the user runs this)

- The weapon appears in the wheel with the right name, and the ped holds it by the grip.
- The swing animation matches the shape. If not, pick another template.
- Dropped, it lies on the ground and does not fall through. The exporter embeds the mesh as
  collision.
- Report what was not checked: the pose, the hold and the pickup are not verified until someone
  plays with it.

## Names

- Weapon: `WEAPON_` + A-Z, 0-9, `_`. Model: lowercase, with the GTA prefix for the kind
  (`w_me_` melee, `w_pi_` pistol, `w_ar_` rifle, `w_sb_` SMG, `w_sg_` shotgun, `w_ex_` thrown).
- Avoid names the game already uses (`WEAPON_HAMMER`, `w_me_hammer`), or you replace the base
  weapon instead of adding one.
