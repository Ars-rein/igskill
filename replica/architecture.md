# Architecture: axlOS

Reads `recon.md` and `features.csv`. axlOS is a file-based framework, so the
Replica steps map like this: **stack** = file formats and runtimes, **schema** =
the brain file contracts, **API** = commands plus the two CLIs.

## Step 1: stack

| layer | choice | why |
| --- | --- | --- |
| kernel | Markdown (`AGENTS.md`), with protocols in `kernel/protocols/*.md` | Every agent reads markdown. Splitting the kernel keeps the always-loaded part small (gap 4). |
| Claude Code entry | `CLAUDE.md` with an `@axl/AGENTS.md` import | Claude Code inlines `@` imports, so the kernel loads without a "please read" step. |
| commands | `.claude/skills/axl-<cmd>/SKILL.md` | They're auto-discovered and slash-invocable, and the `axl-` prefix avoids `/doctor`, `/status`, `/init` and `/ship` (gaps 1 and 2). |
| Cursor / Codex / Antigravity | `.cursor/rules/axl.mdc` (`alwaysApply`) and a root `AGENTS.md` pointer | Same reach as genOS. |
| tooling | Python 3.9+ **standard library only**: `tools/brain.py`, `tools/install.py`, `tools/install_agent.py` | No pip and no network for the core. Runs anywhere genOS did (gaps 3 and 5). |
| config | JSON (`profiles/*.json`, `kernel/skills.json`) | The stdlib parses it, and agents read it as easily as YAML. |
| brain | Markdown + one YAML file (`20_PROGRESS.yaml`, a documented flat subset) | Keeps Obsidian and genOS compatibility. `brain.py` carries a subset parser. |
| tests | `unittest` (stdlib) | No install needed. |

One repo, no services. The kernel runs on whatever model the host provides.

## Step 2: schema (brain file contracts)

`brain.py doctor` enforces these. If one changes, the validator, the template
and the kernel all change together.

```
20_PROGRESS.yaml   (schema_version: 3)
  required: current_milestone, working_on[], systems_in_scope[], blocked[],
            session_summary, last_agent, last_ide, known_issues[]
  optional: schema_version, last_updated, current_scene, current_build
  format:   flat keys only; values are null | true/false | int | "string" | bare string
            | [flow, list] | block list ("- item") | block scalar ("|")
  rules:    current_milestone -> an ID in 50_ROADMAP with status active (or null when empty)
            systems_in_scope[] -> brain/systems/**/<name>.md, at most 1 folder deep

50_ROADMAP.md
  Index table:  | ID | Parent | Status | Title |
  Section:      "## <ID> — <Title>" then "- **Status:** <planned|active|done|cancelled>"
  rule: index rows == section headers; status equal; at most one active leaf

30_DECISIONS.md
  Index table:  | ID | Status | Date | Title |
  Section:      "### DEC-NNN: <Title>" then "- **Status:** <proposed|accepted|superseded|rejected>"

40_BACKLOG.md     columns exactly Todo | Done | Icebox | Rejected; no "Doing"/"In Progress"
60_AGENTS.md      Core | Milestone | Optional | Deferred | Removed
70_DESIGN.md      (game profiles) Pillars, Fantasy, Player, Core Loop (moment/session/meta),
                  Progression, Economy (sources/sinks), Monetization stance, Tuning Knobs, Content
80_PLAYTESTS.md   (game profiles) Index | PT-ID | Date | Build | Verdict |; "### PT-NNN: <title>"
systems/<Name>.md  SYSTEM.md, or GAME_SYSTEM.md for game profiles (adds Feel, Tuning Knobs,
                  Authority & Exploit Surface, Telemetry)
00_PROJECT.md     genOS sections plus "## Stack Profile" (one profile id; the line brain.py reads)
links             brain-internal links are [[wikilinks]]; [t](x.md) pointing into brain/ is auto-fixed
```

## Step 3: API

### Commands (type the keyword, or the slash skill)

| keyword | slash | does | flow | writes |
| --- | --- | --- | --- | --- |
| `kickoff [intent]` | `/axl-kickoff` | BOOT, Skill Gate, Persona Gate, Ponytail, plan, exec command | F02 | nothing until approved |
| `shutdown` | `/axl-shutdown` | state updates, then `brain.py doctor --fix` as the Sanity Gate | F02 | brain |
| `status` | `/axl-status` | `brain.py status` | F02 | none |
| `doctor` | `/axl-doctor` | `brain.py doctor --fix`, then a semantic review | F04 | brain (repairs) |
| `batch [scope]` | `/axl-batch` | Builder/QA loop, plus a playtest step for game profiles | F03 | code + brain |
| `update` | `/axl-update` | `install.py --update` plan, approval, `--yes` | F05 | framework files only |
| `setup` | `/axl-setup` | Day 0: detect profile, `brain.py init`, tooling, workforce | F01 | brain |
| `workforce` | `/axl-workforce` | re-audit roster, `install_agent.py` | F06 | 60_AGENTS + skills |
| `design [area]` | `/axl-design` | GDD workshop: pillars, loop, economy, level, feature | new | 70_DESIGN, decisions |
| `playtest [goal]` | `/axl-playtest` | plan, run (Studio MCP / browser / engine), record PT, file tasks | new | 80_PLAYTESTS, backlog |
| `clone <target>` | `/axl-clone` | the Replica lane: apps get the full pipeline, games get a mechanics study | new | `replica/`, roadmap |
| `ship` | `/axl-ship` | per-profile preflight gate; nothing goes live without the user's go | new | `replica/deploy.md` or the ship log |
| `skills [task]` | `/axl-skills` | routes a task to skills, agents and MCPs; `brain.py skills` audits what's installed | new | none |

### CLI: `tools/brain.py`

```
brain.py doctor [--fix] [--json]      exit 0 healthy, 1 errors remain, 2 warnings only
brain.py status
brain.py init --profile <id> [--force]
brain.py detect [<project-root>]      suggest profiles from detection markers
brain.py decision "<title>"           next DEC id, entry + index row
brain.py milestone <id> "<title>" [--parent <id>]
brain.py playtest "<title>" [--build <b>]
brain.py profiles
brain.py skills [--markdown] [--check]   router table; --check marks installed/missing
```
Global: `--brain <dir>` (defaults to `<AXL>/brain`, where `<AXL>` is the script's parent's parent).

### CLI: `tools/install.py`

```
install.py <target> [--profile <id>] [--sidecar axl] [--dry-run]
install.py <target> --update [--yes]   without --yes: print the plan only
```
It writes `<target>/<sidecar>/.axl-manifest.json` (version and core file list) so
updates touch only files axlOS owns.

## Step 4: the parts that bite

- **Never destroy human content.** Repairs rebuild *index tables* from sections (the sections are the
  truth), and never the other way round. PROGRESS rewrites keep every value and use canonical comments.
- **Update shield.** `install.py --update` refuses any path under `<sidecar>/brain/` and any skill or rule
  not in the manifest. A test proves it.
- **YAML subset.** Anything outside the subset is a doctor *error* with the line number, never a silent
  misparse.
- **Windows paths and encodings.** Everything uses pathlib and reads and writes UTF-8 explicitly, with
  newline handling pinned.
- **Router drift.** `skills.json` is the source. `skill-router.md` is generated from it, and a test fails
  when they differ.
- **Clean-room game rule.** The game clone lane studies mechanics and genre patterns only. It never
  recreates a specific game's name, characters, art, music, levels or look.
- **Roblox server authority.** The game system template forces a stated trust boundary for every
  RemoteEvent and RemoteFunction.

## Step 5: build order

1. **Vertical slice.** Kernel, `brain.py doctor/status/init`, templates, the `axl-kickoff` and
   `axl-shutdown` skills, and `install.py`, so one install into a temp project can kickoff and
   shutdown cleanly. (S01, S02, S08–S14, F01, F02)
2. **Must-haves.** The rest of the commands, the profiles (including roblox, web-game and
   game-design), the game brain docs, the skill router, and the clone and ship lanes.
3. **Should-haves.** The vendored Superpowers, Ponytail and Graphify skills, Cursor rules, the
   installer for personas, and model tiers.
4. **Could-haves.** README diagram, Codex pointer.
