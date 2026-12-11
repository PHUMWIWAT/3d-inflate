# AI 3D Asset Artist

An Agent Skill ([`skills/3d-inflate/SKILL.md`](skills/3d-inflate/SKILL.md)) that turns PNG images into low-poly, game-ready 3D props and exports them
for **FiveM (GTA V)**, with **RedM (RDR2)** support planned.

The main technique is **inflate**: trace the image's silhouette, triangulate it, puff it up by distance
to the edge, and mirror the back to get a closed, textured, low-poly mesh. The skill also covers
procedural modeling (Sand3D / Blender Python) and image-to-3D, followed by Blender optimization and
a Sollumz export to `.ydr` / `.ytyp`.

## Gallery

Animated examples, each exported to FiveM. Click a name for the full steps, or open the
**[full gallery](GALLERY.md)** for every example with stills, turntables and clip frames.

<table>
  <tr>
    <td align="center" width="33%">
      <a href="examples/glow_mushroom_log/README.md"><img src="examples/glow_mushroom_log/preview/mushroom_boop.gif" width="240" alt="Glowing mushroom log: soft squash and stretch"></a>
    </td>
    <td align="center" width="33%">
      <a href="examples/crystal_altar/README.md"><img src="examples/crystal_altar/preview/altar_spin.gif" width="240" alt="Crystal altar: looping spin with a purple light"></a>
    </td>
    <td align="center" width="33%">
      <a href="examples/apple_tree/README.md"><img src="examples/apple_tree/preview/tree_idle.gif" width="240" alt="Apple tree: wind idle with glowing apples"></a>
    </td>
  </tr>
  <tr>
    <td align="center"><a href="examples/glow_mushroom_log/README.md"><b>Glowing mushroom log</b></a><br><sub>Soft bend, squash and stretch, emissive spots</sub></td>
    <td align="center"><a href="examples/crystal_altar/README.md"><b>Crystal altar</b></a><br><sub>Looping spin, purple light on a moving bone</sub></td>
    <td align="center"><a href="examples/apple_tree/README.md"><b>Apple tree</b></a><br><sub>Wind idle, one light per glowing apple</sub></td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <a href="examples/lantern_post/README.md"><img src="examples/lantern_post/preview/lantern_sway.gif" width="240" alt="Lantern post: swaying lantern with a candle light and fireflies"></a>
    </td>
    <td></td>
    <td></td>
  </tr>
  <tr>
    <td align="center"><a href="examples/lantern_post/README.md"><b>Lantern post</b></a><br><sub>Realistic PBR, breeze sway, candle light, fireflies, one resource</sub></td>
    <td></td>
    <td></td>
  </tr>
</table>

<p align="center"><a href="GALLERY.md"><b>See all examples in the gallery →</b></a></p>

## Features

- **PNG to 3D mesh**: trace, triangulate and inflate an image into a closed, UV-mapped GLB/OBJ.
- **Procedural and hard-surface props**: Sand3D programs or Blender Python, with helpers for weapons and tools.
- **Image-to-3D cleanup**: size, decimate and rebake AI-generated models to a game budget.
- **PBR materials** from ambientCG on chosen parts, exported as `normal_spec.sps`.
- **Bones and animation**: rigid or soft rigs, clips from JSON, lights on moving bones.
- **Particle effects (PTFX)**: clone and tune game effects into a `.ypt` without Catalyst, attach them to props.
- **FiveM export**: `.ydr`, `.ytyp`, collision, add-on weapons and a ready resource with a spawn-test command.
- **Quality gates**: triangle budget, mesh checks, real-world scale against a player ped, 360° previews.

<details>
<summary><b>Feature details</b></summary>

- **PNG → 3D mesh** (`inflate_from_png.py`): holes, islands, several pieces, text, images without alpha,
  thin parts, tiny and very large inputs. Output is GLB or OBJ, closed, UV-mapped, with a bled texture.
- **Presets**: `sign`, `sticker`, `plush` (default), `food`, `pillow`.
- **Real-world scale**: give `--width-m` or `--height-m`; compare against a 1.818 m player ped reference.
- **Quality check** (`check_mesh.py`): triangle budget, n-gons, degenerate/duplicate faces, manifold,
  winding, normals, UVs, origin. No packages needed.
- **Preview renders** (`render_preview.py`): front, back, side and three-quarter views, optionally with the ped,
  and a required 360° check (`--turntable 8`) so models are never left flat from the side or back.
- **PBR materials** (`ambientcg.py` + `apply_pbr.py`): search and download free CC0 materials from
  [ambientCG](https://ambientcg.com) and put them on chosen parts only (wood top, metal pot), next to
  the low-poly palette. Box-projected tiling UVs in metres, AO baked into the colour map. The FiveM
  export carries them as `normal_spec.sps` (normal map + spec map from roughness/metalness).
- **FiveM export** (`sollumz_export_ydr.py`): `.ydr` with embedded BC1 texture and collision, `.ytyp`
  archetype, and optionally a complete resource with `fxmanifest.lua` and a spawn-test command.
- **Bones and animation** (`rig_parts.py` + `animate_bones.py` + `sollumz_export_animated.py`): turn the
  parted model into a rigid-skinned rig (one bone per moving part, at its pivot), key clips from a small
  JSON spec, preview them, and export a skinned `.ydr` + clip dictionary + `.ytyp` for FiveM. The same
  exporter writes clip dictionaries alone for a GTA V ped skeleton imported with Sollumz. Example:
  [`examples/animated_chest`](examples/animated_chest/README.md). Soft motion too: `--soft` parts bend
  instead of turning stiffly, and `scale` keys give squash and stretch; with glowing spots exported as
  emissive: [`examples/glow_mushroom_log`](examples/glow_mushroom_log/README.md). A looping spin clip
  with a real purple light bound to a moving bone: [`examples/crystal_altar`](examples/crystal_altar/README.md).
  A tree taller than the player with a wind idle and one light on every glowing apple:
  [`examples/apple_tree`](examples/apple_tree/README.md).
- **Procedural props with Sand3D** (`sand3d_prepare.py` + `workflows/prop-generation.md`): write the prop
  as a Sand3D program of named components, turn its colours into one palette texture, keep glowing
  parts for the emissive shader and a real light, and export. Example:
  [`examples/sand3d_lantern`](examples/sand3d_lantern/README.md).
- **Image-to-3D for reference likeness** (`image_to_3d_cleanup.py` + `references/image-to-3d.md`): when a
  model must look like its reference image (character, creature, statue, sculpted prop), generate it
  with an AI service (MCP for Blender `generate_3d`, or any service's GLB), then size it in metres,
  put the origin at the bottom centre, decimate to a triangle budget and rebake the colour and a
  normal map from the dense mesh onto clean UVs. Small holes, fins and bow-tie rims that generated
  shells come with are closed without a remesh (`--remesh` is there for badly broken ones), and a
  sheet of several objects is cut into one GLB per object (`--extract-groups`). Tested on a real
  Tripo weapon sheet: six weapons, each 1.5-3k tris, exported to FiveM. `weapon_pose.py` then
  moves an upright weapon to the grip-origin pose that `fivem_addon_weapon.py` turns into an
  add-on weapon a ped can hold.
- **Hard-surface props** (`hardsurface.py`): bevelled, machined parts for knives, hammers, wrenches and
  pistols. Example: [`examples/hand_tools`](examples/hand_tools/README.md).
- **Particle effects** (`ptfx_ypt.py` + `codewalker_ypt.ps1` + `fivem_ptfx_resource.py`): search effects
  in your own GTA V install, clone and tune them, build the `.ypt` through CodeWalker.Core, and play them
  on props, vehicles, peds or held weapons. Attach points come from the model export. Examples:
  [`examples/lantern_post`](examples/lantern_post/README.md),
  [`examples/brewing_station`](examples/brewing_station/README.md).

</details>

## Supported agents

The skill follows the open Agent Skills format (`SKILL.md` with `name` / `description` frontmatter).

| Agent | Support |
|-------|---------|
| Claude Code | Native skill |
| OpenAI Codex | Native skill (`skills/3d-inflate/agents/openai.yaml`) |
| Gemini CLI, Cursor, GitHub Copilot, OpenCode | Agent Skills |
| Others | Ask the agent to read `SKILL.md` first, or copy it into `AGENTS.md` / `GEMINI.md` |

## Requirements

- Python 3.8+
- For inflate: `python -m pip install numpy Pillow opencv-python-headless triangle`
- [Blender](https://www.blender.org/) (run headless) for previews and export
- [Sollumz](https://github.com/Sollumz/Sollumz) add-on installed and enabled in Blender, for GTA V export
- Optional, for particle effects: [CodeWalker](https://github.com/dexyfex/CodeWalker) and a GTA V install
- Optional, for procedural modeling: `pip install sand3d` on Python 3.13 or 3.11

## Installation

Install with the [skills CLI](https://github.com/vercel-labs/skills) (Node.js 22.20+). It detects your
agents (Claude Code, Codex, Cursor, Gemini CLI, OpenCode and more) and copies the skill into each one:

```bash
npx skills add PHUMWIWAT/3d-inflate
```

Common options:

```bash
npx skills add PHUMWIWAT/3d-inflate -g                     # for your user, not just this project
npx skills add PHUMWIWAT/3d-inflate -a claude-code -g -y   # Claude Code only, no prompts
npx skills add PHUMWIWAT/3d-inflate --list                 # show the skill without installing
npx skills update 3d-inflate                               # pull the latest version later
```

Manual install: copy `skills/3d-inflate/` into your agent's skills folder, for example
`~/.claude/skills/3d-inflate/` for Claude Code.

Then ask the agent something like: *"Turn this image into a low-poly FiveM prop, check its size and
poly count, and export it."*

## Quick start (manual)

<details>
<summary>Inflate, check, preview and export by hand</summary>

Run from `skills/3d-inflate/` (or from the installed skill folder):

```bash
# 1. Inflate a PNG into a mesh
python scripts/blender/inflate_from_png.py --input in/bear.png --output out/bear.glb \
    --preset plush --height-m 0.5 --max-tris 1200

# 2. Check it
python scripts/validation/check_mesh.py out/bear.glb --max-tris 1200

# 3. Render previews next to the player ped
blender -b -P scripts/blender/render_preview.py -- --input out/bear.glb --out out/preview/ --with-ped

# 4. Export a FiveM resource
blender -b -P scripts/export/sollumz_export_ydr.py -- --input out/bear.glb --name bear_plush \
    --resource out/my_props --collision-material CLOTH --test-command
```

Drop `out/my_props` into your server's `resources` folder, `ensure my_props`, and spawn it in game.
Full steps: [workflows/fivem-export.md](skills/3d-inflate/workflows/fivem-export.md).

</details>

## Project layout

<details>
<summary>Folder structure</summary>

```
skills/3d-inflate/           The skill (this is what `npx skills add` installs)
  SKILL.md                   Skill entry point (instructions the agent reads)
  agents/openai.yaml         OpenAI Codex metadata
  references/                Detailed guides loaded on demand (inflate, FiveM, RedM, QC, scale ped)
  references/sand3d/         Sand3D guide, assembly rules, API reference, materials, 117 example programs
  scripts/blender/           inflate_from_png.py, render_preview.py, sand3d_prepare.py, ...
  scripts/sand3d/            dataset_tool.py, api_reference.py (maintainers: dataset search, rebuild references)
  scripts/export/            sollumz_export_ydr.py, dds.py (BC1 DDS writer)
  scripts/validation/        check_mesh.py
  templates/fivem/           fxmanifest.lua and spawn-test client script
  workflows/                 Step-by-step workflows
tests/                       Test images and the inflate test runner (not installed)
docs/                        Design docs, architecture and roadmap (not installed)
```

</details>

## Tests

```bash
python tests/make_test_images.py     # writes tests/images/*.png
python tests/run_inflate_tests.py    # inflates every image and runs check_mesh.py on each
python tests/run_image_to_3d_tests.py  # cleans up a fake generated model three ways (needs Blender)
```

Output goes to `tests/out/` (git-ignored).

## Status

- FiveM export: working (Blender + Sollumz, verified by reading the export back).
- RedM: under evaluation (Sollumz_RDR). GTA V files do not work in RedM as is.
- See [docs/10-roadmap.md](docs/10-roadmap.md) for open items.

## Documentation

Start at [docs/README.md](docs/README.md).

## Credits

<details>
<summary>Sand3D dataset licences</summary>

`skills/3d-inflate/references/sand3d/api-usage.md` and `skills/3d-inflate/references/sand3d/examples/`
are derived from the Sand3D datasets by Sandflow
([Nature](https://huggingface.co/datasets/Sandflow/sand3d-nature),
[Objaverse](https://huggingface.co/datasets/Sandflow/sand3d-objaverse),
[CAD](https://huggingface.co/datasets/Sandflow/sand3d-cad),
[Articraft](https://huggingface.co/datasets/Sandflow/sand3d-articraft)), licensed
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Objaverse, CAD and Articraft programs adapt
third-party objects (CC BY 4.0, CC0 or Apache-2.0); each example keeps a header naming its source asset,
the original author and licence. [sand3d](https://github.com/Sandflow-ai/sand3d) is Apache-2.0.

</details>

## Support

Support my open-source work: [GitHub Sponsors](https://github.com/sponsors/PHUMWIWAT) or [Ko-fi](https://ko-fi.com/phumwiwat).
