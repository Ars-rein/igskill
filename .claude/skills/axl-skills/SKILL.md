---
name: axl-skills
description: >-
  Route a task to the right skills, agents and MCP tools across web design, motion, web build, the clone lane, Roblox, game design, engines, media, docs and data; audit which are installed. Use when the user types skills, or asks "which skill should I use for X".
---

# axlOS: skills

`<AXL>` is the folder that holds the axlOS `AGENTS.md`: `axl/` in an installed project, the repo root in the axlOS repo itself.

1. Read `<AXL>/kernel/skill-router.md`.
2. If the user named a task, give the matching row: the lead skill, the supporting skills, the agents and the MCP tools, then load the lead skill if they want to start.
3. For an install audit, run `python <AXL>/tools/brain.py skills --check` and list what's missing.
