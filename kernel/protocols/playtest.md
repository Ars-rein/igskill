# Protocol: playtest

`playtest [goal]`: plan a play session, run it (automated where possible), record the
evidence and turn findings into work. **Only observed facts go in the record.**

## 1. Plan
Goal (one question this test answers, tied to a pillar or a milestone criterion),
build/place version, scenario steps, what counts as pass, and the metrics to note.

## 2. Run, by profile

| Profile | How |
|---|---|
| roblox | Studio MCP: `get_studio_state` → `start_stop_play` → drive with `character_navigation`, `user_keyboard_input` / `user_mouse_input`, or `execute_luau` for state setup → `get_console_output` → `screen_capture` / `video_capture` → stop. For multi-device UI: `rbx-device-simulator-lua`. For lag: `rbx-network-simulator`. For frame cost: `rbx-perf-profiling`. |
| web-game / web-* | the browser tool against the dev server: play the scenario, read the console, screenshot at desktop and phone width, record a GIF for feel |
| gamedev | the engine MCP's play mode and console; otherwise a human checklist |
| game-design | a paper or web prototype; human testers |

What automation can't judge (fun, clarity, frustration) needs a human. Give the human a
short checklist and wait for their answers. **Never write a tester's reaction you
didn't receive.**

## 3. Record
```
python <AXL>/tools/brain.py playtest "<goal>" --build <version>
```
Fill in Goal, Setup, Observations (what happened, with evidence paths), Metrics (only
measured ones), Verdict (`pass` | `mixed` | `fail`).

## 4. Findings → work
Bugs become `- [TASK-n] …` in the backlog (ref PT-n). Design questions become
proposed decisions. If the playtest closes a milestone criterion, say so; the
roadmap status changes only at `shutdown`. Set `current_build` in PROGRESS.
