# Bugs: axlOS

| ID | Sev | Title | Status |
|---|---|---|---|
| BUG-001 | S2 | A `\|` in a milestone or decision title broke the Index table: doctor reported a desync it could never repair | fixed |
| BUG-002 | S3 | `skills --markdown` printed an extra trailing newline, so the generated router never matched (drift test failed) | fixed |
| BUG-003 | S4 | `status` labels misaligned for long key names | fixed |

### BUG-001
- **Steps:** `brain.py milestone M1 "Slice | fish → sell"` → `brain.py doctor`
- **Expected:** exit 0
- **Actual:** `50_ROADMAP.md ERROR Index out of sync`, and `--fix` rewrote the same broken row every time
- **Evidence:** e2e run in the scratchpad (`my game proj`), Index row `| M1 | — | planned | Vertical slice 🎣 | fishing → sell |` (5 cells)
- **Fix:** cells are escaped as `\|` on write, and rows split only on unescaped pipes on read (`_split_row`, `_cell`). Test first: `test_pipe_and_emoji_in_titles`

### BUG-002
- **Steps:** `brain.py skills --markdown > kernel/skill-router.md` → run the tests
- **Actual:** the files differed by one trailing `\n`
- **Fix:** write with `sys.stdout.write` instead of `print`. Covered by `test_router_markdown_is_generated`

### BUG-003
- **Fix:** labels padded to 18 columns.

## To check (not reproduced)
- Doctor's repairs write LF line endings. A Windows user whose git has `core.autocrlf=false` sees CRLF→LF diffs on files doctor repaired. This is deliberate (one line-ending style), but worth a note if it bothers anyone.
