# Workflow: PNG or model → FiveM prop

End-to-end steps an agent follows to turn an image (or a finished GLB/OBJ/FBX) into a prop that
spawns in FiveM. Commands run from the skill root. `blender` means the user's Blender 4.2+ with
Sollumz installed and enabled (see `references/fivem-assets.md` → Setup).

## 1. Build the model (skip if you already have one)

```bash
python scripts/blender/inflate_from_png.py --input art/bear.png --output out/bear.glb \
    --preset plush --height-m 0.5
```

Pick the preset and real-world size from `references/inflate-workflow.md` and `references/scale/`.

## 2. Check it

```bash
python scripts/validation/check_mesh.py out/bear.glb
blender -b -P scripts/blender/render_preview.py -- --input out/bear.glb --out out/preview --with-ped
```

Look at the preview. Fix size, silhouette or texture problems now — they are cheaper here than in
game. Rules: `references/quality-control.md`.

## 3. Export

One prop to a folder:

```bash
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/bear.glb --name bear_plush --out out/fivem
```

A ready-to-start resource (run again per prop; the manifest is regenerated each time):

```bash
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/bear.glb  --name bear_plush \
    --resource out/my_props --collision-material CLOTH --test-command
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/sign.glb  --name shop_sign \
    --resource out/my_props --collision-material WOOD_SOLID_MEDIUM --test-command
```

A glowing sign: `--emissive auto` makes every material with emission in the source glow;
`--emissive Neon` picks materials by name (the rest stays `default.sps`). The glow colour is the
material's texture, so paint the glowing faces in the colour you want.

```bash
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/sign.glb  --name neon_sign \
    --resource out/my_props --emissive Neon --emissive-shader emissivestrong --emissive-strength 6
```

Emissive does not light anything around it. For light that spreads onto the ground and walls,
add a real Sollumz light: `--light point` (or `spot`) is placed at the glowing faces in their
colour, with a soft corona halo. On the animated export it follows the bone that moves the glow.

```bash
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/lamp.glb --name street_lamp \
    --resource out/my_props --emissive Bulb --emissive-shader emissivestrong \
    --light spot --light-intensity 8 --light-range 12 --corona 1.5 --light-hours night
```

Read the summary. It must end with `RESULT: OK` (exit 0). `PROBLEMS` (exit 1) lists what to fix;
exit 2 is an error before anything was written.

```text
SOLLUMZ EXPORT
model: bear_plush  ytyp: bear_plush  target: gen8  collision: mesh  lodDist: 100
tris: 2310  dimensions (m): 0.338 x 0.256 x 0.500  (X x Y x Z)
wrote: .../stream/bear_plush.ydr  (41,402 bytes)
wrote: .../stream/bear_plush.ytyp  (534 bytes)
wrote: .../fxmanifest.lua  (ytyps: bear_plush)
read-back: ok, 2310 tris, 1 bound object(s), texture embedded
RESULT: OK
```

## 4. Test in game (needs the user's server)

The agent cannot run FiveM. Hand over these steps:

1. Copy the resource folder into the server's `resources/`.
2. Add `ensure my_props` to `server.cfg` (or run `refresh` then `ensure my_props` in the console).
3. In game: `/spawnprop bear_plush` — the prop appears 1.5 m in front, facing the player.
   `/delprops` removes the spawned props.
4. Check: right size next to the ped, texture visible, cannot walk through it, no errors in F8.
5. For production, delete `client_spawn_test.lua` and its `client_script` line.

## Troubleshooting

| Symptom | Likely cause / fix |
|---------|--------------------|
| `model ... is not loaded` | Resource not started, or the `.ytyp` is missing from `data_file 'DLC_ITYP_REQUEST'` |
| Prop invisible, collision works | Wrong game target: use `--gen gen8` for normal FiveM |
| White / pink texture | Texture not embedded — check the summary says `texture embedded` |
| Walks through it | Exported with `--collision none`, or the prop is very thin (signs: add `--thickness`) |
| Floats or sinks | Origin not at the bottom centre — the summary prints a `note:` about the lowest Z |
| Pops out too early | Raise `--lod-dist` |
| Two props replace each other | Same `--name` or the same `--ytyp` used twice |
