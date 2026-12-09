# Brewing station steam in Catalyst (custom `.ypt`)

A kit for building the cauldron steam yourself in **Cfx Catalyst**, so it looks like a soft,
billowing steam instead of the game's thin `core/ent_amb_steam` vent plume. The attach points stay
the same; only the effect changes. Background: `docs/15-particles-ptfx-catalyst-fivem.md`.

What is here:

| File | Use |
|---|---|
| `textures/brew_steam_puff.dds` | Main sprite: a wispy steam puff, white, shape in alpha (BC3, 256 px) |
| `textures/brew_steam_soft.dds` | Plain soft round sprite, for the small flask wisp if the puff looks too clumpy there (BC3, 128 px) |
| `textures/*.png` | The same images to look at; `*.json` how they were made |

Rebuild the textures: `python skills/3d-inflate/scripts/textures/ptfx_sprite.py --procedural smoke --size 256
--seed 20 --name brew_steam_puff --out examples/brewing_station/catalyst/textures` (and `--procedural soft
--size 128 --name brew_steam_soft`).

## Names (must match exactly)

| Thing in Catalyst | Name |
|---|---|
| Collection (becomes the `.ypt`) | `brew_fx` |
| Effect for the cauldron (ParticleEffectRule) | `brew_cauldron_steam` |
| Effect for the flask (ParticleEffectRule) | `brew_flask_wisp` |
| Particle Rule, shared by both | `brew_steam_look` |
| Emitter Rules | `brew_cauldron_spawn`, `brew_flask_spawn` |

One Particle Rule serves both effects (Catalyst reuses rules by name); each effect gets its own
Emitter Rule, so the flask is smaller and slower with the same look.

## Build it

The numbers below are **starting points**. Field names in **bold** are the ones Catalyst's documentation
uses; for the others pick the matching field on the node. The docs do not state units, so judge
size and speed by eye in the preview (Wireframe mode shows a particle's true size): the cauldron
mouth is about 0.4 m across and the steam should rise about 0.8-1 m before it fades.

1. **New Project** → **Add Collection** `brew_fx` → **Add Effect** `brew_cauldron_steam`.
2. Textures tab → import `textures/brew_steam_puff.dds` (and `brew_steam_soft.dds`) into `brew_fx`.
3. **ParticleEffectRule** `brew_cauldron_steam`:
   **Duration (Min)/(Max)** 2.0 s · **Number of Loops** `-1` (looped: the resource uses looped natives) ·
   **Color Tint** white · **Zoom Scalar** 1.
4. **ParticleEventEmitter** (connect to the Effect Rule's Event Emitters): **Start Time** 0 %, **End Time** 100 %.
5. **ParticleEmitterRule** `brew_cauldron_spawn` (into the Event Emitter):
   - **Creation Domain**: a ParticleDomain `Cylinder`, Outer Size ≈ 0.18 × 0.18 × 0.02 (radius of the brew),
     Inner Size 0, lying flat: particles are born across the liquid surface.
   - **Target Domain**: a ParticleDomain `Sphere` about 1 m straight up, Outer Size ≈ 0.25: launches
     the puffs upward with a little spread.
   - **Spawn Rate Over Time** min 10 / max 14 · **Spawn All At Once** off ·
     **Particle Life** min 2.0 / max 3.0 s · **Speed Scalar** min 0.25 / max 0.4 · **Size Scalar** 1.
6. **ParticleRule** `brew_steam_look` (into the Event Emitter):
   - Draw Command: **ParticleDrawSprite**, Shader: **SpriteShader** technique `RGBA_lit_soft` (lit by the
     scene, soft where it meets the cauldron), **Texture Map** `brew_steam_puff`.
   - **Blend Mode** `Normal` (steam covers, it does not glow) · **Write To Depth** off.
   - **Color** (`ParticleBehaviorColor`): **Color Timing** `Point`. **Color (Min)** keyframes over the
     particle's life: 0 % RGB 0.88, 0.96, 0.88 alpha 0 · 15 % alpha 0.35 · 60 % RGB 0.95 alpha 0.2 ·
     100 % alpha 0 (fades in, lingers, fades out; the faint green at birth picks up the brew).
     **Color Max Enable** on with a slightly greyer Max for variety. **Glow Brightness** 0.
   - **Size**: grows from ≈ 0.15 at birth to ≈ 0.6 at death.
   - **Rotation**: random start angle 0-360, slow spin ±20 °/s (hides that every puff is one sprite).
   - **Dampening**: medium, so puffs slow down as they rise and spread.
   - **Noise**: small, for a gentle wobble.
   - **Wind**: on, so the steam leans with the game's wind (optional).
   - Leave Collision, Light, Decal and the rest empty.
7. Second effect: **Add Effect** `brew_flask_wisp` with its own Event Emitter, a new Emitter Rule
   `brew_flask_spawn` and the **same** Particle Rule `brew_steam_look`:
   Creation Domain `Sphere` Outer Size ≈ 0.02 (the flask mouth) · Target Domain `Sphere` ≈ 0.6 m up,
   Outer Size 0.1 · **Spawn Rate Over Time** 4 / 6 · **Particle Life** 1.5 / 2.2 · **Speed Scalar** 0.15 / 0.25 ·
   **Size Scalar** 0.35. If the puff looks blotchy at that size, give this effect its own Particle Rule
   (copy of `brew_steam_look`) with **Texture Map** `brew_steam_soft`.
8. Check in **Preview** mode with all three random presets and in **Simulation** mode (whole lifetimes).
   If nothing shows, see Catalyst's troubleshooting list (most often: no Draw node, or alpha keyframed to 0).
9. **File → Export YPT** (Ctrl+E): tick the `brew_fx` collection, choose **Legacy and Enhanced**, export to
   `out/catalyst/`. Fix every validation error. You get `brew_fx_legacy.ypt` and `brew_fx_enhanced.ypt`.
   Also **Save Project** (`.ctlst`) outside the Catalyst install folder.

## Put it in game

```bash
python skills/3d-inflate/scripts/export/fivem_ptfx_resource.py --resource out/brewing_fx \
    --points out/brewing_props/ptfx --depends brewing_props --test-command \
    --ypt out/catalyst/brew_fx_legacy.ypt --ypt out/catalyst/brew_fx_enhanced.ypt \
    --override cauldron_steam=brew_fx/brew_cauldron_steam*1 \
    --override flask_wisp=brew_fx/brew_flask_wisp*1
```

The output should list `attach: ... -> brew_fx/brew_cauldron_steam` and `brew_fx/brew_flask_wisp`, with no
"not streamed" note for `brew_fx`. Copy `out/brewing_fx` to the server, `restart brewing_fx`, spawn the
station. Size in game: change the scale live with `/ptfx_set 1 brew_fx/brew_cauldron_steam 1.3`, then
write the value you like into `--override ...*<scale>`. Bigger changes (rate, life, colour) go back into
Catalyst and a new export.

Not tested yet: this recipe has not been built in Catalyst or seen in game. Report what you change, so the
recipe can be corrected.
