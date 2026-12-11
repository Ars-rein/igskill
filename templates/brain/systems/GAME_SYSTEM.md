# Game System Template

Copy this file to `SystemName.md` for every gameplay or game-infrastructure system.
Don't edit the template.

---

# [System Name]

## Purpose
_TBD_ <!-- which pillar from [[70_DESIGN]] it serves -->

## Status
`unstarted` <!-- unstarted | active | stable | deprecated -->

## Player-Facing Feel
_TBD_ <!-- what the player should feel; the feedback (VFX, SFX, UI, haptics) that sells it -->

## Responsibilities
- _TBD_

## Authority & Exploit Surface
- **Runs on:** _TBD_ <!-- server | client | shared -->
- **Trust boundary:** _TBD_ <!-- every RemoteEvent/RemoteFunction or network message and what the server validates (type, range, rate, ownership, distance/cooldown) -->
- **Known exploit vectors:** _TBD_ <!-- speed, teleport, remote spam, duplication, currency injection -->

## Tuning Knobs
- _TBD_ <!-- knob → code path and safe range. The value stays in code. -->

## Data & Persistence
- _TBD_ <!-- what is saved, where (DataStore/ProfileStore/DB), the schema version, the migration rule -->

## Telemetry
- _TBD_ <!-- events that tell us if it works (e.g. AnalyticsService funnel steps) -->

## Dependencies
- _TBD_ <!-- [[OtherSystem]] -->

## Runtime References
- _TBD_ <!-- script paths (e.g. src/server/Combat/init.server.luau), scenes, prefabs -->

## Invariants
- _TBD_ <!-- e.g. "health never below 0", "currency only changes on the server" -->

## Future Changes
- _TBD_
