## Parity: 98.9 / 100

features 98.9  (35 counted, must-haves 24 of 24 done)

## By area, weakest first
- install                       50.0  (1 features)
- kernel                       100.0  (5 features)
- commands                     100.0  (9 features)
- onboarding                   100.0  (1 features)
- brain                        100.0  (8 features)
- profiles                     100.0  (1 features)
- workforce                    100.0  (3 features)
- quality                      100.0  (2 features)
- tooling                      100.0  (1 features)
- sessions                     100.0  (1 features)
- ide                          100.0  (2 features)
- docs                         100.0  (1 features)

## Missing, in build order
- [should] install: Sidecar git isolation, partial  (framework is git-tracked by default so teammates get working /axl-* commands; root scratch is ignored; no opt-in "untracked sidecar" flag yet)

## Left out on purpose (not scored)
- Self-hosted genOS brain: genOS's own project record; not part of the product
- docs/superpowers plan history: genOS's own design history
- Hardcoded model names per platform: replaced by tier names only (fixes gap 10)

## Yours, not in the original (not scored)
- Skills discoverable as Claude Code slash commands
- Command names that do not clash with built-ins
- Deterministic brain validator and repair script
- Lean kernel with protocols loaded on demand
- Scripted install and update with dry-run plan
- Roblox profile with Studio MCP and Luau invariants
- Web game and game-design profiles
- Game Design Doc in brain (pillars/loop/economy/tuning)
- Playtest log with findings to backlog
- Game system template (authority/exploits/tuning/telemetry)
- Skill router across web/game/Roblox/media skills
- Router installed-skill audit
- Clone lane wiring the Replica commands
- Ship gate per profile (web deploy / Roblox publish)

## Layout diff

Not applicable: genOS and axlOS have no screens. The structural equivalent is the file layout, which
maps 1:1 for the brain (`00`–`60`, `systems/`) so a genOS brain migrates with no edits. Proof: genOS's
own self-hosted brain passed `doctor` with exit 0 after `install.py --from-genos` (test plan F05-H3).

## Behaviour diff

| Flow | genOS does | axlOS does | Verdict |
|---|---|---|---|
| F01 install | paste a 5-step prompt; the LLM copies files and edits gitignores (non-repeatable) | `python tools/install.py <project> --profile <id>`: one command, deterministic, `--dry-run` | keep (better) |
| F02 daily session | `kickoff` → approve → paste command → `shutdown` (3 commands + 1 approval) | same 3 + 1, plus the Skill Gate loads the routed skills before planning | keep, same clicks |
| F02 command entry | bare keywords only; `/doctor` and `/status` would hit Claude Code built-ins | keywords **and** `/axl-*` slash skills, discoverable in the picker | keep (better) |
| F03 batch QA | Builder/QA by persona; verification is "run tests" | adds a runtime check per profile (Roblox Studio play + console, browser at 2 widths, engine) | keep (better) |
| F04 doctor | the LLM reads a 6-point checklist and edits files | `brain.py doctor --fix`: 14 checks, exit codes, idempotent, never rewrites unparseable YAML; then an LLM semantic pass | keep (better) |
| F05 update | the LLM diffs against upstream by reading | `install.py --update` prints an exact file plan; `--yes` applies with backups; a manifest scopes what's touched | keep (better) |
| Session cost | 770-line kernel in every session | 147-line kernel; protocols load only when their command runs | keep (−81% always-loaded text) |
| Game work | 1 profile, 4 starter systems | 3 game profiles + GDD, playtest log, game system template, `design`/`playtest` commands, Roblox publish gate | new |

## Verdict

**Shippable. Better than the original on the axes recon set out to fix (gaps 1–10).**
All 24 must-haves done, feature score 98.9, no open S1/S2 bugs (3 found, 3 fixed; see `bugs.md`).

## Next five

1. Opt-in `--untracked` flag for teams who want the sidecar out of git (the one `partial` row).
2. Run one real `setup` → `kickoff` → `batch` → `shutdown` cycle in a live Roblox place with Studio open, to exercise the Studio-MCP verification steps end to end (not automatable from here).
3. Same for a web-frontend project with the browser tool.
4. `replica-entrepreneur`-style pass on genOS's GitHub issues once it has public feedback (it has none yet), to find what its users want.
5. Publish axlOS as its own repo (your call: name, visibility).
