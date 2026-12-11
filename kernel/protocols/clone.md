# Protocol: clone

`clone <target>`: the Replica lane, wired into the brain. It has two tracks and the
same clean-room rule (AGENTS.md §9).

## Track A: apps and websites (the full Replica pipeline)
Run the skills in order. Each one reads the files the previous one wrote in `replica/`:

| Step | Command | Writes |
|---|---|---|
| 1 | `/replica-recon` | `replica/recon.md`, `features.csv`, `screens/` (reference only, never shipped) |
| 2 | `/replica-architect` | `replica/architecture.md`, schema |
| 3 | `/replica-design` | `replica/design/` tokens and components (original assets, open fonts) |
| 4 | `/replica-build` | the app, `build-log.md`, ticks `features.csv` |
| 5 | `/replica-backend` | auth, DB with access rules, payments, email (the user's own keys) |
| 6 | `/replica-test` | `test-plan.md`, `bugs.md`, `e2e/` |
| 7 | `/replica-diff` | `parity.md` (feature score, colour-blind layout diff) |
| 8 | `/replica-entrepreneur` | `feedback.md`, `fixes.md` (real, linked reviews only) |
| 9 | `/replica-brand` | `brand.md`, `brand.json`; `sweep.py` must come back clean |
| 10 | `/replica-launch` | `launch/` landing, pricing, listing |
| 11 | `/replica-deploy` | `deploy.md` (via `ship`) |

**Brain wiring.** After step 2, propose roadmap milestones that mirror the architecture's
build order (vertical slice → must → should → could → fixes). Each step's output path
goes in the milestone's deliverables. Parity and must-haves become completion criteria.
Steps 8–11 are skipped for internal tools unless the human wants to sell it.

## Track B: games and Roblox (mechanics study)
You may study a **genre** or **a game's mechanics**. You may not rebuild **a specific
game**: no name, characters, story, art, music, sound, level layouts, UI look or
branding, even renamed.

1. **Recon (mechanics only)** with `replica-recon` adapted: write `replica/recon.md` with
   - the loop (moment / session / meta), the player verbs, progression gates
   - systems inventory (S01…) instead of screens: what each system does and what state it keeps
   - the economy shape: currencies, sources and sinks, the rough pacing (as observed in public play, docs and wikis)
   - monetization surface: what's sold, and how prominently
   - the genre conventions players expect vs. this game's twist
   Sources: public gameplay, official pages, patch notes, wikis. Your own play is fine.
   No decompiling, no ripping assets, no reading private code.
2. **Player voice** with `replica-entrepreneur`: real, linked reviews, threads and comments.
   What players love, hate and ask for.
3. **Differentiate.** Run `design pillars` and `design loop` and write an **original** design:
   your own fantasy, setting, art direction and twist on the genre. Record "what we keep
   (genre conventions)" vs. "what we change (our angle)" as a decision.
4. **Build** through the normal roadmap (`kickoff` → `batch`), with the profile's skills
   (roblox-game for Roblox).
5. **Brand sweep.** Before `ship`, run `replica-brand`'s `sweep.py` with the studied game's
   names in `--avoid`. It must come back clean.

If a request is really "make game X again, call it something else", say that's out of
bounds and offer Track B instead.
