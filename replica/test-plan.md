# Test plan: axlOS

Built from the flows in `recon.md`. axlOS has no browser UI, so the "e2e" layer drives the CLIs
against throwaway projects in the scratchpad. The unit layer is `tools/tests/` (40 tests, stdlib
`unittest`). Run it with `python -m unittest discover -s tools/tests`.

| Case | Flow | Steps | Expected | Automated | Result |
|---|---|---|---|---|---|
| F01-H1 | install | `install.py "<path with spaces>" --profile roblox` | sidecar, skills, rules, CLAUDE.md import, AGENTS.md pointer, gitignore, game brain | test_install.test_fresh_install_layout + manual | pass |
| F01-E1 | install | existing CLAUDE.md | appended once, original text kept | test_existing_claude_md_is_preserved | pass |
| F01-E2 | install | `--dry-run` | nothing written | test_dry_run_writes_nothing | pass |
| F01-N1 | install | second install / unknown profile / target = source repo | refused, exit 1 | tests | pass |
| F02-H1 | session | init → vision → milestone → decision → doctor | exit 0, indexes in sync | test_ids_and_index_sync | pass |
| F02-E1 | session | emoji and accents in vision and titles | stored and shown intact | manual + test | pass |
| F02-E2 | session | `\|` in a title | table cell escaped, no desync | test_pipe_and_emoji_in_titles | **failed → fixed (BUG-001)** |
| F02-E3 | session | 200-char title | stored, index row intact | manual | pass |
| F02-E4 | session | brain files saved with CRLF + BOM (Windows editors) | parsed, repaired, written as LF | manual | pass |
| F02-N1 | session | pointer to a missing milestone | error stays until a human decides | test_invalid_pointer_needs_human | pass |
| F02-N2 | session | PROGRESS with an unquoted `: ` | error with line number; file not rewritten | test_bad_yaml_is_not_rewritten, test_errors_have_line_numbers | pass |
| F04-H1 | doctor | 7 kinds of corruption at once | all fixed, exit 0, no data lost (Doing items moved to Todo) | test_repairs | pass |
| F04-E1 | doctor | `--fix` twice | second run changes nothing | manual (md5) | pass |
| F04-E2 | doctor | markdown link inside a code span | untouched | test_repairs | pass |
| F04-E3 | doctor | game file deleted | restored from template | test_missing_game_file_restored | pass |
| F05-H1 | update | no changes | "already up to date", nothing written | test + manual | pass |
| F05-H2 | update | tampered core file, stale core skill, custom skill, persona, brain edit, poisoned manifest | plan only without `--yes`; with `--yes`: core restored and backed up, stale removed, everything else untouched | test_update_shields_brain_and_custom_skills + manual md5 | pass |
| F05-H3 | migrate | **genOS's own real self-hosted brain** (3 milestones, 13 decisions, 4 systems) | copied untouched, doctor exit 0 | manual | pass |
| F05-E1 | migrate | genOS brain + game profile | 70/80 files added, profile set, old folder left | test_migrate_from_genos | pass |
| F06-H1 | workforce | persona install writes `.claude/skills` + `.cursor/rules`; `--force`; HTTP error writes nothing; `axl/` sidecar root detection | — | test_install_agent (13) | pass |
| X-1 | router | `skill-router.md` == render(`skills.json`) | identical | test_router_markdown_is_generated | pass |
| X-2 | router | every routed skill installed on this machine | 0 missing | `brain.py skills --check` | pass |
| X-3 | profiles | 11 profiles: schema, a QA agent each, template per game/non-game, key skills routed, real Agency paths | — | test_profiles | pass |
| X-4 | commands | 13 `axl-*` skills, frontmatter, protocol paths exist, listed in the kernel | — | test_commands_point_at_real_files | pass |
| X-5 | discovery | Claude Code lists the vendored and `axl-*` skills | all 29 appear in the session's skill list | observed live in this session | pass |
| X-6 | kernel | always-loaded kernel stays under 250 lines | 147 | test_kernel_is_lean | pass |
| X-7 | detect | Rojo layout → roblox; phaser in package.json → web-game; blank → none | — | TestDetect | pass |

**Not automatable here (manual, with a human, in a real project):** a full `kickoff`→`batch`→`shutdown`
session driven by a model, Roblox Studio play during `batch` and `playtest` (needs an open place), and
Cursor/Codex loading the rules. The checklist for the first run is in README → Install.
