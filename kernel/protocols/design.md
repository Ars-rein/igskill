# Protocol: design

`design [area]`: a game design workshop that writes design intent into
`brain/70_DESIGN.md`. The human owns the intent: you propose, they choose. Areas:
`pillars`, `loop`, `progression`, `economy`, `monetization`, `level <name>`,
`feature <name>`, `review`. With no area, find the first `_TBD_` section in order.

Lead skill: `brainstorming` (one question at a time). Personas: Game Designer
(always), plus Economy Designer (economy, monetization), Level Designer (level),
and Roblox Experience Designer on `roblox`. Read their definitions first.

## Per area

| Area | What you produce | Done when |
|---|---|---|
| pillars | 3 one-line pillars + fantasy + hook | each pillar can kill a feature ("does X serve a pillar?") |
| loop | moment / session / meta loop, first 5 minutes beat by beat | every step has an action, feedback and reward |
| progression | what grows, the unlock order, the pacing curve | the curve is written as a table, with a time target per tier |
| economy | currencies, sources/sinks table, inflation guard, a simulation (sheet via `xlsx`, or a script) | the sim shows time-to-goal per tier and no runaway currency |
| monetization | what's sold, what's never sold, price ladder | it fits the platform rules (Roblox: paid random items show odds; follow the age and monetization guidelines) and the pillars |
| level / feature | a one-page spec: goal, player verbs, beats, layout or flow sketch, tuning knobs, risks | it names its pillar and a testable success criterion |
| review | check every feature and system against the pillars; list the orphans | orphans are cut or justified in a decision |

## Rules
- Offer 2–3 options with trade-offs, recommend one, and let the human pick.
- Record each choice as a decision (`brain.py decision`) once accepted. Update
  `70_DESIGN.md` only with accepted content.
- Numbers go to code. In the doc, record the **knob, intent, safe range and code path**.
- Studying other games is fine for **mechanics and genre conventions**. Never copy a
  specific game's name, characters, art, music, levels or look; design something
  original (see `clone.md` for the study method).
- End with: what changed, the decisions recorded, and the next design area or a
  proposed milestone (the human approves it).
