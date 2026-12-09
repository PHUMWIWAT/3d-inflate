# Lantern post (sway + light + fireflies, one resource)

A realistic hanging lantern post: a hewn wooden post on a stone plinth and a cobbled pad, an arm
with a diagonal brace, an iron collar and studs, and an iron carriage lantern hanging from a hook on
two chain links. The glass glows, a real light flickers inside it like a candle, the lantern swings
gently in a light breeze, and fireflies drift around it. Model, clip, light and particles all
ship in **one FiveM resource**.

![lantern_sway](preview/lantern_sway.gif)

![night still](preview/still_night.jpg)

| | |
|---|---|
| Technique | Procedural (bpy): bevelled, slightly hand-hewn beams, tapered carriage lantern, torus chain links. UVs per part in its own axes, so the wood grain runs along every beam |
| Size | 1.71 x 1.30 x 2.93 m (arm underside at 2.75 m, lantern bottom at 1.95 m, above the player's head) |
| Triangles | 2,016 |
| Parts → bones | `lantern_post_base` (root, cobbled pad) → `plinth` → `post` → `arm`, `brace`, `iron`; `lantern_post_lantern` (pivot on the hook, -0.675, 0, 2.70) → `lantern_post_glass`. 2 bones: `lantern_post_root`, `lantern_post_lantern` |
| Materials | CC0 PBR from ambientCG: Wood 049 (beams), Metal 063 darkened to wrought iron, Paving Stones 138 (pad), Rock 064 (plinth), all `normal_spec.sps` with normal and spec maps; `lantern_post_glass` amber, `emissive.sps`, emissiveMultiplier 6 |
| Light | Sollumz point light in the glass colour at the glass centre, on the `lantern_post_lantern` bone (it swings with the lantern), intensity 3, range 8 m, corona 0.6, candle flicker |
| Clip (`lantern_anims.json`, 30 fps) | `lantern_sway` 8.0 s loop: a slow swing across the arm (up to ~6°) with two smaller, faster wobbles, a separate swing along the arm and a slight twist on the chain. Whole-number cycles, so no seam |
| Particles | `ptfx_fireflies` attach point at the lantern's centre (static, so the swarm does not swing). Effect `lantern_fx/lantern_fireflies`, cloned from the game's `core/ent_amb_dust_motes` with [`lantern_fx.spec.json`](lantern_fx.spec.json): fewer, longer-lived motes over a ~1 m area, yellow-green, and **emissive 3** so they glow at night |
| Checks | `check_mesh.py` PASS; 360° turntable with the player checked ([sheet](preview/turntable_sheet.jpg)); export read-back: 2 bones, 2,016 tris, clip `lantern_sway`, light on the lantern bone; `.ycd` converted with CodeWalker (RSC7); `.ypt` built and read back with CodeWalker |

## Build and export (one resource)

```bash
# textures (CC0, ambientCG), once
python skills/3d-inflate/scripts/textures/ambientcg.py get Wood049 --out skills/3d-inflate/textures/ambientcg
python skills/3d-inflate/scripts/textures/ambientcg.py get Metal063 --out skills/3d-inflate/textures/ambientcg
python skills/3d-inflate/scripts/textures/ambientcg.py get PavingStones138 --out skills/3d-inflate/textures/ambientcg
python skills/3d-inflate/scripts/textures/ambientcg.py get Rock064 --out skills/3d-inflate/textures/ambientcg

# model, check, rig + clip
blender -b -P examples/lantern_post/build_lantern_post.py -- out/lantern_post_build
python skills/3d-inflate/scripts/validation/check_mesh.py out/lantern_post_build/lantern_post.glb --allow-uv-tiling
python examples/lantern_post/make_anims.py                 # only after changing the motion
blender -b -P skills/3d-inflate/scripts/blender/rig_parts.py -- --input out/lantern_post_build/lantern_post.glb \
    --output out/lantern_post_build/lantern_post_rig.blend --name lantern_post \
    --anim examples/lantern_post/lantern_anims.json --preview out/lantern_post_build/anim_preview

# 1. the animated prop into out/lantern_post: glow, light on the lantern bone, sway that plays by itself
blender -b -P skills/3d-inflate/scripts/export/sollumz_export_animated.py -- \
    --input out/lantern_post_build/lantern_post_rig.blend --name lantern_post --resource out/lantern_post \
    --collision-material WOOD_SOLID_MEDIUM --emissive lantern_post_glass --emissive-strength 6 \
    --light point --light-intensity 3 --light-range 8 --corona 0.6 --light-flash candle \
    --autoplay lantern_sway --test-command

# 2. clip to binary .ycd (CodeWalker). PowerShell 5.1 cannot start a script whose own path has [ ]:
#    run it from the repository by a relative path, and give -Path as a full path
powershell -ExecutionPolicy Bypass -File .\skills\3d-inflate\scripts\export\codewalker_xml_to_binary.ps1 \
    -CodeWalker "E:\path\to\CodeWalker" -Path "C:\full\path\to\out\lantern_post\stream\lantern_post.ycd.xml" -RemoveXml

# 3. fireflies: build the .ypt from the game's dust motes, then add the particles to the SAME resource
set CODEWALKER_DIR=E:\path\to\CodeWalker
python skills/3d-inflate/scripts/export/ptfx_ypt.py build examples/lantern_post/lantern_fx.spec.json --out out/lantern_fx_ypt
blender -b -P skills/3d-inflate/scripts/blender/ptfx_points.py -- --input out/lantern_post_build/lantern_post.glb \
    --model lantern_post --out out/lantern_post_build/lantern_post.ptfx.json
python skills/3d-inflate/scripts/export/fivem_ptfx_resource.py --resource out/lantern_post \
    --points out/lantern_post_build/lantern_post.ptfx.json --ypt out/lantern_fx_ypt/lantern_fx.ypt --test-command
```

Every step ends with `RESULT: OK`. The last one says `merged: particle scripts added to the existing
manifest`: the prop resource keeps its manifest and gets a marked `-- [ptfx]` block. Run it after
step 1 (step 1 rewrites the manifest).

The resource, `out/lantern_post/`:

```text
fxmanifest.lua            prop manifest + client_anim_auto.lua + the [ptfx] block
client_anim_auto.lua      loops lantern_sway on every lantern_post near the player (random phase each)
client_anim_test.lua      /animprop, /propclip (test helper)
config.lua, client.lua    attaches lantern_fx/lantern_fireflies to every lantern_post
client_ptfx_test.lua      /ptfx_debug, /ptfx_list, /ptfx_set (test helper)
stream/lantern_post.ydr   skinned drawable, PBR textures, glass glow, light (about 5 MB)
stream/lantern_post.ytyp  archetype with the clip dictionary
stream/lantern_post.ycd   the sway clip (binary)
stream/lantern_fx.ypt     the firefly effect (GTA V Legacy build)
```

In game: `ensure lantern_post` in `server.cfg` (one line), then
`/animprop lantern_post lantern_post lantern_sway loop` spawns one in front of you. Any other copy
(placed in a map or spawned by another script) sways and gets fireflies by itself.
Remove the two `*_test.lua` lines from the manifest for production.

Night preview (Eevee, bloom; the GIF and still above):

```bash
blender -b -P examples/lantern_post/render_lantern.py -- --input out/lantern_post_build/lantern_post_rig.blend \
    --out out/lantern_post_build/night
blender -b -P examples/lantern_post/render_lantern.py -- --input out/lantern_post_build/lantern_post_rig.blend \
    --out out/lantern_post_build/frames --clip lantern_sway --step 2
```

## Limits (not verified in game)

- Not spawn-tested in FiveM yet: the sway clip, the auto-play script, the light on a moving bone and
  the fireflies are all read back or built correctly, but nobody has seen them in game.
- The fireflies in the GIF are a Blender stand-in (glowing points on looping paths). In game they are
  the cloned dust motes: drifting soft glow sprites that fade in and out, not insects that fly paths.
  `emissive` is new and its brightness is a guess; tune `emissive`, `size`, `rate` and `spread` in
  the spec and build again, or try looks live with `/ptfx_set 1 <effect> <scale>`.
- `lantern_fx.ypt` is built for GTA V Legacy (FiveM's default). Clients on the Enhanced build will
  not see the fireflies until a `stream_enhanced/` build is added.
- The glass is opaque (no see-through glass in this export); the glow is a constant emissive colour
  and the flicker comes from the light, not the glass.
- The drawable is about 5 MB, mostly the four 1024 PBR sets. Use `--texture-size 512` on the export
  for a lighter prop.

Materials: Wood 049, Metal 063, Paving Stones 138 and Rock 064 from ambientCG.com, CC0 1.0.
