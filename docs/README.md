# AI 3D Asset Artist — Project Documentation

> A Universal Agent Skill that sculpts low-poly 3D models from PNG images using the **Inflate** technique.
> First target: **FiveM** (GTA V) · Next target: **RedM** (RDR2)

These docs summarize and expand the original planning for this skill.

---

## Original Brief (from the user)

- Build a **skill that sculpts 3D models from PNG** using the **Inflate** principle
- **Low poly** — suitable for games
- **Can copy anything that is an image** — any picture must be convertible into a model
- A skill for **AI** to use (Claude, GPT, Grok, Gemini and others)
- For **FiveM** now and **RedM** in the future
- Include **Sand3D** (https://sandflow.ai/sand3d/) as an example/reference inside the skill

## Contents

| # | File | Topic |
|---|------|-------|
| 1 | [01-overview.md](01-overview.md) | Overview, goals and the AI-agnostic approach |
| 2 | [02-supported-agents.md](02-supported-agents.md) | Supported AIs / agents and the Agent Skills standard (`SKILL.md`) |
| 3 | [03-architecture.md](03-architecture.md) | Architecture + skill file layout |
| 4 | [04-inflate-workflow.md](04-inflate-workflow.md) | The Inflate technique: PNG → low-poly mesh in detail |
| 5 | [05-sand3d-reference.md](05-sand3d-reference.md) | Sand3D: 3D-as-Code, rules to put in `SKILL.md` |
| 6 | [06-modeling-techniques.md](06-modeling-techniques.md) | Choosing the right technique (Sand3D / Inflate / Image-to-3D / Blender) |
| 7 | [07-fivem-redm-pipeline.md](07-fivem-redm-pipeline.md) | Exporting to FiveM / RedM through Blender + Sollumz |
| 8 | [08-low-poly-and-qc.md](08-low-poly-and-qc.md) | Low-poly standards, textures and quality control |
| 9 | [09-skill-md-draft.md](09-skill-md-draft.md) | Full ready-to-use `SKILL.md` draft |
| 10 | [10-roadmap.md](10-roadmap.md) | Roadmap, items to verify, open questions |
| 11 | [11-sollumz-emissive-and-collision.md](11-sollumz-emissive-and-collision.md) | Sollumz: emissive/glowing parts and solid vs non-solid collision |
| 12 | [12-mlo-maps-fivem-redm.md](12-mlo-maps-fivem-redm.md) | MLO interiors and map mods for FiveM / RedM (CodeWalker, Sollumz, GIMS, packaging, natives, QA) |
| 13 | [13-hard-surface-weapons-tools.md](13-hard-surface-weapons-tools.md) | Weapons and tools: hard-surface recipe, Blender 5.3 API findings (normals, bevel, boolean) |
| 14 | [14-rigging-animation-fivem-redm.md](14-rigging-animation-fivem-redm.md) | Skeletons, rigging and animation: research plan, Sollumz 2.9 findings (skinned YDR, YCD as XML, bone tags), what is verified |
| 15 | [15-particles-ptfx-catalyst-fivem.md](15-particles-ptfx-catalyst-fivem.md) | Particle effects (PTFX) for FiveM with Cfx Catalyst: effect structure, export, natives, installer findings, particles attached to models (attach points, sprites, resource generator), open questions |
| 16 | [16-sollumz-glass-breakable.md](16-sollumz-glass-breakable.md) | Sollumz: breakable (glass window) and unbreakable glass, shaders, collision materials, export rules |

## Key Takeaways (TL;DR)

1. **We are not building a new AI model** — we are building a *skill* that turns any AI agent into a game-asset 3D artist.
2. Use the **Agent Skills (`SKILL.md`)** standard as the core: write once, use with many vendors.
3. **Skill = knowledge + procedure**; **scripts/tools = what actually does the work** (Blender Python, validators, Sollumz).
4. **Sand3D** is the main procedural-modeling reference — but *not the only method*; pick the technique per image and object.
5. Sand3D exports GLB/OBJ/STL but **not YDR/YTD/YTYP** — assets must go through **Blender + Sollumz**.

> Note: the first answer in the original chat (where the AI "Worked for 1m 2s") and the uploaded image
> **failed to load** on the share page, so that content is not included. The Inflate, pipeline and QC sections
> in these docs were filled in from technical knowledge, and each file states which parts came from the chat
> and which were added.
