# Protocol: shutdown

Mandatory at the end of every working session. An incomplete shutdown breaks the
next agent.

## 1. State updates (only what changed)
1. `brain/systems/<Name>.md`: design intent, invariants, trust boundary or **Status**
   changed. Not for pure code edits.
2. `brain/50_ROADMAP.md`: milestone started, completed, cancelled or redefined. When
   one completes: set it to `done` and the next approved one to `active`.
3. `brain/30_DECISIONS.md`: new decisions (`brain.py decision "…"`).
4. `brain/40_BACKLOG.md`: new ad-hoc items and finished ones. Never milestone status.
5. Game profiles: `70_DESIGN.md` if design intent changed (with human approval),
   and `80_PLAYTESTS.md` if anything was played.
6. `brain/20_PROGRESS.yaml`:
   - milestone completed: `working_on: []`, pointer to the next milestone
   - pausing: keep only open, in-flight items in `working_on`
   - `last_updated`, `last_agent`, `last_ide`, `current_build` (if a build was tested)
   - `session_summary`: self-contained. What finished, what remains, the first thing
     the next agent does, with IDs and paths. It must make sense with no chat history.

## 2. Sanity Gate (zero tolerance)
```
python <AXL>/tools/brain.py doctor --fix
```
Repeat until it exits **0**, or **2** where the only warning is an expected one
(e.g. empty brain). Exit 1 means a check needs a human (e.g. an invalid milestone
pointer): ask, then re-run. Without Python, run the checklist in `doctor.md` by hand.

Then check by hand the one thing the tool can't see:
- [ ] no system outside `systems_in_scope` had its design changed this session

## 3. Report
Give a brief summary in chat. The durable record is the brain, not the chat. Recommend
a **new session** for the next milestone.
