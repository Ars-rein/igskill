# Protocol: batch

`batch [scope]`: autonomous multi-task execution with a Builder/QA loop. Scope is
`AUTO` (default: cluster 2–4 related items), `ACTIVE_MILESTONE`, or an explicit list
(`batch M2.1, TASK-014`).

## Phase 0: gates (hard stops)
1. **Workforce gate.** `60_AGENTS.md` must list at least one **Builder** and at least one
   **QA** agent (e.g. Reality Checker, Code Reviewer, Evidence Collector). If QA is missing, stop:
   recommend one from the profile's `recommended_agents` with role `qa`, and don't touch code.
2. **Clean tree.** `git status` is clean (or the human accepts the dirty files).
3. **Brain healthy.** `brain.py doctor` exits 0 or 2.
4. **Skill Gate.** Load the router skills for the batch's work (`kickoff.md` §3).

## Phase 1: triage
Resolve the scope, show the batch and its order, and wait for one approval. After
that, run the batch end to end without stopping.

## Phase 2: per task
**Builder.** Read the builder's definition file and apply its rules. Load the
in-scope system files (respect invariants and the trust boundary). Implement
test-first (`test-driven-development`). Build, compile or lint with zero errors.

**QA (switch persona explicitly).** Read the QA definition file. Check every
acceptance criterion, look adversarially for regressions, null, range and authority
holes, and run the tests. Then verify at runtime by profile:

| Profile | Runtime verification |
|---|---|
| roblox | Studio MCP: `start_stop_play` → exercise the feature (`execute_luau` / `character_navigation`) → `get_console_output` with zero errors → `screen_capture` as evidence → stop play |
| web-* | the browser tool on the dev server: the flow, console clean, screenshot at desktop and mobile width |
| gamedev | engine MCP play mode and console, or a human checklist |
| other | tests and CLI output |

**Self-healing budget: 2 retries.** QA names the defect, Builder fixes it, then re-test.
If it still fails, add the task to `blocked` and stop the batch with a report.

## Phase 3: atomic persistence (after each passing task)
Update the touched system files, the roadmap or backlog item, and PROGRESS
(`working_on`, a running `session_summary`), then run `brain.py doctor --fix`.
Game profiles: if the task changed feel, add a short `playtest` entry with what
was observed.

## Phase 4: advance
Move to the next task. When the batch is done, run `shutdown` and report: done,
blocked, evidence links, and the next recommended batch.

Only the coordinator drives Studio, the editor or the browser. Subagents write code
and tests.
