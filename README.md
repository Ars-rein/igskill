# axlOS

**A project brain and command set for AI agents that build websites, web apps, games and Roblox experiences.**
It works with Claude Code, Cursor, Codex and Antigravity, needs only Python 3.9+ (no installs), and is MIT-licensed.

Humans give intent and approvals. The agent keeps a small set of files (`brain/`) that holds
what code can't tell you: the vision, decisions, the roadmap, the game design, playtest
evidence. Any model in any IDE can pick up exactly where the last one stopped, with no chat
history.

axlOS is a rebuild of [genOS](https://github.com/verdenef/genOS) (MIT). It keeps genOS's memory
model and fixes what got in the way: skills Claude Code couldn't find, integrity checks
an LLM had to eyeball, a 770-line kernel loaded into every session, and almost no support
for game design or Roblox. See `replica/recon.md` for the full teardown.

---

## Commands

Type the keyword in any chat, or use the slash skill in Claude Code.

| Keyword | Slash | What it does |
|---|---|---|
| `setup` | `/axl-setup` | Day 0: detects the stack, fills the brain with your intent, approves systems and roadmap, sets up tooling and agents |
| `kickoff [intent]` | `/axl-kickoff` | Boots from the brain, **loads the right skills**, checks agents, proposes a plan and one recommended execution command |
| `batch [scope]` | `/axl-batch` | Runs tasks autonomously: Builder → QA → **runtime check** (Roblox Studio play, browser, engine) → brain update |
| `shutdown` | `/axl-shutdown` | Writes the brain and passes the scripted Sanity Gate |
| `status` | `/axl-status` | Read-only snapshot |
| `doctor` | `/axl-doctor` | Scripted validation and auto-repair of the brain, then a semantic review |
| `design [area]` | `/axl-design` | Game design workshop: pillars, loop, progression, economy (simulated), monetization, levels, features |
| `playtest [goal]` | `/axl-playtest` | Plans, runs and records a playtest. Only observed evidence goes in the record; findings become tasks |
| `clone <target>` | `/axl-clone` | The full **Replica** pipeline for apps and sites, or a clean-room **mechanics study** for games |
| `ship` | `/axl-ship` | Per-stack release gate (web deploy or Roblox publish). Nothing goes live without your yes |
| `skills [task]` | `/axl-skills` | Which skill, agent and MCP to use for a task. `--check` audits what's installed |
| `workforce` | `/axl-workforce` | Picks the specialist agents (host subagents and Agency Agents personas) |
| `update` | `/axl-update` | Scripted upgrade with a dry-run plan. Never touches `brain/` or your own skills |

The `axl-` prefix exists because Claude Code already owns `/status`, `/doctor`, `/init` and `/ship`.

## Stack profiles

| Profile | For | Brings |
|---|---|---|
| `roblox` | Roblox experiences (Luau, Studio or Rojo) | Roblox Studio MCP, `roblox-game` and 13 `rbx-*` skills, Roblox Systems Scripter, Experience Designer, server-authority invariants, a publish gate |
| `game-design` | concept and pre-production, any engine | GDD workflow, economy simulation, prototypes, pitch decks |
| `web-game` | Phaser, PixiJS, Three.js, Babylon, Kaplay | browser playtests, motion and performance skills |
| `gamedev` | Unity, Godot, Unreal | engine MCP, engine personas |
| `web-frontend` | landing pages, portfolios, marketing sites | design-taste-frontend, impeccable, ui-ux-pro-max, motion skills, finish gate |
| `web-fullstack` | web apps and SaaS | the Replica build, backend and test skills, Stripe/RLS invariants |
| `backend-services` · `mobile` · `ai-data` · `cli-system` · `academic-research` | the rest | carried over from genOS, now with skills |

Game profiles add `brain/70_DESIGN.md` (the living GDD), `brain/80_PLAYTESTS.md`, and a game system
template that forces every system to state its **trust boundary, exploit surface, tuning knobs and telemetry**.

## How it fits together

```mermaid
flowchart LR
  you((You)) -->|intent, approvals| cmds[Commands<br/>.claude/skills/axl-*]
  cmds --> kernel[AGENTS.md<br/>lean kernel]
  kernel --> protocols[kernel/protocols/*.md<br/>loaded on demand]
  kernel --> router[kernel/skill-router.md<br/>task → skill → agent → MCP]
  router --> skills[Web · Motion · Replica · Roblox<br/>Game design · Media · Docs]
  protocols --> brain[(brain/<br/>00 PROJECT · 20 PROGRESS · 30 DECISIONS<br/>40 BACKLOG · 50 ROADMAP · 60 AGENTS<br/>70 DESIGN · 80 PLAYTESTS · systems/)]
  tools[tools/brain.py<br/>validate · repair · scaffold] --> brain
  protocols -->|verify| mcp[Roblox Studio MCP · Browser · Engine MCP]
```

## Install

From the axlOS folder:

```bash
python tools/install.py path/to/your-project --profile roblox     # or web-game, web-frontend, ...
python tools/install.py path/to/your-project                      # no profile: `setup` picks one
python tools/install.py path/to/your-project --from-genos path/to/your-project/genOS   # migrate
```

Then open the project in Claude Code and type **`setup`**. After that, every session is:

1. a new chat → **`kickoff`**
2. approve the plan → run the recommended command it prints
3. **`shutdown`**

It installs `axl/` (the framework and your `brain/`), `.claude/skills/` (commands plus bundled skills),
`.cursor/rules/`, an `@axl/AGENTS.md` import in `CLAUDE.md`, and a pointer in `AGENTS.md`. Your own
files are appended to, never replaced.

Upgrade later: `python <new-axlOS>/tools/install.py <project> --update` prints the plan, and
`--yes` applies it. Locally edited framework files are backed up first.

## The brain tool

```bash
python axl/tools/brain.py doctor --fix     # validate and repair (exit 0 ok · 2 warnings · 1 needs you)
python axl/tools/brain.py status
python axl/tools/brain.py decision "Use ProfileStore for player data"
python axl/tools/brain.py milestone M1.2 "Shop and Game Passes" --parent M1
python axl/tools/brain.py playtest "Does the first catch feel good?" --build v0.3
python axl/tools/brain.py detect           # suggest a profile for this project
python axl/tools/brain.py skills --check   # which routed skills are missing on this machine
```

## Rules it enforces

- **One file per truth.** No state copied between brain files.
- **`_TBD_` is never invented.** An empty brain stops and asks.
- **Critical evaluation.** The agent names a risk before agreeing to a change in approach.
- **Clean room.** Cloning rebuilds behaviour, never code, assets or copy. Games: mechanics yes, a specific game's identity no.
- **Server authority.** The client is hostile, and every remote input is validated on the server.
- **No fabrication.** Playtests, reviews and metrics are real and sourced, or absent.
- **Human gates.** Installs, upgrades, publishing and spending wait for an explicit yes.

## Development

```bash
python -m unittest discover -s tools/tests                    # 39 tests, stdlib only
python tools/brain.py skills --markdown > kernel/skill-router.md   # after editing kernel/skills.json
```

`replica/` holds the recon, architecture, test plan and parity report from building axlOS
with the Replica pack. It isn't installed into projects.

## Credits

Built on genOS (Van Renfred Otacan), Superpowers (Jesse Vincent), Ponytail (DietrichGebert),
Agency Agents, and Graphify. All MIT or Apache-2.0. Full notices are in `THIRD_PARTY_NOTICES.md`.
The clone lane drives the Replica skill pack.
