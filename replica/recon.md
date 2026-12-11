# Recon map: genOS (AI agent framework, file-based)

Scope: the whole framework. It is small: one kernel file, 7 commands, a 7-file
Project Brain, 7 stack profiles, 21 bundled skills, 1 installer script.
For: the owner of this repo, to build **axlOS**, a successor that keeps genOS's
memory model and fixes its gaps for web development, game design and Roblox.
Date: 2026-12-10

genOS is MIT-licensed, so studying and deriving from it is allowed. Attribution
is kept in `THIRD_PARTY_NOTICES.md`. genOS has no UI, so this recon swaps
the usual units: **screens are commands and brain files**, **flows are the
workflows a developer runs**, and **components are the reusable protocol
blocks**.

## Sources

| # | source | URL | notes |
| --- | --- | --- | --- |
| 1 | repo (MIT) | https://github.com/verdenef/genOS | cloned read-only into the scratchpad, 135 files, v3.2 |
| 2 | kernel | https://github.com/verdenef/genOS/blob/main/AGENTS.md | 770 lines, the whole operating model |
| 3 | README | https://github.com/verdenef/genOS/blob/main/README.md | positioning, 5-layer stack, quickstart |
| 4 | profiles | https://github.com/verdenef/genOS/tree/main/profiles | 7 profile.yaml files |
| 5 | prompts | https://github.com/verdenef/genOS/tree/main/guides/prompts | setup-init, batch, kickoff, shutdown, update |
| 6 | installer | https://github.com/verdenef/genOS/blob/main/guides/scripts/install_agent.py | stdlib persona fetcher |
| 7 | persona catalog | https://github.com/msitarzewski/agency-agents | real paths checked through the public GitHub tree API |
| 8 | Replica pack | the local install at `~/.claude/skills/replica-*` (from Jakeschincariol/replica-skill) | the clone pipeline to embed as commands |
| 9 | roblox-game skill | the local install at `~/.claude/skills/roblox-game` | Roblox routing table to embed |

## Core loop

`kickoff` → plan against the roadmap milestone → execute → `shutdown` writes
the brain, so the next session (any IDE, any model) resumes with no chat history.

## Screens (commands and brain files)

| ID | screen | how you reach it | purpose | key components | states seen |
| --- | --- | --- | --- | --- | --- |
| S01 | `kickoff` | type `kickoff [intent]` | boot, plan, recommend an execution command | BOOT, Persona Gate, Graphify hook, Ponytail filter, Model Tier block | resume, fresh, advance, scoped, `tooling`, `workforce` |
| S02 | `shutdown` | type `shutdown` | persist state, Sanity Gate | State Updates, Sanity Gate checklist | mid-milestone pause, milestone complete |
| S03 | `doctor` | type `doctor` | diagnose and repair the brain | Diagnostic Checklist, Auto-Repair table, Health Report | healthy, repaired, needs human |
| S04 | `status` | type `status` | read-only summary | PROGRESS + roadmap read | empty brain, active |
| S05 | `batch` | type `batch [scope]` | autonomous multi-task run | Workforce Gate, Builder/QA loop, 2-retry budget | QA missing (halt), blocked, done |
| S06 | `update` | type `update` | upgrade the framework, shield the brain | drift check, Upgrade Plan, Shield List | up to date (stop), legacy v1/v2, outdated v3 |
| S07 | Day 0 setup | paste `setup-init.md` | onboarding in 4 phases | profile detection, brain fill, tooling, workforce | blank repo, existing code, prose, hybrid |
| S08 | `00_PROJECT.md` | brain | intent (human-owned) | `_TBD_` sections | empty, filled |
| S09 | `20_PROGRESS.yaml` | brain | cold-start execution RAM | 8 required keys | null, mid-work |
| S10 | `30_DECISIONS.md` | brain | ADR log | Index + DEC entries | empty, populated |
| S11 | `40_BACKLOG.md` | brain | ad-hoc queue | Todo/Done/Icebox/Rejected | |
| S12 | `50_ROADMAP.md` | brain | sole milestone authority | Index + Mx.y sections | |
| S13 | `60_AGENTS.md` | brain | workforce roster | Core/Milestone/Optional/Deferred/Removed | |
| S14 | `systems/*.md` | brain | per-system design and status | SYSTEM.md template | unstarted → deprecated |
| S15 | profiles | `profiles/<id>/profile.yaml` | stack defaults | detection, MCPs, agents, starter systems | |
| S16 | `install_agent.py` | CLI | fetch personas into `.agents/skills` + `.cursor/rules` | `--list`, `--force` | offline fallback |

## Flows

```
F01 Install into a project
    paste 5-step install prompt -> S07 setup (4 phases) -> first S01 kickoff
    happy path: 1 paste + ~4 approvals, all done by the LLM reading a prompt
    edge: subfolder install, existing CLAUDE.md, scaffolding already committed

F02 Daily session
    S01 kickoff -> approve plan -> copy execution command into a new session -> work -> S02 shutdown
    happy path: 3 typed commands + 1 approval
    edge: brain empty (stops), conflicting working_on, invalid milestone pointer

F03 Autonomous batch
    S05 batch -> Workforce Gate -> per task Builder -> QA -> brain write -> next
    edge: no QA agent (hard halt), 2 failed retries (blocked), dirty git tree

F04 Repair the brain
    S03 doctor -> checklist -> auto-repair -> Health Report
    edge: invalid pointer needs a human; every check is done by the LLM reading files

F05 Upgrade
    S06 update -> fetch upstream -> drift -> plan -> approve -> apply with shields -> S03
    edge: already current (stop), legacy markers, Graphify tip

F06 Add a specialist
    S01 kickoff workforce -> gap check -> install_agent.py --list -> approve -> install -> S13
```

## Components (reusable protocol blocks)

| component | variants | states | used on |
| --- | --- | --- | --- |
| BOOT sequence | full, scoped | valid, warning, empty-brain stop | S01, S05 |
| Empty Brain Protocol | | uninitialized, initialized | S01, S02, S07 |
| Sanity Gate | shutdown, batch | pass, repaired | S02, S05 |
| Hard Persona Gate | kickoff, batch | covered, gap → ask | S01, S05 |
| Ponytail filter | | | S01 |
| Model Tier block | Sequential, SDD, SDD + Tier Routing | | S01 |
| Approval gate | | waiting, approved | S05, S06, S07, F06 |
| Shield list | | | S06 |
| Index/section sync | roadmap, decisions | in sync, drifted | S02, S03 |

## Inferred data model

```
Project      vision, research_goal, scope, stack, core_loop, constraints, success_criteria
             evidence: templates/brain/00_PROJECT.md   confidence: high
Progress     schema_version, last_updated, last_agent, last_ide, current_milestone (-> Milestone.id),
             current_scene, systems_in_scope[] (-> System.name), working_on[], known_issues[],
             blocked[], session_summary
             evidence: templates/brain/20_PROGRESS.yaml   confidence: high
Decision     id DEC-NNN, title, status (proposed|accepted|superseded|rejected), date, reason, impact, supersedes
Milestone    id Mx.y, parent, status (planned|active|done|cancelled), objective, deliverables, criteria, deps, systems
BacklogItem  id TASK-NNN, text, column (todo|done|icebox|rejected), ref -> Decision
System       name, purpose, status (unstarted|active|stable|deprecated), responsibilities, deps[[]], runtime refs, invariants
Agent        name, tier (core|milestone|optional|deferred|removed), source path
Profile      id, name, detection_indicators[], recommended_mcps[], recommended_agents[], starter_systems[]
```

Relationships: Progress 1-1 Milestone (pointer), Progress n-n System (scope),
Decision 1-n BacklogItem, Milestone n-n System, Profile 1-n System (starter).

## What genOS does well (keep)

- One authoritative file per kind of truth, and no copying state between them.
- Zero-chat-history recovery, so any model or IDE can resume.
- Refusing to invent content when the brain is empty (`_TBD_` semantics).
- Approval gates before installs, upgrades and invented scope.
- Critical evaluation of proposals, so the agent doesn't just agree.

## Gaps found (the things axlOS fixes)

1. **Skills aren't discovered by Claude Code.** They sit in `.agents/skills/`. Claude Code
   auto-loads `.claude/skills/`, so the bundled skills only work when kickoff tells the model to open them.
   None of them is a slash command.
2. **Command names clash with Claude Code built-ins.** `/doctor`, `/status` and `/init` already exist,
   and typing the bare keyword works only because the kernel is loaded.
3. **Every integrity check is done by an LLM reading a checklist.** That isn't deterministic.
   No script validates YAML, index sync, pointers or links.
4. **The kernel is 770 lines, loaded into every session**, including the full update and model-mapping protocols
   that most sessions never use.
5. **Install and update are multi-step prompts run by the LLM.** Nothing scripted, so nothing repeatable.
6. **Game support is shallow.** One gamedev profile (Unity/Godot/Unreal) with 4 starter systems. No Roblox,
   no web games, no game design document, no playtest record, no economy or tuning model, and no
   server-authority or exploit invariants.
7. **There's no skill routing.** It doesn't know about the web design, motion, Roblox Studio, document or media
   skills installed on the machine, so the right skill is never loaded for the task.
8. **There's no clone or competitor-study lane.** The Replica pipeline lives outside the brain.
9. **There's no ship gate.** Nothing checks before a web deploy or a Roblox publish.
10. **The model mapping hardcodes model names** (Haiku, GPT-4o), which contradicts its own "timeless tiers" rule.

## Feature matrix

See `features.csv`. Must: 24, should: 8, could: 3, skip: 3. Plus 14 axlOS-only
rows (original = no).

## Out of scope (cannot or should not be cloned)

- The upstream repos' own catalogs (Agency Agents, Superpowers). axlOS points at them
  or vendors the MIT files with notices, and doesn't rewrite them.
- genOS's self-hosted `brain/` and `docs/superpowers/` history. That's genOS's own project record.
- Obsidian itself. axlOS keeps the wikilink compatibility only.

## Size

Screens 16, flows 6, entities 8. Hard parts: a dependency-free YAML subset parser
for PROGRESS, auto-repair that never destroys human content, an update path that
provably never touches `brain/`, and Roblox/web routing that stays correct as
skills change. Size: **M** (a few focused sessions).
