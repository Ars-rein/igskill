#!/usr/bin/env python3
"""Install or update axlOS in a project. Standard library only.

    python tools/install.py <project> [--profile roblox] [--sidecar axl] [--dry-run]
    python tools/install.py <project> --update [--yes]          # plan first; --yes applies
    python tools/install.py <project> --from-genos <genOS-dir>  # migrate a genOS brain

Layout it creates in <project>:
    <sidecar>/            AGENTS.md, kernel/, profiles/, templates/, tools/, brain/, notices
    .claude/skills/       axl-* commands + vendored skills (Claude Code auto-discovers them)
    .cursor/rules/        axl.mdc + vendored rules
    CLAUDE.md             gains "@<sidecar>/AGENTS.md"
    AGENTS.md             gains a pointer line (Codex / Antigravity)

The brain (<sidecar>/brain/) is created once and never touched again by this script.
Skills or rules that axlOS didn't install (your own, Agency Agents personas) are never touched.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SRC / "tools"))
import brain as brainlib  # noqa: E402

MANIFEST = ".axl-manifest.json"
SIDECAR_ITEMS = ["AGENTS.md", "README.md", "LICENSE", "THIRD_PARTY_NOTICES.md", "kernel", "profiles", "templates", "tools"]
SKIP_NAMES = {"__pycache__", ".pytest_cache", ".DS_Store"}
ROOT_GITIGNORE = [".superpowers/", ".worktrees/", "graphify-out/", ".claude/settings.local.json", "*.tmp"]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _walk(p: Path):
    if p.is_file():
        yield p
        return
    for f in sorted(p.rglob("*")):
        if f.is_file() and not any(part in SKIP_NAMES for part in f.parts) and f.suffix != ".pyc":
            yield f


def source_files(sidecar: str) -> dict[str, Path]:
    """Map target-relative path -> source file for every file axlOS owns."""
    out: dict[str, Path] = {}
    for item in SIDECAR_ITEMS:
        src = SRC / item
        if not src.exists():
            continue
        for f in _walk(src):
            out[f"{sidecar}/{f.relative_to(SRC).as_posix()}"] = f
    for f in _walk(SRC / ".claude" / "skills"):
        out[f.relative_to(SRC).as_posix()] = f
    for f in _walk(SRC / ".cursor" / "rules"):
        out[f.relative_to(SRC).as_posix()] = f
    return out


def _shielded(rel: str, sidecar: str) -> bool:
    return rel == f"{sidecar}/brain" or rel.startswith(f"{sidecar}/brain/")


def plan(target: Path, sidecar: str) -> dict:
    files = source_files(sidecar)
    man_p = target / sidecar / MANIFEST
    old = json.loads(man_p.read_text(encoding="utf-8")) if man_p.exists() else {"files": {}}
    add, update, same, local_edit = [], [], [], []
    for rel, src in files.items():
        if _shielded(rel, sidecar):
            continue
        dst = target / rel
        if not dst.exists():
            add.append(rel)
        elif sha(dst) == sha(src):
            same.append(rel)
        else:
            update.append(rel)
            if rel in old["files"] and old["files"][rel] != sha(dst):
                local_edit.append(rel)
    remove = [rel for rel in old["files"] if rel not in files and (target / rel).exists()
              and not _shielded(rel, sidecar)]
    return {"add": add, "update": update, "same": same, "remove": remove, "local_edit": local_edit,
            "files": files, "old_version": old.get("version")}


def _ensure_line_file(path: Path, marker: str, block: str, dry: bool, log: list[str]):
    if path.exists():
        text = path.read_text(encoding="utf-8-sig")
        if marker in text:
            return
        log.append(f"append  {path.name} ({marker})")
        if not dry:
            with open(path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write(("\n" if not text.endswith("\n") else "") + "\n" + block)
    else:
        log.append(f"create  {path.name}")
        if not dry:
            path.write_text(block, encoding="utf-8", newline="\n")


def wire_root(target: Path, sidecar: str, dry: bool, log: list[str]):
    _ensure_line_file(
        target / "CLAUDE.md", f"@{sidecar}/AGENTS.md",
        f"# axlOS\n\n@{sidecar}/AGENTS.md\n\nUse `/axl-status` and `/axl-doctor` (not `/status`, `/doctor`: those are Claude Code built-ins).\n",
        dry, log)
    _ensure_line_file(
        target / "AGENTS.md", f"{sidecar}/AGENTS.md",
        f"# Agent instructions\n\nRead and follow `{sidecar}/AGENTS.md` (axlOS kernel) before any other project file.\n",
        dry, log)
    gi = target / ".gitignore"
    existing = gi.read_text(encoding="utf-8-sig").splitlines() if gi.exists() else []
    missing = [x for x in ROOT_GITIGNORE if x not in existing]
    if missing:
        log.append(f"gitignore +{', '.join(missing)}")
        if not dry:
            with open(gi, "a", encoding="utf-8", newline="\n") as fh:
                prefix = "\n" if existing and existing[-1].strip() else ""
                fh.write(prefix + "# axlOS: ephemeral agent scratch\n" + "\n".join(missing) + "\n")


def copy_files(target: Path, rels: list[str], files: dict[str, Path], dry: bool):
    for rel in rels:
        assert not rel.startswith(".."), rel
        if dry:
            continue
        dst = target / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(files[rel], dst)


def write_manifest(target: Path, sidecar: str, files: dict[str, Path]):
    man = {"version": brainlib.VERSION, "sidecar": sidecar, "installed": time.strftime("%Y-%m-%d"),
           "files": {rel: sha(src) for rel, src in files.items()}}
    (target / sidecar / MANIFEST).write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8", newline="\n")


def init_brain(target: Path, sidecar: str, profile: str | None, genos: Path | None, dry: bool, log: list[str]) -> int:
    bdir = target / sidecar / "brain"
    if bdir.exists():
        log.append(f"keep    {sidecar}/brain/ (exists; never modified by the installer)")
        return 0
    if genos:
        gb = genos / "brain"
        if not (gb / "00_PROJECT.md").exists():
            print(f"error: {gb} is not a genOS brain (no 00_PROJECT.md)", file=sys.stderr)
            return 1
        log.append(f"migrate {gb} -> {sidecar}/brain/ (copied untouched)")
        if not dry:
            shutil.copytree(gb, bdir)
            for tpl in ("GAME_SYSTEM.md",):
                if not (bdir / "systems" / tpl).exists() and profile_is_game(profile):
                    shutil.copyfile(SRC / "templates" / "brain" / "systems" / tpl, bdir / "systems" / tpl)
            if profile:
                brainlib.set_profile(bdir, profile)
        return 0
    if profile:
        log.append(f"init    {sidecar}/brain/ (profile {profile})")
        if not dry:
            return brainlib.init(bdir, profile)
        return 0
    log.append(f"init    {sidecar}/brain/ (blank; `setup` picks the profile)")
    if not dry:
        for f in _walk(SRC / "templates" / "brain"):
            rel = f.relative_to(SRC / "templates" / "brain")
            if rel.name in ("70_DESIGN.md", "80_PLAYTESTS.md", "GAME_SYSTEM.md"):
                continue
            (bdir / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(f, bdir / rel)
    return 0


def profile_is_game(pid: str | None) -> bool:
    p = brainlib._load_profile(pid)
    return bool(p and p.get("brain_extras"))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="install.py", description="Install or update axlOS in a project")
    ap.add_argument("target", type=Path)
    ap.add_argument("--profile", help="profile id for a new brain (see `brain.py profiles`)")
    ap.add_argument("--sidecar", default="axl", help="folder for the framework inside the project (default: axl)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--update", action="store_true", help="update an existing install (prints a plan unless --yes)")
    ap.add_argument("--yes", action="store_true", help="apply the update plan")
    ap.add_argument("--from-genos", type=Path, help="migrate the brain from a genOS folder")
    a = ap.parse_args(argv)

    target = a.target.resolve()
    sc = a.sidecar.strip("/\\")
    if target == SRC or SRC in target.parents and target.name == sc:
        print("error: target is the axlOS source repo itself", file=sys.stderr)
        return 1
    if a.profile and not brainlib._load_profile(a.profile):
        print(f"error: unknown profile '{a.profile}'", file=sys.stderr)
        return 1
    installed = (target / sc / "AGENTS.md").exists()
    if installed and not a.update:
        print(f"axlOS is already installed in {target / sc}. Use --update.")
        return 1
    if a.update and not installed:
        print(f"No axlOS install found in {target / sc}. Run without --update first.")
        return 1

    p = plan(target, sc)
    log: list[str] = []

    if a.update:
        print(f"axlOS update plan for {target}  ({p['old_version'] or 'unknown'} -> {brainlib.VERSION})")
        if not (p["add"] or p["update"] or p["remove"]):
            print(f"axlOS is already up to date ({brainlib.VERSION}). No changes made.")
            return 0
        for k in ("add", "update", "remove"):
            for rel in p[k]:
                note = "  (local edits: backed up first)" if rel in p["local_edit"] else ""
                print(f"  {k:<7}{rel}{note}")
        print(f"  shield  {sc}/brain/**, skills/rules not installed by axlOS, .obsidian/, your source code")
        if not a.yes:
            print("\nNothing written. Re-run with --yes to apply.")
            return 0
        stamp = time.strftime("%Y%m%d-%H%M%S")
        for rel in p["local_edit"] + p["remove"]:
            src = target / rel
            if src.exists():
                bak = target / sc / ".axl-backup" / stamp / rel
                bak.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(src, bak)
        copy_files(target, p["add"] + p["update"], p["files"], False)
        for rel in p["remove"]:
            (target / rel).unlink()
        wire_root(target, sc, False, log)
        write_manifest(target, sc, p["files"])
        for line in log:
            print("  " + line)
        print(f"Updated. Now run: python {sc}/tools/brain.py doctor --fix")
        return 0

    dry = a.dry_run
    print(f"Installing axlOS {brainlib.VERSION} into {target}" + ("  (dry run)" if dry else ""))
    if not dry:
        target.mkdir(parents=True, exist_ok=True)
    copy_files(target, p["add"] + p["update"], p["files"], dry)
    log.append(f"copy    {len(p['add']) + len(p['update'])} framework files")
    rc = init_brain(target, sc, a.profile, a.from_genos.resolve() if a.from_genos else None, dry, log)
    if rc:
        return rc
    wire_root(target, sc, dry, log)
    if not dry:
        write_manifest(target, sc, p["files"])
        bdir = target / sc / "brain"
        if a.from_genos:
            brainlib.doctor(bdir, fix=True)
    for line in log:
        print("  " + line)
    if a.from_genos:
        print(f"genOS brain migrated. Check it, then delete the old genOS folder yourself: {a.from_genos}")
    print("\nNext: open the project in Claude Code (or Cursor/Codex) and type `setup`" +
          (" (brain already has a profile)." if a.profile else " to pick a profile and fill the brain."))
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
