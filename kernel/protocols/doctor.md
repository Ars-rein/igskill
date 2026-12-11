# Protocol: doctor

## 1. Deterministic pass
```
python <AXL>/tools/brain.py doctor --fix
```
Paste the Health Report table it prints. What it checks and repairs:

| Check | Auto-repair |
|---|---|
| required brain files exist | restore from `templates/brain/` |
| PROGRESS parses (flat YAML subset) and has every required key | add missing keys (null / []) |
| list keys are lists | wrap a scalar in a list |
| `systems_in_scope` entries have files (1 folder deep) | remove dead entries |
| `current_milestone` exists and is `active` | none: ask the human |
| `working_on` empty when the pointer's milestone is done | clear it |
| roadmap Index ↔ sections (IDs, status, title) | rebuild the Index from the sections |
| decisions Index ↔ sections | rebuild the Index |
| playtests Index ↔ sections | rebuild the Index |
| backlog has no Doing / In Progress column | remove it and move its items to Todo |
| `systems/README.md` has no Status column | drop the column |
| game profile files (70/80) exist | add from template |
| brain-internal links are `[[wikilinks]]` | convert |
| more than one active leaf milestone | warning only |

Exit codes: 0 healthy · 2 warnings only · 1 errors remain (they need a human).

## 2. Semantic pass (the agent, after the tool)
The tool can't judge meaning. Check:
- No invented content under `_TBD_` (milestones, systems or decisions the human never approved).
- `session_summary` is self-contained, and current.
- No state duplication across files (milestone criteria copied into PROGRESS or BACKLOG).
- Game system files declare a trust boundary when the system touches the network.
- `70_DESIGN.md` holds intent and ranges, not copied code values.

Report findings beneath the table. Fix structure yourself. Ask before you change
anything that looks like intent.

## Manual fallback (no Python)
Run the same table by reading the files: parse PROGRESS by eye against the required
keys, compare each Index table to its headers, and grep for `](` links into `brain/`.
