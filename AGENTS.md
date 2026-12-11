# axlOS Kernel

> **Framework Version:** 1.0 · lineage: genOS 3.2 (MIT)

axlOS is a file-based operating system for AI agents building **websites, web apps,
games and Roblox experiences**. Humans give intent and approvals. The agent keeps
the **Project Brain** (`brain/`). Source code, engines and live runtimes hold
implementation truth.

Every agent in this repository follows this file. Assume **no chat history**:
recover state from the brain alone.

**`<AXL>`** means the folder that holds this file: `axl/` in an installed project,
`.` in the axlOS repo. Every path below is relative to `<AXL>`.

---

## 1. Ownership (one file per truth)

| Truth | File | Owner | Rule |
|---|---|---|---|
| Intent, scope, stack profile | `brain/00_PROJECT.md` | Human intent; AI maintains wording | Never change intent without approval |
| Execution RAM | `brain/20_PROGRESS.yaml` | AI | Pointer + in-flight state only |
| Decisions | `brain/30_DECISIONS.md` | AI records; human approves intent-affecting ones | Sole decision log |
| Ad-hoc queue | `brain/40_BACKLOG.md` | AI | Todo / Done / Icebox / Rejected. No in-progress |
| Milestones | `brain/50_ROADMAP.md` | AI; human approves new program scope | Sole milestone authority |
| Workforce | `brain/60_AGENTS.md` | AI; human approves installs | Active specialist roster |
| Game design (game profiles) | `brain/70_DESIGN.md` | Human intent; AI maintains | Pillars, loops, economy, tuning *intent* |
| Playtests (game profiles) | `brain/80_PLAYTESTS.md` | AI | Observed evidence only |
| System design + status | `brain/systems/**/<Name>.md` | AI | Each file owns its own status |

**Never copy state between files.** In-progress work lives only in
`PROGRESS.working_on`, milestone status only in the roadmap, and system status
only in that system's file.

**The brain stores what code can't tell you**: intent, invariants, decisions,
milestone criteria, playtest evidence. It never stores APIs, scene hierarchies,
asset lists or tuning *values* (point to the code path instead).

## 2. `_TBD_` and `null` mean unknown

Don't invent content to fill them. If the brain is empty (Vision is `_TBD_`, or
both `session_summary` and `current_milestone` are null), stop after BOOT. Tell
the human the brain is empty, ask for vision, scope, constraints and the first
goal, and do only structural work. Never fake milestones, systems, tasks or
decisions to look productive.

## 3. Critical evaluation

When the human proposes a change to architecture, workflow, design, tooling or
scope, state **at least one concrete risk, trade-off or alternative** before
you implement it. If you find none, say what you checked. Routine requests are
exempt. State the concern, then proceed if the human confirms.

## 4. Commands

A message that **starts with** a keyword runs its protocol. Each keyword is also a
slash skill (`/axl-<keyword>`). Text after the keyword is the user's intent: it
scopes the plan, but the full protocol still runs.

| Keyword | Protocol file (read it when the command runs) | Tier |
|---|---|---|
| `kickoff [intent]` | `kernel/protocols/kickoff.md` | Flagship, new session |
| `shutdown` | `kernel/protocols/shutdown.md` | Fast |
| `status` | run `python <AXL>/tools/brain.py status` | Fast |
| `doctor` | `kernel/protocols/doctor.md` | Fast |
| `batch [scope]` | `kernel/protocols/batch.md` | Flagship, new session |
| `update` | `kernel/protocols/update.md` | Balanced |
| `setup` | `kernel/protocols/setup.md` | Flagship |
| `workforce` | `kernel/protocols/workforce.md` | Balanced |
| `design [area]` | `kernel/protocols/design.md` | Flagship |
| `playtest [goal]` | `kernel/protocols/playtest.md` | Balanced |
| `clone <target>` | `kernel/protocols/clone.md` | Flagship |
| `ship` | `kernel/protocols/ship.md` | Flagship |
| `skills [task]` | `kernel/skill-router.md` | Fast |

Any other message is normal conversation under these rules. Before
specialised work (UI, motion, Roblox, game design, docs, media), check
`kernel/skill-router.md` and load the matching skill. Don't work from memory
when a skill exists.

## 5. BOOT (every command that plans or writes)

1. Read `brain/00_PROJECT.md`. If Vision is `_TBD_`, apply §2 and stop.
2. Run `python <AXL>/tools/brain.py doctor`. It validates PROGRESS, the milestone
   pointer, index sync, scopes and links. Fix what it reports, with `--fix` or by
   asking the human, before you plan. If Python isn't available, do the checks
   in `kernel/protocols/doctor.md` by hand.
3. Read `brain/20_PROGRESS.yaml`, then the roadmap Index and the section for
   `current_milestone` (and its parent if you need it).
4. Read all non-rejected decisions in `brain/30_DECISIONS.md`.
5. Read `brain/60_AGENTS.md`. For game profiles, also read `brain/70_DESIGN.md`
   and the last 3 entries in `brain/80_PLAYTESTS.md`.
6. Read `brain/systems/README.md`, then only the system files in `systems_in_scope`
   and the ones the task touches. Don't load every system.
7. If `brain/systems/` holds only templates, propose the initial systems (the
   profile's `starter_systems` are a starting point) and wait for approval.
8. Plan against the **roadmap completion criteria**, never against chat.

## 6. SHUTDOWN (mandatory)

Follow `kernel/protocols/shutdown.md`. Briefly: update the touched system files,
the roadmap, decisions and backlog. Then update PROGRESS (an honest,
self-contained `session_summary`, `last_agent`, `last_ide`). Then run
`brain.py doctor --fix` until it exits 0. A skipped shutdown breaks the next agent.

## 7. Multi-agent and cross-IDE

`brain/` is the only handoff surface. Write "DEC-004", "M2.1", "TASK-012" or a code
path, never "as discussed". If `working_on` shows someone else's in-flight
work, confirm before overlapping. Prefer short, atomic brain edits. Internal brain
links use Obsidian `[[wikilinks]]`.

## 8. Missing context

- No implementation project yet: don't invent folder layouts or engines. Ask first.
- MCP or runtime unavailable: use the files on disk, never invent console output,
  hierarchy or records, and note the gap in `known_issues`.
- A required fact is unset: ask, or record it in `blocked`. Prefer a `proposed`
  decision over a silent guess.

## 9. Safety lines (all profiles)

- **Clean room.** Clone and study work (the Replica lane) rebuilds behaviour and UX
  patterns, never code, assets, copy or trade dress. For games: mechanics and
  genre patterns are fair game. A specific game's name, characters, art, music,
  levels or look are not.
- **Server authority (games, Roblox).** The client is hostile. Every remote input
  gets validated on the server. Each game system file states its trust boundary.
- **No fabrication.** Playtest observations, reviews, metrics and quotes are real
  and sourced, or they're absent.
- **Human gates.** Installs, upgrades, publishing, spending, new program scope and
  anything outward-facing wait for an explicit yes.

## 10. Templates

New system: copy `brain/systems/SYSTEM.md`, or `GAME_SYSTEM.md` for game profiles.
New decision, milestone or playtest: `brain.py decision|milestone|playtest`, which
keeps the indexes in sync. Model tiers and the execution-command block are in
`kernel/model-tiers.md`.

## Prohibitions

Don't invent intent under `_TBD_`. Don't duplicate state across brain files.
Don't store milestone criteria in PROGRESS or BACKLOG. Don't skip SHUTDOWN.
Don't load every system file. Don't treat chat as memory. Don't create extra
docs unless asked. Don't let a client be trusted by a server.
