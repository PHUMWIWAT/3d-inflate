# 02 — Supported AIs / Agents

## Skill format: Agent Skills (`SKILL.md`)

Use the **Agent Skills** standard as the core, because it lets coding agents share workflows and scripts —
no need to rewrite the skill for each vendor.

One skill = a folder containing `SKILL.md` (with YAML frontmatter `name` + `description`)
plus supporting files (references, scripts, templates) that the agent loads only when needed
(progressive disclosure — load only what is used, saving context).

```markdown
---
name: ai-3d-asset-artist
description: Build low-poly game-ready 3D models from PNG images using the inflate technique,
  procedural modeling (Sand3D) and Blender, then export for FiveM (and later RedM).
  Use when asked to turn an image into a 3D model, make a prop, or export to FiveM/RedM.
---
```

## Support table (from the chat)

| AI / Agent | Support approach |
|------------|------------------|
| Claude Code | Native Skill |
| OpenAI Codex | Native Skill |
| Gemini CLI | Agent Skills |
| Cursor | Agent Skills |
| GitHub Copilot | Agent Skills |
| OpenCode | Agent Skills |
| Grok Build | Support format needs to be verified |
| Grok Chat | **Do not assume** it supports `SKILL.md` directly |

> Note: **Grok Chat** and **Grok Build** are different products; check each one's capabilities separately.

## Vendor-specific files

- `agents/openai.yaml` — metadata for OpenAI Codex (per the layout in the chat)
- Vendors that do not read `SKILL.md` automatically: have the user say "read `SKILL.md` before starting",
  or copy its content into that vendor's instruction file (e.g. `AGENTS.md`, `GEMINI.md`)

## Writing the skill so every vendor can use it

1. **Plain Markdown** — no vendor-specific syntax
2. **Scripts are CLIs** — callable as `python scripts/...py --input ... --output ...` from any agent
3. **Relative paths** from the skill folder
4. **Do not assume agent tool names** (e.g. don't write "use the Bash tool") — write "run the command ..."
5. **Every step has a validator** with clear text output / exit code that any agent can read

## Standards documents (referenced in the chat)

- Agent Skills Open Standard
- OpenAI — Build Skills
- Claude Code — Skills
