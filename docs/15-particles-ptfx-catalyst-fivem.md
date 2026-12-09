# 15 — Particle Effects (PTFX) for FiveM with Cfx Catalyst

> Status: research notes (§1–§9, §11) plus the **implementation in the skill (§10)**: attach points on
> models, sprite textures, `.ypt` building through CodeWalker (§12) and a FiveM resource generator,
> tested offline and **in game for a prop**
> (brewing station: effects play at the attach points).
> Scope: **FiveM (GTA V) first.** RedM is noted at the end only.

## Sources and how sure each part is

| Source | What it gave | Confidence |
|---|---|---|
| Official docs: [docs.fivem.net/docs/catalyst](https://docs.fivem.net/docs/catalyst/), [Overview](https://docs.fivem.net/docs/catalyst/overview/), [Example Project](https://docs.fivem.net/docs/catalyst/example-project/) | Install, interface, effect structure, export, FiveM resource example | Official (read 2026-12-09) |
| Static inspection of `catalyst-setup.exe` (REA + 7-Zip listing/extraction, **never run**) | Installer layout, bundled libraries, internal node/type names, telemetry, update URL, CLI flags | Observed in the shipped file; behavior **not** observed at runtime |
| The ChatGPT share link the user supplied | Only the two questions are visible; the answer shows "This response couldn't load" | **No content** — nothing in this doc comes from it |
| Our own knowledge of FiveM natives | Native list in [Scripting](#5-scripting-the-effect-in-fivem) beyond the official example | **To verify** against the native reference before we rely on it |

---

## 1. What Catalyst is

Catalyst is a **node-based particle effect editor for GTA V**, made by Cfx.re (the installer's version info
says company "Rockstar Games", product "Catalyst"). You build an effect as a node graph, watch it simulate live,
and export a **`.ypt`** (particle dictionary) for **GTA V Legacy**, **GTA V Enhanced**, or both.

| | |
|---|---|
| Makes | Fire, smoke, sparks, dust, water, light, decals |
| Workflow | Node graph + keyframe timeline + live preview |
| Output | `<name>.ypt` — with both targets: `<name>_legacy.ypt` and `<name>_enhanced.ypt` |
| Platform | Windows 10/11, per-user install, no admin, works fully offline |
| Install path | `%LOCALAPPDATA%\Cfx\Catalyst` (do **not** save projects there — uninstall deletes the folder) |
| Download | Cfx Portal |

**It does:** create effects, import existing `.ypt` to edit or learn from, group effects into collections
(one collection = one exported `.ypt`), use the game's own textures/meshes from `core.ypt` (read-only
"Global" pool), import your own `.dds` textures and `.ydr` meshes.

**It does not:** create or edit textures (needs finished `.dds`), model meshes (needs finished `.ydr`),
pack RPFs or install into the game, place effects in the world or script triggers.

→ This is where **our skill fits**: Blender + Sollumz already produce `.ydr`, and we can produce `.dds`
sprite sheets. Catalyst assembles them into effects. See [§8](#8-how-this-fits-the-skill).

### File types

| Extension | Meaning |
|---|---|
| `.ctlst` | Catalyst project (format undocumented — see open questions) |
| `.ypt` | Particle dictionary, import and export |
| `.dds` | Textures |
| `.ydr` | Meshes (drawables) for Draw Model particles |
| `ptxclipregions.dat` | Sprite-sheet ("clip region") data for **all** particle textures in the game |

The installer registers `.ctlst` → Catalyst, and adds **"Import in Catalyst"** to the `.ypt` right-click menu
(without becoming the default `.ypt` handler, so OpenIV/CodeWalker are unaffected).

### Pointing Catalyst at the game

On start it finds GTA V in the registry and loads `core.ypt` in the background as the **Global** pool.
If that fails, a dialog asks for `GTA5.exe`, `GTA5_Enhanced.exe` or a `core.ypt` file. Without GTA V the
tool still works, but you must import your own `.dds` / `.ydr`.

Global assets are **referenced by name on export, never embedded** — the game resolves them at runtime.
Non-global assets must be embedded in the effect's own collection (right-click asset → **Copy To** → collection).

---

## 2. How an effect is built (five layers)

```
Particle Effect Rule        <- the name you trigger in script, e.g. "fire_campfire"
└── Event Emitter           <- a timeline entry: Start % / End % of the effect's playback
    ├── Emitter Rule        <- WHERE / WHEN / HOW MANY particles are born
    │   └── Domains         <- Creation (spawn volume), Target (launch direction), Attractor
    └── Particle Rule       <- WHAT one particle looks like and does
        ├── Draw node       <- REQUIRED: Draw Sprite / Draw Trail / Draw Model
        └── Behaviors       <- optional, 17 slots: colour, size, physics, light, collision...
```

| Layer | Key settings |
|---|---|
| **Effect Rule** | Duration min/max, Number of Loops (`-1` forever, `0` once, `N`), Color Tint, Zoom Scalar, culling, Collision Type / Search Range |
| **Event Emitter** | Start/End time, playback speed, per-event size and tint. End stops *spawning*, live particles finish their life |
| **Emitter Rule** | Creation/Target/Attractor domain, Spawn Rate Over Time, Spawn All At Once (burst), Particle Life, Speed/Size Scalar |
| **Domain** | Shapes `Box`, `Sphere`, `Cylinder`, `Attractor`; spawns between Inner and Outer Size (Inner 0 = solid) |
| **Particle Rule** | Draw Command, Blend Mode (`Add` = glow for fire/sparks), Write To Depth (keep **off** for translucent), behaviors, effect spawner |

Rules are **reused by name**: one Particle Rule (e.g. `smoke_grey_soft`) can serve many effects, each with
its own Emitter Rule. Editing it changes every effect that uses it.

### Draw nodes

| Draw node | Renders as | Needs |
|---|---|---|
| Draw Sprite | Camera-facing textured card | Sprite Shader + texture |
| Draw Trail | Ribbon along the particle path | Trail Shader |
| Draw Model | 3D mesh | One or more ParticleDrawable (`.ydr`) |

Sprite Shader techniques seen in the binary (the example project uses `RGBA_lit`):
`RGBA_lit`, `RGBA_lit_soft`, `RGBA_lit_screen`, `RGBA_lit_normalspec`, `RGBA_soft`, `RGBA_screen`, `RGBA_proj`,
`RGB_lit`, `RGB_lit_soft`, `RGB_lit_screen`, `RGB_soft`, `RGB_screen`, `RGB_refract`, `RGB_soft_refract`,
`RGB_lit_screen_refract_normalspec`. *(String list from the exe — the exact menu may differ.)*

### Behaviors (17 slots)

| Group | Behaviors |
|---|---|
| Look over time | Color, Size, Rotation |
| Movement | Acceleration, Dampening, Noise, Wind, River, Attractor, Matrix Weight |
| World | Collision, Z Cull |
| Extra output | Light, Fog Volume, Decal, Decal Pool, Liquid |

Silent dependencies (no error is shown):
- **Attractor** behavior needs an **Attractor Domain** on the Emitter Rule.
- **Decal / Decal Pool / Liquid** and **chained effect on impact** need **Collision** on the same Particle Rule.

**Color behavior** is the one you use most: RGBA curves over the particle's life (fade = keyframe alpha to 0),
Glow Brightness (pair with `Add` blend), Color Timing `Point` (per particle — usually right), Color Max Enable
(random blend Min↔Max), Allow Outer Tinting. Final colour = node × Event tint × Effect tint.
For real light on the surroundings add a **Light** behavior with *Color From Particle*.

### Evolutions and chained effects

- **Evolutions** — named 0–1 sliders that blend keyframes toward an alternate set. Every Particle Rule has a
  built-in **LOD** evolution (camera distance). Up to **five custom** ones (e.g. `Heat`, `Damage`) can be
  **driven from script** → see `SetParticleFxLoopedEvolution` in §5.
- **Chained effects** — a particle spawns a whole other Effect Rule at a point in its life or on impact
  (firework burst, sparks leaving smoke).

### Randomness

Min/Max fields roll a random value per particle; each in-game spawn has a random seed. The preview has three
deterministic seed presets. **ParticleBiasLink** nodes tie several properties to the same roll.

### What you see when something is missing

| Left out | Result |
|---|---|
| Draw node | Particles exist but are invisible (**most common**) |
| Shader on Sprite/Trail | Nothing drawn |
| Texture on Sprite Shader | Nothing drawn |
| Event Emitter on Effect Rule | Plays its duration, shows nothing |
| Creation Domain / Outer Size 0 | All spawn from one point |
| Target Domain / Speed Scalar 0 | No movement |
| Particle Life 0 | Particles die instantly |
| Spawn All At Once off | Burst becomes a steady stream |

---

## 3. The editor in short

- **Library panel**: Effects (collections → effects → event emitters → domains), Textures, Drawables, each with
  the read-only Global group.
- **Node graph**: right-click → Create Node (categories Structure, Particle Rule, Behavior, Evolution; menu uses
  internal names like `ParticleBehaviorColor`). `H` disables nodes.
- **Timeline**: *Keyframes* mode (0–100 % of the Effect Rule) and *Simulation* mode (until all particles die,
  read-only). Editing needs a keyframe or **auto-keyframe** on. Diamond colours: blue none, green interpolated,
  yellow keyframe here.
- **Preview**: Editor (particles + wireframes + domain gizmos), Preview (as in game), Wireframe (bounds),
  Simulation (dots).
- Shortcuts: `Ctrl+N/O/S` project, `Ctrl+I` import YPT, `Ctrl+E` export YPT, `Space` play, `Home` reset,
  `F` full simulation, `F2` rename, `Ctrl+D` duplicate. All remappable in Settings → Preferences.

### Clip regions (animated sprite sheets)

1. Open a texture → set rows × columns → **Create Clip Regions** → adjust tiles → *Preview Animation*.
2. On **ParticleDrawSprite**: Texture Frame min `0`, Texture Frame max and Last Frame `rows*cols-1`,
   Enable Texture Animation `true`, Match Remaining Life `true` (7×7 sheet → `48`).

> **FiveM caveat (important):** clip regions are **not stored in the `.ypt`**. The game reads one global
> `ptxclipregions.dat` (shipped in `update.rpf`) for every particle texture. Catalyst exports a new one and
> lets you pick the game's file as a base so existing entries are kept. Whether and how a FiveM resource can
> safely replace this one global file is **not covered by the docs — to verify** before we use animated
> sprite sheets in a release. Single-frame sprites avoid the issue.

---

## 4. Exporting

1. File → **Export YPT** (`Ctrl+E`) → Browse to an output folder.
2. Choose **Legacy**, **Enhanced** or both (both → `_legacy` / `_enhanced` suffixes).
3. Read the **validation list** (each entry names its node). Errors must be fixed; warnings usually too.
4. Only collections with their **export checkbox** ticked are written.

Facts from the binary worth knowing:
- Internal type names show two serializers: `gen8` (Legacy) and `gen9` (Enhanced), RSC7 resources.
- Error string: *"Gen8 render targets require a script_rt_ texture name"* — a Legacy render-target texture must
  be named `script_rt_*`.
- Enhanced export needs the effect's shader to be in Catalyst's embedded Gen9 shader registry
  (*"effect is absent from Materia's Gen9 shader registry"*) — so not every Legacy shader may export to Enhanced.

---

## 5. Scripting the effect in FiveM

### Resource layout (official example)

```
resources/my-particles/
├── fxmanifest.lua
├── client.lua
├── stream/              <- <name>.ypt (Legacy build)
└── stream_enhanced/     <- <name>.ypt (Enhanced build; loads only for Enhanced clients)
```

> Note: the docs say to put the Enhanced file in `stream_enhanced`. Since export with both targets adds
> `_legacy` / `_enhanced` suffixes, **rename each file back to the same dictionary name** (e.g. both
> `my_fx.ypt`) so one script works for both clients. *(Our inference — to verify in game.)*

```lua
-- fxmanifest.lua
fx_version 'cerulean'
game 'gta5'
client_script 'client.lua'
```

```lua
-- client.lua (condensed from the official example)
RegisterCommand("ptfx_test", function()
    local dict, effect = "new_collection", "new_effect2"   -- ypt file name, ParticleEffectRule name
    RequestNamedPtfxAsset(dict)
    while not HasNamedPtfxAssetLoaded(dict) do Wait(0) end
    local p = GetEntityCoords(PlayerPedId())
    UseParticleFxAssetNextCall(dict)
    local handle = StartParticleFxLoopedAtCoord(effect, p.x, p.y, p.z, 0.0, 0.0, 0.0, 1.0, false, false, false, 0)
end, false)
```

`server.cfg`: `ensure my-particles`.

> The official example **never stops** its looped effect. In real code keep the handle and call
> `StopParticleFxLooped(handle, false)`, and `RemoveNamedPtfxAsset(dict)` when done.

### Natives we expect to use *(from our knowledge — verify on the native reference)*

| Need | Native |
|---|---|
| Load / unload dictionary | `RequestNamedPtfxAsset`, `HasNamedPtfxAssetLoaded`, `RemoveNamedPtfxAsset` |
| Select dictionary for the next call | `UseParticleFxAssetNextCall` (alias `UseParticleFxAsset`) |
| One-shot (Number of Loops ≠ -1) | `StartParticleFxNonLoopedAtCoord`, `StartParticleFxNonLoopedOnEntity`, `StartParticleFxNonLoopedOnPedBone` |
| Looped | `StartParticleFxLoopedAtCoord`, `StartParticleFxLoopedOnEntity`, `StartParticleFxLoopedOnEntityBone`, `StartParticleFxLoopedOnPedBone` |
| Stop | `StopParticleFxLooped`, `RemoveParticleFx`, `RemoveParticleFxFromEntity`, `RemoveParticleFxInRange` |
| Tweak a running loop | `SetParticleFxLoopedEvolution(handle, "heat", 0.0–1.0, false)`, `SetParticleFxLoopedColour`, `SetParticleFxLoopedAlpha`, `SetParticleFxLoopedScale`, `SetParticleFxLoopedOffsets` |
| Others see it | `StartNetworkedParticleFxNonLoopedAtCoord` / `...OnEntity`, `StartNetworkedParticleFxLoopedOnEntity` — or trigger the local native on every client via an event / state bag |

Rules of thumb:
- Particle effects are **client-local** unless started with a networked native or triggered on every client.
- Use **looped** natives only for effects whose Effect Rule loops (`-1`); one-shots for bursts.
- Custom evolutions named in Catalyst are what `SetParticleFxLoopedEvolution` drives.

---

## 6. What the installer contains (static inspection)

Target: `catalyst-setup.exe`, 10,021,360 bytes, SHA-256
`878f6d5b3b729dad60ca96b0b885a1b5149b3298ff106484500a05d97cb71a5a` (REA evidence
`ev_6ebbf549…434c`). It was **listed and unpacked only, never executed**.

| Item | Finding |
|---|---|
| Installer | NSIS 3 (Unicode) stub with a 9.7 MB appended payload; Authenticode certificate table present (signature **not** verified) |
| Payload | `Catalyst.exe` (~14.7 MB, native C++/MSVC x64), `D3D12\D3D12Core.dll` + `d3d12SDKLayers.dll` (D3D12 Agility SDK), `license-attribution.txt`, uninstaller |
| Build date | Files dated 2026-11-13 |
| Third-party libs | cpptrace, DirectX Shader Compiler, DirectX-Headers, DirectXMath, DirectXTex, FreeType, GLM, libdeflate, LunaSVG, RapidJSON, **RmlUi** (HTML/CSS-style UI), sentry-native, xorstr |
| Internals | Engine types `rage::gta5::gen8::*` and `gen9::*`: `ParticleEffectRule`, `ParticleEmitterRule`, `ParticleRule`, `ParticleEventEmitter`, `ParticleDomainObj`, `ParticleEvolution`, `ParticleBiasLink`, `ParticleEffectSpawner`, 24 `ParticleBehaviour*` types (the 17 editor behaviors plus Age, AnimateTexture, Velocity, Pause and the Sprite/Trail/Model draw types) |
| Node registry | Catalyst nodes mirror those types 1:1 (`ParticleDrawSpriteNode`, `SpriteShaderNode`, `TrailShaderNode`, `ParticleBehaviourLightNode` …) |
| CLI flags | `--import` (used by the `.ypt` right-click entry), `--update` |
| Updates | Checks `depot.cfx.re/public/p/catalyst/u/` |
| Telemetry | Sentry crash reporting with a telemetry prompt / setting (`showTelemetryPrompt`) |
| Licence | Cfx platform licence: use only to create particle-effect UGC for Cfx "Creator Services" |
| Single instance | Mutex `Local\CfxCatalyst` |

Takeaway: there is **no scripting/API surface** observed (no Python/Lua host, no batch CLI besides `--import` /
`--update`). Automation would have to go through the `.ctlst` project file or by generating `.ypt` with other
tools — both unverified.

---

## 7. Recommended FiveM workflow

1. **Learn by importing**: right-click a game `.ypt` (e.g. from `core.ypt` or a DLC) → *Import in Catalyst*,
   take its effects apart.
2. **Prepare assets outside Catalyst**:
   - Sprite textures → `.dds` (BC3/DXT5 with alpha for soft sprites; power-of-two sizes).
   - Mesh particles (debris, leaves, shells) → low-poly `.ydr` from Blender + Sollumz (our existing pipeline).
3. **Build in Catalyst**: collection named like the dictionary you will request in script (e.g. `myfx_core`),
   effects named with a prefix (`myfx_campfire`), reuse Particle Rules by name.
4. **Check** in Preview mode with all three random presets and in Simulation mode for lifetimes.
5. **Export** Legacy + Enhanced, fix every validation error.
6. **Package** as a FiveM resource (`stream/`, `stream_enhanced/`, `fxmanifest.lua`, `client.lua`).
7. **Test in game**: `restart my-particles`, spawn with a test command, watch FPS / particle count.

Budget guidance (ours, not from the docs): keep spawn rates and lifetimes low, prefer the built-in LOD
evolution to thin out far effects, keep Light and Fog Volume behaviors for hero effects only.

---

## 8. How this fits the skill

| Step | Who does it |
|---|---|
| Sprite / sprite-sheet `.dds` textures | **Skill** — `scripts/textures/ptfx_sprite.py` (§10) |
| Mesh particles `.ydr` | **Skill** (Blender + Sollumz, existing pipeline) |
| Where the effect sits on a model | **Skill** — `ptfx_*` empties → `ptfx_points.py` / `sollumz_export_ydr.py` (§10) |
| Effect graph `.ypt` | **Skill** — `ptfx_ypt.py` clones and tunes game effects through CodeWalker (§12); fully new effects: **user in Catalyst** |
| FiveM resource (`fxmanifest.lua`, `client.lua`, folders) | **Skill** — `fivem_ptfx_resource.py` (§10) |
| Clip regions `ptxclipregions.dat` | Avoid until the FiveM streaming question is answered |

### Why not the `.ytyp` particle extension

A `.ytyp` archetype can carry a particle extension (`CExtensionDefParticleEffect`), and the installed
Sollumz 2.9 can write one (`archetype.new_extension("CExtensionDefParticleEffect")`, fields `fx_name`,
`fx_type`, `offset_position`, `offset_rotation`, `bone_tag`, `scale`, `probability`, `flags`, `color`).
It would make the game start the effect on every copy of a prop with no script. But it stores only an
**effect name, no dictionary**, and as far as we know the game resolves that name through its own
entity-effect table, not through a streamed `.ypt`. Whether a custom Catalyst effect can be used that way
in FiveM is unknown, so the skill uses the script route (natives with an explicit dictionary) and keeps
the extension as an open question.

---

## 9. Open questions

1. **`.ctlst` format** — is it JSON/XML we could generate or patch? (Needs one saved sample project to inspect.)
2. **`ptxclipregions.dat` in FiveM** — can a resource stream a replacement safely, and does it clash with other
   servers' resources?
3. **Legacy/Enhanced file names** — confirm that both builds should share one name in `stream/` and
   `stream_enhanced/`.
4. **Natives** — confirm the list in §5 (names, argument order) against the FiveM native reference.
5. **Networking pattern** — networked natives vs. event fan-out for our use cases.
6. ~~Should the skill produce `.ypt` itself?~~ **Answered: yes, by cloning game effects through
   CodeWalker** (§12). Still open: whether a dictionary with its own textures and clip regions works.
7. **`.ytyp` particle extension with a custom dictionary** — can `CExtensionDefParticleEffect` play a
   streamed Catalyst effect in FiveM (no script needed)? See §8.
8. **Bone-space offsets** — does an offset measured in the Blender bone's rest frame land in the same
   place on the GTA bone after the Sollumz export (animated props)?

---

## 10. Implementation in the skill (particles on models)

Agent-facing guide: `skills/3d-inflate/references/fivem-particles.md`. Pipeline:

```
model (.blend/.glb) with ptfx_* empties ──► sollumz_export_ydr.py ──► stream/<prop>.ydr + ptfx/<prop>.ptfx.json
                                         └► ptfx_points.py (rigs, weapons, vehicles, peds) ──► <model>.ptfx.json
ptfx_sprite.py ──► <sprite>.dds (BC3) ──► user builds the effect in Catalyst ──► <dict>_legacy/_enhanced.ypt
*.ptfx.json + --attach + .ypt ──► fivem_ptfx_resource.py ──► FiveM resource (config.lua + client.lua)
```

| File | What it does |
|---|---|
| `scripts/blender/ptfx_points.py` | Attach points = empties named `ptfx_*` (+Z = effect up) with custom properties `effect`, `dict`, `scale`, `loop`, `interval`, `range`, `color`, `alpha`, `ped_bone`, `evo_<name>`. `add_point()` for build scripts; CLI writes `<model>.ptfx.json` (`3d-inflate-ptfx/1`). Points parented to a bone are stored in that bone's space with the bone name |
| `scripts/export/sollumz_export_ydr.py` | Reads the points before joining the meshes and writes `<resource>/ptfx/<name>.ptfx.json` (or next to the `.ydr`). New flags `--ptfx-dict`, `--ptfx-effect` |
| `scripts/textures/ptfx_sprite.py` | Procedural starter sprites (`soft`, `spark`, `ring`, `smoke`) or a power-of-two sprite sheet from frames; PNG + BC3 `.dds` + JSON with the Catalyst clip-region settings; `--additive` for Add blending |
| `scripts/export/dds.py` | New `write_bc3_dds()` (DXT5, smooth alpha) next to BC1; CLI `--alpha` |
| `scripts/export/fivem_ptfx_resource.py` | Resource: `.ypt` to `stream/` or `stream_enhanced/` by suffix, `config.lua` from the points and `--attach` specs (`TARGET:MODEL:DICT/EFFECT[@x,y,z][~rot][#bone][*scale][!]`), `client.lua`, optional test commands, `dependency` on the prop resource; `--override LABEL=DICT/EFFECT[*scale]` swaps the effect of a point from the model (game effect while testing, Catalyst effect later). Worked hand-off kit: `examples/brewing_station/catalyst/` |
| `templates/fivem/client_ptfx.lua` | Runtime: scans `CObject`/`CVehicle`/`CPed` pools and held weapons near the player, starts looped effects on entity / entity bone / ped bone, replays one-shots, stops on range or delete, applies colour/alpha/evolutions; exports `PlayOnEntity`, `PlayAtCoord`, `StartOnEntity`, `Stop`, `SetEvolution`; `/ptfx_debug` markers |
| `templates/fivem/client_ptfx_test.lua` | `/ptfx`, `/ptfx_once`, `/ptfx_hand`, `/ptfx_stop`, `/ptfx_list` |
| `tests/run_ptfx_tests.py` | 21 cases: BC3 decoded by Pillow, sprites, resource layout and config, bad specs, points from `.glb` extras and a bone in `.blend`, Sollumz export writing the JSON |

Targets: `object` (props, by model), `vehicle` (by model, bones by name such as `exhaust`), `ped` (by
model, or `player` for every player ped; ped bone ids), `weapon` (the weapon object a ped holds, by
weapon model such as `w_me_clawhammer`).

**Verified:** all of the above offline (tests pass; the Sollumz export still reads back OK with points in
the file). **Verified in game (FiveM, 2026-12-09):** the brewing station example. The generated resource
loads, the Lua runs, looped `core/ent_amb_steam` plays on a prop spawned with `/spawnprop`, and the
`/ptfx_debug` markers sit exactly on the brew surface and the flask mouth. So entity-space offsets from
Blender (origin at the bottom centre, Z up) match the game. Lesson: a Blender particle preview shows
placement, not the look; `ent_amb_steam` is a thin vent plume, far thinner than the preview.
`/ptfx_set <n> <effect> [scale]` swaps an attachment's effect live to try game effects in place.
**Not verified in game:** bone-space offsets on
animated props, the one-shot-on-entity-bone fallback (plays at the bone position, offset ignored),
`stream_enhanced`, and the argument lists of the networked natives.

---

## 12. Building `.ypt` without Catalyst (CodeWalker)

Found 2026-12-09: `CodeWalker.Core.dll` (CodeWalker 30, .NET Framework 4.7.2) loads straight into
Windows PowerShell 5.1 and has the whole particle path, no window needed:

| Step | CodeWalker API |
|---|---|
| Read the game archives | `GTA5Keys.LoadFromPath(gtaFolder, "")`, `RpfManager.Init(gtaFolder, …)` |
| Game `.ypt` → XML | `entry.File.ExtractFile(entry)`, `YptFile.Load(bytes, entry)`, `YptXml.GetXml(ypt, folder)` |
| XML → `.ypt` | `XmlMeta.GetYptData(xmlDocument, folder)` (`.dds` files next to the XML) |
| Loose `.ypt` → XML | `RpfFile.CreateResourceFileEntry(ref bytes, 0)`, `ResourceBuilder.Decompress`, then as above |

Checks: `cut_bigscore.ypt` from the game went XML → `.ypt` → XML with **zero** differing lines. The
game has 1,731 `.ypt` (all particle dictionaries in `x64d.rpf\data\effects\ptfx.rpf`; `core.ypt` has
895 effects, 43 MB of XML).

What the XML shows (it is the same model as Catalyst, §2): `EffectRuleDictionary` (effects, each
with `EventEmitters` naming an `EmitterRule` and a `ParticleRule`), `EmitterRuleDictionary` (spawn
keyframes `ptxEmitterRule:m_spawnRateOverTimeKFP`, `m_particleLifeKFP`, `m_speedScalarKFP`…; creation
and target domains), `ParticleRuleDictionary` (shader `ptfx_sprite` + technique such as
`RGBA_lit_soft`, `AllBehaviours` with `Size` `WhdMin/MaxKFP` in metres, `Colour` `RGBAMin/MaxKFP`,
`ShaderVars` with `TextureName` and `ExternalReference`), `DrawableDictionary`, `TextureDictionary`.
Keyframe values carry min in `x` and max in `y`. Most script dictionaries (`scr_*`) use `core`
textures with `ExternalReference value="1"`, so a new dictionary can do the same: `core` is resident.

Approach in the skill (`scripts/export/ptfx_ypt.py` + `codewalker_ypt.ps1`): **clone and tune**. A JSON
spec names game effects as templates; the tool copies each effect with its rules under new unique
names (rule names are global, so no reuse of game names), fixes `RefCount`, multiplies size, spawn
rate, life, speed, birth area, alpha and colour, builds the `.ypt` and reads it back. Writing effects
from nothing is not attempted: every field then comes from a working game effect.

Brewing station: `examples/brewing_station/brew_fx.spec.json` →
`brew_cauldron_steam` from `core/ent_amb_cluckb_steam` (the Cluckin' Bell factory vat steam, only its
steam layer, scaled to the 0.4 m pot) and `brew_flask_wisp` from `core/ent_amb_dry_ice_vent`.
Built and read back OK (3.4 KB); **not yet seen in game**.

Limits: Legacy only (gen9 Enhanced `.ypt` is a different format; CodeWalker 30 writes gen8);
textures only from the templates; the game's XML is Rockstar content and stays in the user's
`out/ptfx_cache/`, never in the repo.

## 11. RedM (later)

Catalyst only contains **GTA V** types (`rage::gta5::*`) and looks for `GTA5.exe` / `GTA5_Enhanced.exe`.
It does **not** target RDR2/RedM. RedM particle work needs separate research (different asset names and tools).
