---
name: axl-status
description: >-
  Read-only summary of the axlOS Project Brain: profile, active milestone, in-flight work, blockers, last session. Use when the user types status (this is axlOS status, not Claude Code /status) or asks "where are we".
---

# axlOS: status

`<AXL>` is the folder that holds the axlOS `AGENTS.md`: `axl/` in an installed project, the repo root in the axlOS repo itself.

Run `python <AXL>/tools/brain.py status` and show its output. Change nothing.
If the brain is uninitialized, say so and offer `/axl-setup`.
