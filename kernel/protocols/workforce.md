# Protocol: workforce

Assemble or re-audit the specialist roster. Run it only once Vision and at least one
milestone exist.

1. **Audit.** Read 00_PROJECT, PROGRESS (`working_on`, `systems_in_scope`), ROADMAP,
   DECISIONS, the in-scope systems, and (games) 70_DESIGN. List the disciplines the work needs.
2. **Sources, in order.**
   - The host's own subagent types (Claude Code lists them; e.g. Game Designer,
     Roblox Systems Scripter, Frontend Developer). They need no install.
   - The profile's `recommended_agents` (`profiles/<id>.json`): each has `local_agent` and/or
     an `agency` path in msitarzewski/agency-agents.
   - The catalog: `python <AXL>/tools/install_agent.py --list <keyword>`.
3. **Recommend** in groups: Core, Milestone, Optional, Not needed. Give one reason per agent.
   Every project needs **one Builder and one QA**, or `batch` won't run.
4. **Wait for approval.** Never install before a yes.
5. **Install** the approved catalog personas:
   `python <AXL>/tools/install_agent.py <category>/<slug>.md [...]`
   That writes `.claude/skills/<slug>/SKILL.md` and `.cursor/rules/<slug>.mdc`.
6. **Record** them in `60_AGENTS.md` with source, role (builder / qa / design) and reason, plus the
   review date.

**Lifecycle.** During each `kickoff`, check for gaps against the active milestone. When a
milestone closes, promote Deferred agents whose milestone is now active, and propose retiring
Milestone agents that are finished.
