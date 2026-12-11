# Protocol: kickoff

`kickoff [intent]`: start or resume a session, and finish with an approved plan plus
exactly one recommended execution command. Write no code before approval.

## 1. BOOT
Run AGENTS.md §5 in full. If the Empty Brain rule applies, stop and ask for intent
(or offer `setup`).

## 2. Route the session

| Brain state | Say | Then |
|---|---|---|
| `working_on` has items | "You were mid-work on X; here's where you left off." | Plan the rest |
| `working_on` empty, milestone active | "Active milestone is Mx.y." | Plan it |
| Milestone done, a next one exists | "Mx.y is done; next is Mx.z." | Propose the pointer move, then plan |
| Intent given (`kickoff fix the shop`) | Scope to it | Check it fits the active milestone. If not, offer a backlog item or a new milestone |
| `kickoff execute the approved plan: <path> [...]` | — | Load the plan and run it in the stated mode (§8) |
| `kickoff tooling` | — | Read the profile's `recommended_mcps`, check each one, and offer approval-gated setup (Graphify only for an existing codebase) |
| `kickoff workforce` | — | Run `workforce.md` |

## 3. Skill Gate (new in axlOS)
Classify the work (UI, motion, Roblox systems, data, economy, level, deploy, docs…)
and look it up in `kernel/skill-router.md`. **Load the lead skill for each kind of
work now**, before you plan, and name them in the plan header. Roblox: also call
`list_roblox_skills` when Studio is connected.

## 4. Hard Persona Gate
Read `brain/60_AGENTS.md`. For each active agent, open its definition file
(`.claude/skills/<slug>/SKILL.md`, `.cursor/rules/<slug>.mdc`, or the host's
subagent type) and cite 2–3 rules that govern this milestone. Don't quote agents
from memory. If a discipline the work needs isn't covered (security, accessibility,
economy, performance…), search with `python <AXL>/tools/install_agent.py --list <kw>`
and ask before you install.

## 5. Topology (optional)
If `graphify-out/graph.json` exists, check it's fresh and query callers and blast
radius for the files in scope. Otherwise skip quietly and use search.

## 6. Ponytail filter
Apply the Ladder of Restraint (`.claude/skills/ponytail`): YAGNI → reuse → stdlib or
engine built-in → a one-liner → only then new code. Cut anything that doesn't serve
the milestone's completion criteria.

## 7. The plan
Use `writing-plans`. Every task gets files, a test or verification step, and the
roadmap criterion it serves. Game profiles: name the pillar each feature serves
and end with a playtest task (`playtest`). Web: end with a browser check of every
touched screen.

## 8. Output
Use the model-tier block in `kernel/model-tiers.md`: one line of
`Recommended Model & Session`, then the **Recommended Execution Command** block
(exactly one, with a one-sentence reason), then the alternatives. Wait for approval.
On approval, add the tasks to `working_on` and set `systems_in_scope`.
