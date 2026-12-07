# 01 — Project Overview

## Name

**AI 3D Asset Artist** — *Universal Agent Skill · FiveM / RedM*

## Goal

Build a skill that lets AI agents (Claude, GPT/Codex, Gemini, Grok and others) work as
**expert game-asset 3D artists** that:

- Take a **PNG image** (or any image) as input
- Sculpt it into a 3D model, mainly with the **Inflate** technique (inflating a silhouette)
- Produce **low-poly**, game-ready results
- **Can copy anything that is an image** — signs, logos, decorations, props, icons, 2D characters, etc.
- Export straight to **FiveM**, and extend to **RedM** in the future

## What this project "is" and "is not"

| Is | Is not |
|----|--------|
| A skill (knowledge + workflow + scripts) for AI to use | A new AI model |
| AI-agnostic, works with many vendors | A skill tied to only Claude/GPT/Gemini |
| A pipeline controller (image → mesh → game) | An AI 3D generator like Tripo or Meshy |
| Uses Sand3D as one reference among many tools | Just a Sand3D wrapper |

> From the chat: the user clarified that "AI" means the **well-known LLMs / AI coding agents** that call the
> skill and build the model — **not** AI 3D generators such as Tripo or Meshy.

## Core idea: AI-agnostic

Design the skill so it is **not tied to any single vendor** — each agent uses its own abilities
together with **the same skill and the same tools**.

```
            ┌─────────── SKILL.md (knowledge / rules / workflow) ─────────┐
            │                                                             │
   Claude Code     OpenAI Codex     Gemini CLI     Grok / Others
            │                                                             │
            └──────── Shared Toolchain (Blender Python, APIs, ────────────┘
                       Sollumz, Validators)
                                   │
                         ┌─────────┴─────────┐
                       FiveM               RedM
```

Benefits:

- **Develop the skill once** and use it with Claude Code, Codex, Gemini CLI and other coding agents
- No need to build a new knowledge set for each vendor
- Scripts are plain Python/CLI — any agent that can run them can use them

## What the agent needs

The skill defines the knowledge and the steps — but for the AI to actually do the work it needs:

1. **Read/write access** to the working folder
2. **Permission to run commands** (shell) to call Python / Blender headless
3. **Installed software**: Blender, Python + libraries, the Sollumz add-on (for GTA V export)
4. (Optional) an API key for an image-to-3D service

A chat-only AI (no tool execution) can only use this skill to "read the knowledge"; it cannot create files.
