# Protocol: setup (Day 0)

Run it once, right after `tools/install.py` put axlOS in the project. Work through the
phases interactively and wait at each gate.

## Phase 1: profile and intent
1. `python <AXL>/tools/brain.py detect`. Suggest the top profile. If it's a blank
   project, ask what's being built and map it to a profile:

   | Building | Profile |
   |---|---|
   | a Roblox experience | `roblox` |
   | a game idea, no engine chosen yet | `game-design` |
   | a browser game | `web-game` |
   | a Unity / Godot / Unreal game | `gamedev` |
   | a landing page, portfolio, marketing site | `web-frontend` |
   | a web app or SaaS | `web-fullstack` |
   | other | `backend-services`, `mobile`, `ai-data`, `cli-system`, `academic-research` |

2. Ask for: vision, audience, target platforms, scope, constraints, success criteria.
   Ask one or two questions at a time (`brainstorming`). Never fill a gap with a guess.
3. On the reply: `brain.py init --profile <id>` (only if the brain is still a template),
   then write the answers into `00_PROJECT.md`.
4. **Existing codebase.** Read the source and propose system files (from
   `SYSTEM.md`/`GAME_SYSTEM.md`) and `done` milestones for features already built.
   **Blank project.** Propose systems from the profile's `starter_systems`, plus 2–4
   first milestones. **Game profiles.** Also run `design pillars` and `design loop`
   before you propose milestones: a game without pillars gets the wrong roadmap.
5. Show the systems and roadmap. **Wait for approval.** Then write them
   (`brain.py milestone`), set the first milestone `active`, and point PROGRESS at it.

## Phase 2: tooling
From the profile's `recommended_mcps`: check what's connected and give exact setup
steps for the rest. Do the steps that need a human only with the human (accounts,
Studio settings, global installs). Roblox: confirm the Studio MCP responds
(`list_roblox_studios`) and offer Rojo if the project wants git-tracked code.
Graphify only for an existing codebase, and only with approval.

## Phase 3: workforce
Run `workforce.md`. Make sure there's one Builder and one QA.

## Phase 4: handoff
Run `brain.py doctor --fix` until it exits 0. Run `shutdown`. Tell the human that from now on
they type **`kickoff`** in a new session.
