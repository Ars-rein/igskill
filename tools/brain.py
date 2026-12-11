#!/usr/bin/env python3
"""axlOS Project Brain tool: validate, repair, scaffold and report. Standard library only.

    python tools/brain.py doctor [--fix] [--json]
    python tools/brain.py status
    python tools/brain.py init --profile <id> [--force]
    python tools/brain.py detect [<project-root>]
    python tools/brain.py decision "<title>"
    python tools/brain.py milestone <id> "<title>" [--parent <id>]
    python tools/brain.py playtest "<title>" [--build <label>]
    python tools/brain.py profiles
    python tools/brain.py skills [--markdown] [--check]

Global option: --brain <dir> (default: <AXL>/brain, where <AXL> is this script's parent's parent).
Exit codes for doctor: 0 healthy, 1 errors remain, 2 warnings only.
"""

from __future__ import annotations

import argparse
import datetime as _dt
import fnmatch
import json
import os
import re
import shutil
import sys
from pathlib import Path

AXL = Path(__file__).resolve().parent.parent
VERSION = "1.0"

REQUIRED_KEYS = [
    "current_milestone", "working_on", "systems_in_scope", "blocked",
    "session_summary", "last_agent", "last_ide", "known_issues",
]
LIST_KEYS = {"working_on", "systems_in_scope", "blocked", "known_issues"}
PROGRESS_ORDER = [
    ("schema_version", "Schema of this file. Do not edit."),
    ("last_updated", "ISO date of the last SHUTDOWN (YYYY-MM-DD)."),
    ("last_agent", "Who last wrote this file (e.g. claude-code, cursor-agent, agency:roblox-systems-scripter)."),
    ("last_ide", "Host that last wrote this file (claude-code, cursor, codex, antigravity, other)."),
    ("current_milestone", "ID only. Objective and criteria live in 50_ROADMAP.md."),
    ("current_scene", "Scene, place, route or primary file in focus, if any."),
    ("current_build", "Last build/place version that was playtested or deployed, if any."),
    ("systems_in_scope", "System file names under brain/systems/ (without .md) to load on BOOT."),
    ("working_on", "Sole in-progress list. Never mirrored into the backlog."),
    ("known_issues", "Known bugs or risks."),
    ("blocked", "Blockers that need a human decision or outside input."),
    ("session_summary", "Self-contained handoff: what finished, what remains, what the next agent does first."),
]
MILESTONE_STATUSES = {"planned", "active", "done", "cancelled"}
DECISION_STATUSES = {"proposed", "accepted", "superseded", "rejected"}
BACKLOG_COLUMNS = ["Todo", "Done", "Icebox", "Rejected"]
GAME_EXTRAS = {"design": "70_DESIGN.md", "playtests": "80_PLAYTESTS.md"}


# --------------------------------------------------------------------------- io

def read(p: Path) -> str:
    return p.read_text(encoding="utf-8-sig")


def write(p: Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


# ------------------------------------------------------------- YAML (flat subset)

class YamlError(ValueError):
    def __init__(self, line: int, msg: str):
        super().__init__(f"line {line}: {msg}")
        self.line = line


def _scalar(raw: str, line: int):
    s = raw.strip()
    if s == "" or s in ("null", "~", "Null", "NULL"):
        return None
    if s in ("true", "True"):
        return True
    if s in ("false", "False"):
        return False
    if re.fullmatch(r"-?\d+", s):
        return int(s)
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        body = s[1:-1]
        if s[0] == '"':
            body = body.replace('\\"', '"').replace("\\n", "\n").replace("\\\\", "\\")
        else:
            body = body.replace("''", "'")
        return body
    if s[0] in "{&*!|>%@`":
        raise YamlError(line, f"unsupported YAML syntax in value {s!r}; quote it")
    if ": " in s or s.endswith(":") or " #" in s:
        raise YamlError(line, f"value {s!r} needs quotes (contains ': ' or ' #')")
    return s


def _flow_list(s: str, line: int) -> list:
    inner = s.strip()[1:-1].strip()
    if not inner:
        return []
    items, buf, quote = [], "", None
    for ch in inner:
        if quote:
            buf += ch
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
            buf += ch
        elif ch == ",":
            items.append(buf)
            buf = ""
        elif ch in "[]{}":
            raise YamlError(line, "nested collections are not supported")
        else:
            buf += ch
    if quote:
        raise YamlError(line, "unterminated quote in list")
    items.append(buf)
    return [_scalar(i, line) for i in items]


def _strip_comment(s: str) -> str:
    quote = None
    for i, ch in enumerate(s):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or s[i - 1].isspace()):
            return s[:i].rstrip()
    return s.rstrip()


def parse_yaml(text: str) -> dict:
    """Parse the flat YAML subset used by 20_PROGRESS.yaml. Raises YamlError."""
    data: dict = {}
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        raw = lines[i]
        n = i + 1
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue
        if raw[0].isspace():
            raise YamlError(n, "unexpected indentation (only flat top-level keys are allowed)")
        m = re.match(r"^([A-Za-z_][\w-]*):(.*)$", raw)
        if not m:
            raise YamlError(n, f"expected 'key: value', got {raw.strip()!r}")
        key, rest = m.group(1), _strip_comment(m.group(2))
        if key in data:
            raise YamlError(n, f"duplicate key {key!r}")
        if rest.strip() in ("|", "|-", ">", ">-"):
            folded = rest.strip().startswith(">")
            block, j = [], i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j][0].isspace()):
                block.append(lines[j])
                j += 1
            while block and not block[-1].strip():
                block.pop()
            indents = [len(b) - len(b.lstrip()) for b in block if b.strip()]
            cut = min(indents) if indents else 0
            body = [b[cut:] for b in block]
            data[key] = (" ".join(x.strip() for x in body) if folded else "\n".join(body)) or None
            i = j
            continue
        if rest.strip() == "":
            items, j = [], i + 1
            while j < len(lines):
                ln = lines[j]
                if not ln.strip() or ln.lstrip().startswith("#"):
                    j += 1
                    continue
                lm = re.match(r"^\s*-\s?(.*)$", ln)
                if lm and (ln[0].isspace() or ln.startswith("-")):
                    items.append(_scalar(_strip_comment(lm.group(1)), j + 1))
                    j += 1
                    continue
                break
            data[key] = items if items else None
            i = j
            continue
        val = rest.strip()
        data[key] = _flow_list(val, n) if val.startswith("[") and val.endswith("]") else _scalar(val, n)
        i += 1
    return data


def _yaml_value(v) -> str:
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    s = str(v)
    if s == "" or s.strip() != s or re.search(r"[:#\[\]{},&*!|>'\"%@`]", s) or s in (
            "null", "true", "false", "~") or re.fullmatch(r"-?\d+", s):
        return json.dumps(s, ensure_ascii=False)
    return s


def dump_progress(data: dict) -> str:
    out = [
        "# Execution RAM / cold-start handoff. AI-owned. See AGENTS.md section 1.",
        "# Execution state only: milestone definitions live in 50_ROADMAP.md.",
        "# Format: flat keys; null | true | 12 | \"text\" | [a, b] | block lists | block scalars (|).",
        "# Validate with: python <AXL>/tools/brain.py doctor",
        "",
    ]
    keys = [k for k, _ in PROGRESS_ORDER] + [k for k in data if k not in dict(PROGRESS_ORDER)]
    notes = dict(PROGRESS_ORDER)
    for k in keys:
        if k not in data and k not in REQUIRED_KEYS and k != "schema_version":
            continue
        v = data.get(k, 3 if k == "schema_version" else ([] if k in LIST_KEYS else None))
        if k in notes:
            out.append(f"# {notes[k]}")
        if isinstance(v, list):
            if not v:
                out.append(f"{k}: []")
            else:
                out.append(f"{k}:")
                out.extend(f"  - {_yaml_value(x)}" for x in v)
        elif isinstance(v, str) and "\n" in v:
            out.append(f"{k}: |")
            out.extend(("  " + ln) if ln else "" for ln in v.split("\n"))
        else:
            out.append(f"{k}: {_yaml_value(v)}")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


# --------------------------------------------------------------- markdown parts

def _section(text: str, heading: str) -> str | None:
    """Body of '## heading' (case-insensitive) up to the next '## '."""
    m = re.search(rf"^##\s+{re.escape(heading)}\s*$", text, re.M | re.I)
    if not m:
        return None
    nxt = re.search(r"^##\s+", text[m.end():], re.M)
    return text[m.end(): m.end() + nxt.start()] if nxt else text[m.end():]


def _meaningful(body: str | None) -> str | None:
    if body is None:
        return None
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    lines = [ln.strip() for ln in body.splitlines() if ln.strip() and ln.strip() != "---"]
    return "\n".join(lines) if lines else None


def project_profile(brain: Path) -> str | None:
    p = brain / "00_PROJECT.md"
    if not p.exists():
        return None
    v = _meaningful(_section(read(p), "Stack Profile"))
    if not v:
        return None
    first = v.splitlines()[0].strip("`* ").split()[0]
    return None if first == "_TBD_" else first


def vision_is_empty(brain: Path) -> bool:
    p = brain / "00_PROJECT.md"
    if not p.exists():
        return True
    v = _meaningful(_section(read(p), "Vision"))
    return v is None or v.startswith("_TBD_")


def _index_table(text: str):
    """Return (start, end, header_cells, rows) for the first table after '## Index'."""
    m = re.search(r"^##\s+Index\s*$", text, re.M)
    if not m:
        return None
    pos = m.end()
    lines = text[pos:].split("\n")
    offset = pos
    start = end = None
    rows: list[list[str]] = []
    header = None
    for ln in lines:
        ln_len = len(ln) + 1
        if ln.strip().startswith("|"):
            if start is None:
                start = offset
            cells = _split_row(ln)
            if header is None:
                header = cells
            elif not all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                rows.append(cells)
            end = offset + ln_len
        elif start is not None:
            break
        elif ln.strip().startswith("#"):
            break
        offset += ln_len
    if start is None:
        return None
    return start, min(end, len(text)), header, rows


def _split_row(line: str) -> list[str]:
    """Split a markdown table row on unescaped pipes; '\\|' inside a cell stays a literal pipe."""
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|") and not body.endswith("\\|"):
        body = body[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", body)]


def _cell(text: str) -> str:
    return str(text).replace("|", "\\|")


def _render_table(header: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("----" for _ in header) + "|"]
    out += ["| " + " | ".join(_cell(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def _replace_index(text: str, header: list[str], rows: list[list[str]]) -> str:
    t = _index_table(text)
    table = _render_table(header, rows)
    if t:
        return text[: t[0]] + table + text[t[1]:]
    m = re.search(r"^##\s+Index\s*$", text, re.M)
    if m:
        return text[: m.end()] + "\n\n" + table + text[m.end():]
    return text


def _field(body: str, name: str) -> str | None:
    m = re.search(rf"^\s*-\s*\*\*{name}:\*\*\s*`?([^`\n]*)`?\s*$", body, re.M | re.I)
    return m.group(1).strip() if m else None


def _nocomments(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def roadmap_sections(text: str) -> list[dict]:
    text = _nocomments(text)
    out = []
    heads = list(re.finditer(r"^##\s+([A-Za-z][\w.\-]*)\s+(?:—|–|-)\s+(.+?)\s*$", text, re.M))
    for k, h in enumerate(heads):
        body_end = heads[k + 1].start() if k + 1 < len(heads) else len(text)
        nxt = re.search(r"^##\s+", text[h.end():body_end], re.M)
        body = text[h.end(): h.end() + nxt.start()] if nxt else text[h.end():body_end]
        out.append({"id": h.group(1), "title": h.group(2), "status": (_field(body, "Status") or "").lower(),
                    "parent": _field(body, "Parent")})
    return out


def decision_sections(text: str) -> list[dict]:
    text = _nocomments(text)
    out = []
    heads = list(re.finditer(r"^###\s+(DEC-\d+):\s*(.+?)\s*$", text, re.M))
    for k, h in enumerate(heads):
        end = heads[k + 1].start() if k + 1 < len(heads) else len(text)
        body = text[h.end():end]
        out.append({"id": h.group(1), "title": h.group(2), "status": (_field(body, "Status") or "").lower(),
                    "date": _field(body, "Date") or ""})
    return out


def playtest_sections(text: str) -> list[dict]:
    text = _nocomments(text)
    out = []
    heads = list(re.finditer(r"^###\s+(PT-\d+):\s*(.+?)\s*$", text, re.M))
    for k, h in enumerate(heads):
        end = heads[k + 1].start() if k + 1 < len(heads) else len(text)
        body = text[h.end():end]
        out.append({"id": h.group(1), "title": h.group(2), "date": _field(body, "Date") or "",
                    "build": _field(body, "Build") or "", "verdict": _field(body, "Verdict") or ""})
    return out


def _parent_of(mid: str) -> str:
    return mid.rsplit(".", 1)[0] if "." in mid else "—"


# ------------------------------------------------------------------- doctor

class Report:
    def __init__(self):
        self.rows: dict[str, dict] = {}

    def add(self, comp: str, level: str, msg: str):
        r = self.rows.setdefault(comp, {"level": "ok", "details": []})
        rank = {"ok": 0, "fixed": 1, "warn": 2, "error": 3}
        if rank[level] > rank[r["level"]]:
            r["level"] = level
        r["details"].append(f"{level}: {msg}")

    def ok(self, comp: str, msg: str):
        r = self.rows.setdefault(comp, {"level": "ok", "details": []})
        if not r["details"]:
            r["details"].append(msg)

    def exit_code(self) -> int:
        levels = {r["level"] for r in self.rows.values()}
        return 1 if "error" in levels else 2 if "warn" in levels else 0


ICON = {"ok": "OK", "fixed": "FIXED", "warn": "WARN", "error": "ERROR"}


def _load_profile(pid: str | None) -> dict | None:
    if not pid:
        return None
    p = AXL / "profiles" / f"{pid}.json"
    if not p.exists():
        return None
    try:
        return json.loads(read(p))
    except json.JSONDecodeError:
        return None


def _system_files(brain: Path) -> dict[str, Path]:
    found = {}
    sysdir = brain / "systems"
    if not sysdir.is_dir():
        return found
    for p in list(sysdir.glob("*.md")) + list(sysdir.glob("*/*.md")):
        if p.name in ("README.md", "SYSTEM.md", "GAME_SYSTEM.md"):
            continue
        found.setdefault(p.stem, p)
    return found


_MDLINK = re.compile(r"(?<!!)\[([^\]\n]+)\]\(([^)\s]+?\.md)(#[^)\s]*)?\)")


def _wikify(text: str, here: Path, brain: Path) -> tuple[str, int]:
    """Convert markdown links that point at brain files into [[wikilinks]], outside code."""
    count = 0
    out_lines = []
    fence = False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
            out_lines.append(line)
            continue
        if fence:
            out_lines.append(line)
            continue
        parts = re.split(r"(`[^`]*`)", line)
        for idx in range(0, len(parts), 2):
            def repl(m):
                nonlocal count
                target = m.group(2)
                if "://" in target or target.startswith("mailto:"):
                    return m.group(0)
                try:
                    resolved = (here.parent / target).resolve()
                    resolved.relative_to(brain.resolve())
                except (ValueError, OSError):
                    return m.group(0)
                stem = Path(target).stem
                anchor = m.group(3) or ""
                label = m.group(1)
                count += 1
                return f"[[{stem}{anchor}]]" if label in (stem, stem + ".md") else f"[[{stem}{anchor}|{label}]]"
            parts[idx] = _MDLINK.sub(repl, parts[idx])
        out_lines.append("".join(parts))
    return "\n".join(out_lines), count


def doctor(brain: Path, fix: bool = False) -> Report:
    rep = Report()
    required = ["00_PROJECT.md", "20_PROGRESS.yaml", "30_DECISIONS.md", "40_BACKLOG.md",
                "50_ROADMAP.md", "60_AGENTS.md", "systems/README.md"]
    tpl = AXL / "templates" / "brain"
    for f in required:
        if not (brain / f).exists():
            if fix and (tpl / f).exists():
                write(brain / f, read(tpl / f))
                rep.add(f.split("/")[0], "fixed", "missing file restored from template")
            else:
                rep.add(f.split("/")[0], "error", "missing file")
    if not brain.is_dir():
        return rep

    # 00_PROJECT
    empty = vision_is_empty(brain)
    profile_id = project_profile(brain)
    profile = _load_profile(profile_id)
    if empty:
        rep.add("00_PROJECT.md", "warn", "brain uninitialized (Vision is _TBD_): Empty Brain Protocol applies")
    else:
        rep.ok("00_PROJECT.md", "vision set")
    if profile_id and not profile:
        rep.add("00_PROJECT.md", "warn", f"Stack Profile '{profile_id}' has no profiles/{profile_id}.json")
    elif profile:
        rep.ok("00_PROJECT.md", f"profile {profile_id}")

    # roadmap
    road_p = brain / "50_ROADMAP.md"
    milestones: dict[str, dict] = {}
    if road_p.exists():
        text = read(road_p)
        secs = roadmap_sections(text)
        milestones = {s["id"]: s for s in secs}
        for s in secs:
            if s["status"] not in MILESTONE_STATUSES:
                rep.add("50_ROADMAP.md", "error", f"{s['id']} has invalid status '{s['status']}'")
        t = _index_table(text)
        idx_rows = t[3] if t else []
        idx = {r[0]: r for r in idx_rows if r and r[0]}
        desync = set(idx) != set(milestones) or any(
            len(idx[k]) < 3 or idx[k][2].lower() != milestones[k]["status"] or
            (len(idx[k]) > 3 and idx[k][3] != milestones[k]["title"]) for k in idx if k in milestones)
        if desync:
            if fix:
                rows = []
                for s in secs:
                    parent = s["parent"] or (idx[s["id"]][1] if s["id"] in idx and len(idx[s["id"]]) > 1
                                             else _parent_of(s["id"]))
                    rows.append([s["id"], parent or "—", s["status"], s["title"]])
                write(road_p, _replace_index(text, ["ID", "Parent", "Status", "Title"], rows))
                rep.add("50_ROADMAP.md", "fixed", "Index rebuilt from milestone sections")
            else:
                rep.add("50_ROADMAP.md", "error",
                        f"Index out of sync (index {sorted(idx)} vs sections {sorted(milestones)} or statuses differ)")
        active = [m for m in milestones.values() if m["status"] == "active"]
        leaves = [m for m in active if not any(o["id"].startswith(m["id"] + ".") for o in active)]
        if len(leaves) > 1:
            rep.add("50_ROADMAP.md", "warn", f"more than one active leaf milestone: {[m['id'] for m in leaves]}")
        rep.ok("50_ROADMAP.md", f"{len(milestones)} milestones, {len(active)} active")

    # progress
    prog_p = brain / "20_PROGRESS.yaml"
    data = None
    if prog_p.exists():
        try:
            data = parse_yaml(read(prog_p))
        except YamlError as e:
            rep.add("20_PROGRESS.yaml", "error", f"invalid YAML subset ({e}); fix by hand, values cannot be guessed")
    if data is not None:
        changed = False
        for k in REQUIRED_KEYS:
            if k not in data:
                data[k] = [] if k in LIST_KEYS else None
                changed = True
                rep.add("20_PROGRESS.yaml", "fixed" if fix else "error", f"missing key '{k}'")
        for k in LIST_KEYS:
            v = data.get(k)
            if v is None:
                if k == "working_on":
                    continue
                data[k] = []
                changed = True
            elif not isinstance(v, list):
                data[k] = [v]
                changed = True
                rep.add("20_PROGRESS.yaml", "fixed" if fix else "error", f"'{k}' must be a list")
        sysfiles = _system_files(brain)
        scope = data.get("systems_in_scope") or []
        missing = [s for s in scope if str(s) not in sysfiles]
        if missing:
            data["systems_in_scope"] = [s for s in scope if str(s) in sysfiles]
            changed = True
            rep.add("20_PROGRESS.yaml", "fixed" if fix else "error",
                    f"systems_in_scope entries without a file: {missing}")
        cm = data.get("current_milestone")
        if cm is not None:
            cm = str(cm)
            if cm not in milestones:
                rep.add("20_PROGRESS.yaml", "error",
                        f"current_milestone '{cm}' is not in 50_ROADMAP.md (ask the human which milestone is active)")
            elif milestones[cm]["status"] != "active":
                st = milestones[cm]["status"]
                if st == "done" and data.get("working_on"):
                    data["working_on"] = []
                    changed = True
                    rep.add("20_PROGRESS.yaml", "fixed" if fix else "error",
                            f"working_on still lists items for done milestone {cm}")
                rep.add("20_PROGRESS.yaml", "error",
                        f"current_milestone '{cm}' is '{st}', not active (advance the pointer or ask the human)")
        elif not empty and milestones and data.get("session_summary"):
            rep.add("20_PROGRESS.yaml", "warn", "current_milestone is null on an initialized brain")
        if changed and fix:
            write(prog_p, dump_progress(data))
        rep.ok("20_PROGRESS.yaml", f"valid, milestone {data.get('current_milestone')}")

    # decisions
    dec_p = brain / "30_DECISIONS.md"
    if dec_p.exists():
        text = read(dec_p)
        secs = decision_sections(text)
        ids = [s["id"] for s in secs]
        if len(ids) != len(set(ids)):
            rep.add("30_DECISIONS.md", "error", "duplicate decision IDs")
        for s in secs:
            if s["status"] not in DECISION_STATUSES:
                rep.add("30_DECISIONS.md", "error", f"{s['id']} has invalid status '{s['status']}'")
        t = _index_table(text)
        idx = {r[0]: r for r in (t[3] if t else []) if r and r[0]}
        secmap = {s["id"]: s for s in secs}
        desync = set(idx) != set(secmap) or any(len(idx[k]) < 2 or idx[k][1].lower() != secmap[k]["status"]
                                                 for k in idx if k in secmap)
        if desync:
            if fix:
                rows = [[s["id"], s["status"], s["date"], s["title"]] for s in secs]
                write(dec_p, _replace_index(text, ["ID", "Status", "Date", "Title"], rows))
                rep.add("30_DECISIONS.md", "fixed", "Index rebuilt from decision sections")
            else:
                rep.add("30_DECISIONS.md", "error", "Index out of sync with decision sections")
        rep.ok("30_DECISIONS.md", f"{len(secs)} decisions")

    # backlog
    bl_p = brain / "40_BACKLOG.md"
    if bl_p.exists():
        text = read(bl_p)
        bad = list(re.finditer(r"^##\s+(Doing|In Progress|In-Progress|WIP|Active)\s*$", text, re.M | re.I))
        if bad:
            if fix:
                moved: list[str] = []
                for m in reversed(bad):
                    nxt = re.search(r"^##\s+", text[m.end():], re.M)
                    end = m.end() + nxt.start() if nxt else len(text)
                    moved = [ln for ln in text[m.end():end].splitlines() if ln.strip().startswith("-")] + moved
                    text = text[:m.start()] + text[end:]
                todo = re.search(r"^##\s+Todo\s*$", text, re.M)
                if todo and moved:
                    text = text[:todo.end()] + "\n\n" + "\n".join(moved) + text[todo.end():]
                write(bl_p, text)
                rep.add("40_BACKLOG.md", "fixed",
                        f"removed in-progress column; {len(moved)} item(s) moved to Todo (in-flight work belongs in working_on)")
            else:
                rep.add("40_BACKLOG.md", "error", "has an in-progress column; in-flight work belongs in PROGRESS.working_on")
        for col in BACKLOG_COLUMNS:
            if not re.search(rf"^##\s+{col}\s*$", text, re.M):
                rep.add("40_BACKLOG.md", "warn", f"missing column '## {col}'")
        dupes = [mid for mid in milestones if re.search(rf"^\s*-\s.*\b{re.escape(mid)}\b.*deliverable", text, re.M | re.I)]
        if dupes:
            rep.add("40_BACKLOG.md", "warn", f"possible milestone deliverables duplicated in backlog: {dupes}")
        rep.ok("40_BACKLOG.md", "no state bleed")

    # systems
    readme = brain / "systems" / "README.md"
    if readme.exists():
        text = read(readme)
        new_lines, removed = [], False
        col = None
        for ln in text.split("\n"):
            if ln.strip().startswith("|"):
                cells = ln.strip().strip("|").split("|")
                if col is None:
                    names = [c.strip().lower() for c in cells]
                    col = names.index("status") if "status" in names else -1
                if col is not None and col >= 0 and col < len(cells):
                    del cells[col]
                    ln = "|" + "|".join(cells) + "|"
                    removed = True
            else:
                col = None
            new_lines.append(ln)
        if removed:
            if fix:
                write(readme, "\n".join(new_lines))
                rep.add("systems/", "fixed", "removed Status column from systems/README.md (status lives in each system file)")
            else:
                rep.add("systems/", "error", "systems/README.md has a Status column")
        rep.ok("systems/", f"{len(_system_files(brain))} system files")

    # game extras
    if profile and profile.get("brain_extras"):
        for extra in profile["brain_extras"]:
            fname = GAME_EXTRAS.get(extra)
            if fname and not (brain / fname).exists():
                if fix and (tpl / fname).exists():
                    write(brain / fname, read(tpl / fname))
                    rep.add(fname, "fixed", "added (required by the game profile)")
                else:
                    rep.add(fname, "error", f"missing (profile {profile_id} needs it)")
    pt_p = brain / "80_PLAYTESTS.md"
    if pt_p.exists():
        text = read(pt_p)
        secs = playtest_sections(text)
        t = _index_table(text)
        idx = {r[0] for r in (t[3] if t else []) if r and r[0]}
        if idx != {s["id"] for s in secs}:
            if fix:
                rows = [[s["id"], s["date"], s["build"], s["verdict"], s["title"]] for s in secs]
                write(pt_p, _replace_index(text, ["ID", "Date", "Build", "Verdict", "Title"], rows))
                rep.add("80_PLAYTESTS.md", "fixed", "Index rebuilt from playtest sections")
            else:
                rep.add("80_PLAYTESTS.md", "error", "Index out of sync with playtest sections")
        rep.ok("80_PLAYTESTS.md", f"{len(secs)} playtests")

    # links
    total = 0
    for p in sorted(brain.rglob("*.md")):
        text = read(p)
        new, n = _wikify(text, p, brain)
        if n:
            total += n
            if fix:
                write(p, new)
    if total:
        rep.add("links", "fixed" if fix else "error", f"{total} markdown link(s) into brain/ (must be [[wikilinks]])")
    else:
        rep.ok("links", "all internal links are wikilinks")
    return rep


def print_report(rep: Report, as_json: bool):
    if as_json:
        print(json.dumps(rep.rows, indent=2))
        return
    print("| Component | Status | Details |")
    print("|:---|:---:|:---|")
    for comp, r in rep.rows.items():
        details = "; ".join(r["details"]).replace("|", "/")
        print(f"| `{comp}` | {ICON[r['level']]} | {details} |")


# -------------------------------------------------------------------- status

def status(brain: Path) -> int:
    if vision_is_empty(brain):
        print("Brain is uninitialized (Vision is _TBD_). Run `setup` or give the project's intent.")
    try:
        data = parse_yaml(read(brain / "20_PROGRESS.yaml"))
    except (OSError, YamlError) as e:
        print(f"Cannot read 20_PROGRESS.yaml: {e}. Run `doctor`.")
        return 1
    secs = {}
    road = brain / "50_ROADMAP.md"
    if road.exists():
        secs = {s["id"]: s for s in roadmap_sections(read(road))}
    cm = data.get("current_milestone")
    m = secs.get(str(cm)) if cm is not None else None
    print(f"{'profile:':<18}{project_profile(brain) or '_TBD_'}")
    print(f"{'milestone:':<18}{cm or 'none'}" + (f" — {m['title']} ({m['status']})" if m else ""))
    for k in ("working_on", "blocked", "known_issues", "systems_in_scope"):
        v = data.get(k) or []
        print(f"{k + ':':<18}{', '.join(map(str, v)) if v else '—'}")
    if data.get("current_build"):
        print(f"{'build:':<18}{data['current_build']}")
    print(f"{'last session:':<18}{data.get('last_agent') or '?'} on {data.get('last_ide') or '?'} ({data.get('last_updated') or '?'})")
    print(f"{'summary:':<18}{data.get('session_summary') or '—'}")
    return 0


# ---------------------------------------------------------------------- init

def list_profiles() -> list[dict]:
    out = []
    for p in sorted((AXL / "profiles").glob("*.json")):
        try:
            out.append(json.loads(read(p)))
        except json.JSONDecodeError as e:
            print(f"warning: {p.name}: {e}", file=sys.stderr)
    return out


def set_profile(brain: Path, pid: str):
    p = brain / "00_PROJECT.md"
    text = read(p)
    if re.search(r"^##\s+Stack Profile\s*$", text, re.M):
        text = re.sub(r"(^##\s+Stack Profile\s*$)(.*?)(?=^##\s|\Z)",
                      lambda m: f"{m.group(1)}\n\n{pid}\n\n", text, count=1, flags=re.M | re.S)
    else:
        text = text.rstrip() + f"\n\n## Stack Profile\n\n{pid}\n"
    write(p, text)


def init(brain: Path, profile_id: str, force: bool = False) -> int:
    profile = _load_profile(profile_id)
    if not profile:
        print(f"Unknown profile '{profile_id}'. Available: {', '.join(p['id'] for p in list_profiles())}")
        return 1
    if brain.exists() and not vision_is_empty(brain) and not force:
        print(f"{brain} already holds an initialized brain. Use --force to reset it (this destroys project state).")
        return 1
    tpl = AXL / "templates" / "brain"
    extras = set(profile.get("brain_extras") or [])
    game = bool(extras)
    for src in tpl.rglob("*"):
        if src.is_dir():
            continue
        rel = src.relative_to(tpl)
        if rel.name == "70_DESIGN.md" and "design" not in extras:
            continue
        if rel.name == "80_PLAYTESTS.md" and "playtests" not in extras:
            continue
        if rel.name == "GAME_SYSTEM.md" and not game:
            continue
        write(brain / rel, read(src))
    set_profile(brain, profile_id)
    print(f"Brain initialized at {brain} with profile '{profile_id}'.")
    print("Next: fill 00_PROJECT.md with the human, then approve starter systems and the first milestone (see `setup`).")
    return 0


# -------------------------------------------------------------------- detect

def _marker_hit(root: Path, marker: str) -> bool:
    if ":" in marker and not re.match(r"^[A-Za-z]:[\\/]", marker):
        fname, needle = marker.split(":", 1)
        for p in [root / fname] + list(root.glob(f"*/{fname}"))[:5]:
            if p.is_file():
                try:
                    if needle.lower() in read(p).lower():
                        return True
                except (OSError, UnicodeDecodeError):
                    pass
        return False
    if any(ch in marker for ch in "*?["):
        skip = {"node_modules", ".git", "axl", "genOS", "vendor", "build", "dist", "Library"}
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in skip and not d.startswith(".")]
            depth = Path(dirpath).relative_to(root).parts
            if len(depth) > 3:
                dirnames[:] = []
            if any(fnmatch.fnmatch(n, marker) for n in filenames + dirnames):
                return True
        return False
    return (root / marker.rstrip("/")).exists()


def detect(root: Path) -> list[tuple[str, int, list[str]]]:
    scores = []
    for prof in list_profiles():
        hits = [m for m in prof.get("detect", []) if _marker_hit(root, m)]
        if hits:
            scores.append((prof["id"], len(hits) * prof.get("detect_weight", 1), hits))
    return sorted(scores, key=lambda x: -x[1])


# ------------------------------------------------------------------ appenders

def _today() -> str:
    return _dt.date.today().isoformat()


def add_decision(brain: Path, title: str) -> int:
    p = brain / "30_DECISIONS.md"
    text = read(p)
    nums = [int(s["id"][4:]) for s in decision_sections(text)]
    did = f"DEC-{(max(nums) + 1 if nums else 1):03d}"
    entry = (f"\n### {did}: {title}\n- **Status:** proposed\n- **Date:** {_today()}\n"
             f"- **Reason:** _TBD_\n- **Impact:** _TBD_\n- **Supersedes:** none\n")
    marker = re.search(r"^##\s+Decisions\s*$.*?$", text, re.M)
    if marker:
        cut = text.find("\n", marker.end())
        cut = len(text) if cut < 0 else cut + 1
        tail = text[cut:]
        com = re.match(r"\s*<!--.*?-->\s*\n?", tail, re.S)
        if com:
            cut += com.end()
        text = text[:cut] + entry + text[cut:]
    else:
        text = text.rstrip() + "\n" + entry
    write(p, text)
    doctor_fix_quiet(brain)
    print(did)
    return 0


def add_milestone(brain: Path, mid: str, title: str, parent: str | None) -> int:
    p = brain / "50_ROADMAP.md"
    text = read(p)
    if any(s["id"] == mid for s in roadmap_sections(text)):
        print(f"{mid} already exists")
        return 1
    entry = (f"\n## {mid} — {title}\n\n- **Status:** planned\n"
             + (f"- **Parent:** {parent}\n" if parent else "")
             + "- **Objective:** _TBD_\n- **Deliverables:** _TBD_\n- **Completion criteria:** _TBD_\n"
               "- **Dependencies:** none\n- **Systems:** _TBD_\n\n---\n")
    write(p, text.rstrip() + "\n" + entry)
    doctor_fix_quiet(brain)
    print(mid)
    return 0


def add_playtest(brain: Path, title: str, build: str | None) -> int:
    p = brain / "80_PLAYTESTS.md"
    if not p.exists():
        print("80_PLAYTESTS.md does not exist (not a game profile?). Run `doctor --fix` after setting a game profile.")
        return 1
    text = read(p)
    nums = [int(s["id"][3:]) for s in playtest_sections(text)]
    pid = f"PT-{(max(nums) + 1 if nums else 1):03d}"
    entry = (f"\n### {pid}: {title}\n- **Date:** {_today()}\n- **Build:** {build or '_TBD_'}\n"
             f"- **Verdict:** pending\n- **Goal:** _TBD_\n- **Setup:** _TBD_ (testers, devices, how it was run)\n"
             f"- **Observations:**\n  - _record only what was actually seen_\n- **Metrics:** none recorded\n"
             f"- **Findings → work:** _TBD_ (TASK-/DEC- links)\n")
    write(p, text.rstrip() + "\n" + entry)
    doctor_fix_quiet(brain)
    print(pid)
    return 0


def doctor_fix_quiet(brain: Path):
    doctor(brain, fix=True)


# --------------------------------------------------------------------- skills

def load_router() -> dict:
    return json.loads(read(AXL / "kernel" / "skills.json"))


def skill_kind(name: str) -> str:
    if name.startswith("rbx-"):
        return "studio"
    if ":" in name:
        return "plugin"
    return "skill"


def installed_skills() -> set[str]:
    roots = [Path.home() / ".claude" / "skills", AXL / ".claude" / "skills", AXL.parent / ".claude" / "skills"]
    found = set()
    for r in roots:
        if r.is_dir():
            found |= {p.parent.name for p in r.glob("*/SKILL.md")}
    plugins = Path.home() / ".claude" / "plugins"
    if plugins.is_dir():
        for sk in plugins.rglob("skills/*/SKILL.md"):
            parts = sk.parts
            try:
                i = parts.index("skills")
                found.add(f"{parts[i - 1]}:{sk.parent.name}")
                found.add(sk.parent.name)
            except ValueError:
                pass
    return found


def render_router(check: bool = False) -> str:
    data = load_router()
    have = installed_skills() if check else set()

    def fmt(name: str) -> str:
        if not check:
            return f"`{name}`"
        kind = skill_kind(name)
        if kind == "studio" or name in data.get("builtin", []):
            return f"`{name}`"
        base = name.split(":")[-1]
        ok = name in have or base in have
        return f"`{name}`" + ("" if ok else " (missing)")

    out = [
        "# Skill Router",
        "",
        "<!-- GENERATED from kernel/skills.json by `python tools/brain.py skills --markdown`. Edit the JSON, not this file. -->",
        "",
        data["preamble"],
        "",
        "Legend: `name` = a skill (invoke with the Skill tool or `/name`); `rbx-*` = a Roblox Studio MCP skill "
        "(load with `get_roblox_skill`); **Agents** = subagent types or Agency Agents personas; "
        "**MCP / tools** = the tools that verify the work.",
        "",
    ]
    for dom in data["domains"]:
        out += [f"## {dom['title']}", "", dom.get("note", ""), "",
                "| Task | Skills | Agents | MCP / tools |", "|---|---|---|---|"]
        for r in dom["routes"]:
            out.append("| {} | {} | {} | {} |".format(
                r["task"],
                ", ".join(fmt(s) for s in r.get("skills", [])) or "—",
                ", ".join(r.get("agents", [])) or "—",
                ", ".join(r.get("mcp", [])) or "—"))
        out.append("")
    out += ["## Rules", ""] + [f"- {x}" for x in data["rules"]]
    return "\n".join(ln for ln in out).replace("\n\n\n", "\n\n").rstrip() + "\n"


# ----------------------------------------------------------------------- main

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="brain.py", description="axlOS Project Brain tool")
    ap.add_argument("--brain", type=Path, default=None, help="brain directory (default <AXL>/brain)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("doctor")
    d.add_argument("--fix", action="store_true")
    d.add_argument("--json", action="store_true")
    sub.add_parser("status")
    i = sub.add_parser("init")
    i.add_argument("--profile", required=True)
    i.add_argument("--force", action="store_true")
    de = sub.add_parser("detect")
    de.add_argument("root", nargs="?", type=Path, default=None)
    dc = sub.add_parser("decision")
    dc.add_argument("title")
    ms = sub.add_parser("milestone")
    ms.add_argument("id")
    ms.add_argument("title")
    ms.add_argument("--parent")
    pt = sub.add_parser("playtest")
    pt.add_argument("title")
    pt.add_argument("--build")
    sub.add_parser("profiles")
    sk = sub.add_parser("skills")
    sk.add_argument("--markdown", action="store_true")
    sk.add_argument("--check", action="store_true")
    sub.add_parser("version")
    a = ap.parse_args(argv)
    brain = (a.brain or AXL / "brain").resolve()

    if a.cmd == "doctor":
        rep = doctor(brain, fix=a.fix)
        if a.fix:
            final = doctor(brain, fix=False)
            for comp, r in rep.rows.items():
                if r["level"] == "fixed" and final.rows.get(comp, {}).get("level") in (None, "ok"):
                    final.rows[comp] = r
            rep = final
        print_report(rep, a.json)
        return rep.exit_code()
    if a.cmd == "status":
        return status(brain)
    if a.cmd == "init":
        return init(brain, a.profile, a.force)
    if a.cmd == "detect":
        root = (a.root or (AXL.parent if (AXL.parent / ".claude").exists() or AXL.name == "axl" else Path.cwd())).resolve()
        res = detect(root)
        if not res:
            print("No profile markers found. Blank project: pick a profile with the human (`brain.py profiles`).")
        for pid, score, hits in res:
            print(f"{pid:<18} score {score}  ({', '.join(hits)})")
        return 0
    if a.cmd == "decision":
        return add_decision(brain, a.title)
    if a.cmd == "milestone":
        return add_milestone(brain, a.id, a.title, a.parent)
    if a.cmd == "playtest":
        return add_playtest(brain, a.title, a.build)
    if a.cmd == "profiles":
        for p in list_profiles():
            print(f"{p['id']:<18} {p['name']} — {p['description']}")
        return 0
    if a.cmd == "skills":
        text = render_router(check=a.check)
        if a.markdown or a.check:
            sys.stdout.write(text)
        else:
            data = load_router()
            for dom in data["domains"]:
                print(f"\n{dom['title']}")
                for r in dom["routes"]:
                    print(f"  - {r['task']}: {', '.join(r.get('skills', [])) or '—'}")
        return 0
    if a.cmd == "version":
        print(f"axlOS {VERSION}")
        return 0
    return 1


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
