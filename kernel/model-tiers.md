# Model tiers and the execution command

axlOS names **tiers**, not model versions. The executing host maps each tier to the
best model it has at the moment.

| Tier | Use for | Session |
|---|---|---|
| **Flagship** | `kickoff` planning, `batch`, `design`, `clone`, `ship`, architecture, multi-system judgment, all reviewers | always a **new** session |
| **Balanced** | daily implementation, known-cause fixes, `playtest`, `workforce`, `update` | continue if the context is clean |
| **Fast** | `shutdown`, `doctor`, `status`, `skills`, mechanical edits (copies, string sweeps, brain records) | either |

Never use Fast for files with invisible rules (naming conventions, setup order,
Roblox trust boundaries, single-hint invariants).

## Output block (end of every kickoff)

```
💡 Recommended Model & Session: <host's Flagship|Balanced model> (effort: <level>) in a <new|continued> session.
```

Then **exactly one** recommended command, with a one-sentence reason:

- **Sequential**: tasks are tightly coupled or tiny.
  ```
  kickoff execute the approved plan: <path>
  ```
- **SDD**: tasks are independent and the codebase rules are visible.
  ```
  kickoff execute the approved plan: <path> using subagent-driven-development
  ```
- **SDD + Tier Routing**: tasks are independent, but there are domain rules, runtime checks or engine work (Roblox, Unity…).
  ```
  kickoff execute the approved plan: <path> using subagent-driven-development; Flagship for design/judgment tasks and all reviewers, Balanced for known-cause fixes, Fast only for mechanical steps
  ```

List the other two under `Alternative execution options:`. Only the coordinator drives
Studio, editors and browsers. Prefer a new session over compacting. After `shutdown`,
the next milestone starts fresh.
