---
name: axl-doctor
description: >-
  Validate and auto-repair the axlOS Project Brain with tools/brain.py (YAML, milestone pointer, index sync, scopes, wikilinks, game files), then a semantic review. Use when the user types doctor (axlOS, not Claude Code /doctor) or the brain looks broken.
---

# axlOS: doctor

`<AXL>` is the folder that holds the axlOS `AGENTS.md`: `axl/` in an installed project, the repo root in the axlOS repo itself.

Read `<AXL>/kernel/protocols/doctor.md` and follow it exactly. Text after the command is the user's intent: it scopes the work, and the protocol still runs in full.

Kernel rules (ownership, `_TBD_`, critical evaluation, safety lines) are in `<AXL>/AGENTS.md`. Read it first if it isn't already in context.
