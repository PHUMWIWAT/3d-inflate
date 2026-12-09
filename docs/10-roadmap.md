# 10 — Roadmap, Items to Verify and Open Questions

## Phase 1 — Skill skeleton ✅
- [x] Skill folder per the layout in [03](03-architecture.md) — the repo root is the skill root
      (`workflows/`, `scripts/generation/`, `scripts/export/`, `templates/fivem/`, `templates/redm/` created empty)
- [x] `SKILL.md` at the repo root, from the draft in [09](09-skill-md-draft.md), updated for the existing
      `check_mesh.py`, `render_preview.py` and scale reference
- [x] `agents/openai.yaml`
- [x] Docs 04–08 rewritten as agent-facing files in `references/` (`inflate-workflow`, `modeling-techniques`,
      `sand3d/overview`, `low-poly-standards`, `texture-materials`, `quality-control`, `fivem-assets`,
      `redm-assets`) + new `blender-python.md`. The docs stay as the design record.
- Deferred: the other nine `references/sand3d/*` files (Phase 4, written from the installed version's docs)

## Phase 2 — Inflate (the project's core) ✅
- [x] `scripts/blender/inflate_from_png.py` (mask → contour → simplify → triangulate → inflate → mirror → UV)
      — plain Python (numpy, Pillow, opencv-python-headless, triangle), writes GLB or OBJ
- [x] Presets: sign, sticker, plush, food, pillow
- [x] `scripts/validation/check_mesh.py`
- [x] `scripts/blender/render_preview.py`
- [x] Tested with 18 images (`tests/make_test_images.py`, `tests/run_inflate_tests.py`): all pass
      `check_mesh` and were checked visually in Blender 5.3 renders
- Found while testing and fixed: thin parts too deep (now a Poisson balloon field), non-manifold thin
  parts (chord split), dents near the edge (inset rings), stair-stepped tiny images (upscale), mirrored
  text on sign backs (sign/sticker back = plain colour)
- Not done: real photos (no background removal built in — use `--bg none` or remove it first)

## Phase 3 — FiveM export ✅
- [x] Install Sollumz, test headless export — Sollumz v2.9.1 in Blender 5.3, with szio/PyMateria
- [x] `scripts/export/sollumz_export_ydr.py` — ydr with embedded BC1 texture
      (`scripts/export/dds.py`) and embedded mesh collision instead of separate ytd/ybn; one ytyp
      per prop; `--resource` mode; read-back check
- [x] `templates/fivem/` — `fxmanifest.lua` template and `client_spawn_test.lua`
      (`/spawnprop`, `/delprops`)
- [x] Spawn test on a real FiveM server (2026-12-07): sign, bear, pillow and leaf spawn with
      textures, correct scale, standing on the ground (`/spawnprop`)
- [x] `workflows/fivem-export.md`
- Tested: 5 inflate props exported as a resource, all `RESULT: OK`, re-imported and rendered with
  textures. Later: LODs, shared ytd, primitive collision, ymap placement

## Phase 4 — Sand3D / procedural ✅
- [x] Install Sand3D, record the version: 1.7.0 (Apache-2.0) in a Python 3.13 venv (no 3.12 build)
- [x] Summarize `llms.html`, Assembly Guidelines and API Reference into `references/sand3d/`:
      `assembly-guidelines.md`, `api-reference.md` (generated from the installed package by
      `scripts/sand3d/api_reference.py`), `materials.md`, next to `overview.md`, `api-usage.md` and
      117 dataset programs in `examples/`
- [x] Component-based example: lantern (Reservoir / Chimney / Support / Wire Guard / Handle) —
      `examples/sand3d_lantern/`: 15 parts, 1,216 tris, `check_mesh.py` PASS, Sollumz `RESULT: OK`
      with palette texture, emissive glass and a point light
- [x] `workflows/prop-generation.md`
- [x] `scripts/blender/sand3d_prepare.py`: Sand3D colours (material, vertex or colour function) →
      one palette texture with UVs; glowing materials kept for `--emissive auto`
- The planned `llm-integration`, `geometry-operations`, `mesh-resolution`, `organic-modeling`,
  `export-workflow` and `dataset-examples` files were folded into the files above (see [03](03-architecture.md))
- Not done: spawn test of the lantern on a real server

## Phase 5 — Image-to-3D (optional)
- [x] Generation through MCP for Blender `generate_3d` (Tripo, Hunyuan3D, Hyper3D Rodin, Meshy) or
      any service's GLB, instead of a separate API client
- [x] `scripts/blender/image_to_3d_cleanup.py`: join, weld, size, origin, decimate, voxel remesh,
      rebake colour + normal map, split loose pieces; tested through `sollumz_export_ydr.py`
- [x] Hole repair (fins, flaps, bow-tie rims, caps) and sheet splitting (`--split groups`,
      `--extract-groups`), from a real Tripo weapon sheet: six weapons pass check_mesh and export
- [x] `references/image-to-3d.md` (replaces the planned `workflows/mesh-optimization.md`)
- [x] `scripts/blender/weapon_pose.py`: upright model -> melee weapon pose (grip origin, head +Z,
      wide side X, handle at y = 0.023) and `--weapon-skeleton` (Gun_Root / Gun_GripR /
      Gun_Main_Bone), both measured from working add-on weapons; the six Tripo weapons rebuilt
- [ ] Test on Hunyuan3D, Rodin and Meshy output; spawn and hold test in game; add an example to the gallery

## Phase 6 — RedM
- [ ] Study Sollumz_RDR: status, Blender version, exportable formats
- [ ] `templates/redm/`, `workflows/redm-export.md`
- [ ] Test on a real RedM server

## Phase 7 — Cross-vendor AI testing
- [ ] Claude Code, OpenAI Codex, Gemini CLI, Cursor, Copilot, OpenCode
- [ ] Check how Grok Build supports `SKILL.md`
- [ ] Grok Chat: don't assume support — find a way to use it as read-only knowledge

## Items to verify (unconfirmed)

| Topic | Why |
|-------|-----|
| First answer in the original chat | Failed to load on the share page — may contain details not yet included |
| Image the user uploaded in the chat | Failed to load — unknown what the example image was |
| ~~Real Sand3D API~~ | Done: checked against sand3d 1.7.0, see `references/sand3d/api-reference.md` |
| Sollumz headless export | Need to test that all operators can be called via `blender -b` |
| Sollumz_RDR | Status "under study" |
| Grok Build / Grok Chat | How they support skills |

## Questions to answer before writing code

1. What are most input images like (with alpha? drawings or photos?)
2. The target server's poly budget
3. Is collision needed on every asset?
4. Which Blender version (must match a Sollumz-supported version)
5. Is a paid image-to-3D API acceptable?
