---
name: axl-update
description: >-
  Upgrade axlOS framework files in a project with a dry-run plan and approval, never touching brain/ or project-installed agents. Also migrates a genOS install. Use when the user types update or "upgrade axlOS" / "migrate from genOS".
---

# axlOS: update

`<AXL>` is the folder that holds the axlOS `AGENTS.md`: `axl/` in an installed project, the repo root in the axlOS repo itself.

Read `<AXL>/kernel/protocols/update.md` and follow it exactly. Text after the command is the user's intent: it scopes the work, and the protocol still runs in full.

Kernel rules (ownership, `_TBD_`, critical evaluation, safety lines) are in `<AXL>/AGENTS.md`. Read it first if it isn't already in context.
