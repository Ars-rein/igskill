import contextlib
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
REPO = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import brain  # noqa: E402
import install  # noqa: E402


def run(argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = install.main(argv)
    return rc, buf.getvalue()


class TestInstall(unittest.TestCase):
    def test_fresh_install_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp) / "game"
            rc, out = run([str(t), "--profile", "roblox"])
            self.assertEqual(rc, 0, out)
            for rel in ["axl/AGENTS.md", "axl/kernel/protocols/kickoff.md", "axl/tools/brain.py",
                        "axl/profiles/roblox.json", "axl/brain/70_DESIGN.md", "axl/.axl-manifest.json",
                        ".claude/skills/axl-kickoff/SKILL.md", ".claude/skills/brainstorming/SKILL.md",
                        ".cursor/rules/axl.mdc"]:
                self.assertTrue((t / rel).exists(), rel)
            self.assertIn("@axl/AGENTS.md", (t / "CLAUDE.md").read_text(encoding="utf-8"))
            self.assertIn("axl/AGENTS.md", (t / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertIn(".superpowers/", (t / ".gitignore").read_text(encoding="utf-8"))
            self.assertFalse((t / "axl/replica").exists(), "replica/ is axlOS's own recon, not shipped")
            self.assertEqual(brain.project_profile(t / "axl/brain"), "roblox")
            self.assertEqual(brain.doctor(t / "axl/brain").exit_code(), 2)
            self.assertEqual(run([str(t)])[0], 1)  # second install refuses

    def test_existing_claude_md_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "CLAUDE.md").write_text("# Mine\n\nKeep tabs.\n", encoding="utf-8")
            run([str(t)])
            text = (t / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("# Mine\n\nKeep tabs.\n"))
            self.assertEqual(text.count("@axl/AGENTS.md"), 1)
            self.assertFalse((t / "axl/brain/70_DESIGN.md").exists())  # no profile: no game files

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp) / "p"
            rc, out = run([str(t), "--dry-run"])
            self.assertEqual(rc, 0)
            self.assertFalse(t.exists())

    def test_update_shields_brain_and_custom_skills(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            run([str(t), "--profile", "web-game"])
            self.assertIn("already up to date", run([str(t), "--update"])[1])

            brain_file = t / "axl/brain/00_PROJECT.md"
            brain_file.write_text("# my precious intent\n", encoding="utf-8")
            custom = t / ".claude/skills/my-own-skill/SKILL.md"
            custom.parent.mkdir(parents=True)
            custom.write_text("mine", encoding="utf-8")
            persona = t / ".cursor/rules/unity-architect.mdc"
            persona.write_text("persona", encoding="utf-8")
            core = t / "axl/kernel/protocols/ship.md"
            core.write_text("tampered", encoding="utf-8")
            stale = t / ".claude/skills/axl-old/SKILL.md"
            stale.parent.mkdir(parents=True)
            stale.write_text("old", encoding="utf-8")
            man_p = t / "axl/.axl-manifest.json"
            man = json.loads(man_p.read_text(encoding="utf-8"))
            man["files"][".claude/skills/axl-old/SKILL.md"] = install.sha(stale)
            man["files"]["axl/brain/00_PROJECT.md"] = "x"  # even a poisoned manifest can't target the brain
            man_p.write_text(json.dumps(man), encoding="utf-8")

            rc, out = run([str(t), "--update"])
            self.assertEqual(rc, 0)
            self.assertIn("update axl/kernel/protocols/ship.md", out.replace("  ", " "))
            self.assertIn("Nothing written", out)
            self.assertEqual(core.read_text(encoding="utf-8"), "tampered")

            rc, out = run([str(t), "--update", "--yes"])
            self.assertEqual(rc, 0, out)
            self.assertEqual(core.read_bytes(), (REPO / "kernel/protocols/ship.md").read_bytes())
            self.assertFalse(stale.exists())
            self.assertEqual(brain_file.read_text(encoding="utf-8"), "# my precious intent\n")
            self.assertEqual(custom.read_text(encoding="utf-8"), "mine")
            self.assertEqual(persona.read_text(encoding="utf-8"), "persona")
            self.assertTrue(any((t / "axl/.axl-backup").rglob("ship.md")), "local edit backed up")

    def test_migrate_from_genos(self):
        with tempfile.TemporaryDirectory() as tmp:
            g = Path(tmp) / "proj/genOS"
            shutil.copytree(REPO / "templates/brain", g / "brain")
            (g / "brain/70_DESIGN.md").unlink()
            (g / "brain/80_PLAYTESTS.md").unlink()
            p = g / "brain/00_PROJECT.md"
            p.write_text(p.read_text(encoding="utf-8").replace("## Vision\n\n_TBD_", "## Vision\n\nOld genOS game"),
                         encoding="utf-8")
            rc, out = run([str(Path(tmp) / "proj"), "--from-genos", str(g), "--profile", "gamedev"])
            self.assertEqual(rc, 0, out)
            nb = Path(tmp) / "proj/axl/brain"
            self.assertIn("Old genOS game", (nb / "00_PROJECT.md").read_text(encoding="utf-8"))
            self.assertEqual(brain.project_profile(nb), "gamedev")
            self.assertTrue((nb / "70_DESIGN.md").exists(), "doctor adds game files for game profiles")
            self.assertTrue((g / "brain/00_PROJECT.md").exists(), "old genOS folder is left for the human")

    def test_rejects_unknown_profile_and_source_repo(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run([tmp, "--profile", "nope"])[0], 1)
        self.assertEqual(run([str(REPO)])[0], 1)


if __name__ == "__main__":
    unittest.main()
