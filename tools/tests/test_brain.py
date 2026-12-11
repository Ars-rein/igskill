import contextlib
import io
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
REPO = TOOLS.parent
sys.path.insert(0, str(TOOLS))

import brain  # noqa: E402


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = fn(*a, **k)
    return rc, buf.getvalue()


def new_brain(tmp: str, profile: str = "roblox") -> Path:
    b = Path(tmp) / "brain"
    rc, _ = quiet(brain.init, b, profile)
    assert rc == 0
    return b


def fill_vision(b: Path):
    p = b / "00_PROJECT.md"
    t = p.read_text(encoding="utf-8").replace("## Vision\n\n_TBD_", "## Vision\n\nA cozy fishing simulator.", 1)
    p.write_text(t, encoding="utf-8")


class TestYaml(unittest.TestCase):
    def test_subset(self):
        d = brain.parse_yaml(
            "a: null\nb: 3\nc: true\nd: \"x: y\"\ne: [A, 'b c', 2]\nf:\n  - one\n  - \"two: 2\"\n"
            "g: |\n  line 1\n  line 2\nh: []\ni: plain text here # comment\n")
        self.assertIsNone(d["a"])
        self.assertEqual(d["b"], 3)
        self.assertIs(d["c"], True)
        self.assertEqual(d["d"], "x: y")
        self.assertEqual(d["e"], ["A", "b c", 2])
        self.assertEqual(d["f"], ["one", "two: 2"])
        self.assertEqual(d["g"], "line 1\nline 2")
        self.assertEqual(d["h"], [])
        self.assertEqual(d["i"], "plain text here")

    def test_errors_have_line_numbers(self):
        for bad, line in [("a: 1\nb: x: y\n", 2), ("a:\n  b: 1\n", 2), ("a: 1\na: 2\n", 2), ("a: {x: 1}\n", 1)]:
            with self.assertRaises(brain.YamlError) as cm:
                brain.parse_yaml(bad)
            self.assertEqual(cm.exception.line, line, bad)

    def test_roundtrip(self):
        data = {"schema_version": 3, "current_milestone": "M1.2", "working_on": ["Fix: shop", "UI #2"],
                "systems_in_scope": [], "blocked": [], "known_issues": ["a [b]"],
                "session_summary": "Done X.\nNext: Y.", "last_agent": "claude-code", "last_ide": "claude-code"}
        back = brain.parse_yaml(brain.dump_progress(data))
        for k, v in data.items():
            self.assertEqual(back[k], v, k)

    def test_template_parses(self):
        d = brain.parse_yaml((REPO / "templates/brain/20_PROGRESS.yaml").read_text(encoding="utf-8"))
        for k in brain.REQUIRED_KEYS:
            self.assertIn(k, d)


class TestDoctor(unittest.TestCase):
    def test_fresh_game_brain_is_clean_but_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp, "roblox")
            self.assertTrue((b / "70_DESIGN.md").exists())
            self.assertTrue((b / "systems/GAME_SYSTEM.md").exists())
            self.assertEqual(brain.project_profile(b), "roblox")
            rep = brain.doctor(b)
            self.assertEqual(rep.exit_code(), 2)  # warning: empty brain
            self.assertEqual(rep.rows["00_PROJECT.md"]["level"], "warn")
            self.assertFalse(any(r["level"] == "error" for r in rep.rows.values()), rep.rows)

    def test_web_brain_has_no_game_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp, "web-fullstack")
            self.assertFalse((b / "70_DESIGN.md").exists())
            self.assertFalse((b / "systems/GAME_SYSTEM.md").exists())

    def test_init_refuses_initialized_brain(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp)
            fill_vision(b)
            rc, _ = quiet(brain.init, b, "roblox")
            self.assertEqual(rc, 1)

    def test_repairs(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp, "roblox")
            fill_vision(b)
            quiet(brain.add_milestone, b, "M1", "Core loop", None)
            road = b / "50_ROADMAP.md"
            road.write_text(road.read_text(encoding="utf-8").replace("- **Status:** planned", "- **Status:** active"),
                            encoding="utf-8")
            (b / "systems/Economy.md").write_text("# Economy\n\nSee [roadmap](../50_ROADMAP.md) and `[x](a.md)`.\n",
                                                  encoding="utf-8")
            (b / "20_PROGRESS.yaml").write_text(
                "current_milestone: M1\nworking_on: one task\nsystems_in_scope: [Economy, Ghost]\n", encoding="utf-8")
            road.write_text(road.read_text(encoding="utf-8").replace("| M1 | — | active | Core loop |\n", ""),
                            encoding="utf-8")
            bl = b / "40_BACKLOG.md"
            bl.write_text(bl.read_text(encoding="utf-8") + "\n## Doing\n\n- [TASK-001] half-done thing\n",
                          encoding="utf-8")
            readme = b / "systems/README.md"
            readme.write_text("# Systems\n\n| System | Status | Purpose |\n|---|---|---|\n| [[Economy]] | active | coins |\n",
                              encoding="utf-8")

            before = brain.doctor(b)
            self.assertEqual(before.exit_code(), 1)
            brain.doctor(b, fix=True)
            after = brain.doctor(b)
            self.assertEqual(after.exit_code(), 0, after.rows)

            prog = brain.parse_yaml((b / "20_PROGRESS.yaml").read_text(encoding="utf-8"))
            self.assertEqual(prog["systems_in_scope"], ["Economy"])
            self.assertEqual(prog["working_on"], ["one task"])
            for k in brain.REQUIRED_KEYS:
                self.assertIn(k, prog)
            self.assertIn("| M1 | — | active | Core loop |", road.read_text(encoding="utf-8"))
            bl_text = bl.read_text(encoding="utf-8")
            self.assertNotIn("## Doing", bl_text)
            self.assertIn("- [TASK-001] half-done thing", bl_text)
            self.assertNotIn("Status", readme.read_text(encoding="utf-8"))
            eco = (b / "systems/Economy.md").read_text(encoding="utf-8")
            self.assertIn("[[50_ROADMAP|roadmap]]", eco)
            self.assertIn("`[x](a.md)`", eco)  # code spans untouched

    def test_invalid_pointer_needs_human(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp, "web-frontend")
            fill_vision(b)
            p = b / "20_PROGRESS.yaml"
            p.write_text(p.read_text(encoding="utf-8").replace("current_milestone: null", "current_milestone: M9"),
                         encoding="utf-8")
            brain.doctor(b, fix=True)
            rep = brain.doctor(b)
            self.assertEqual(rep.rows["20_PROGRESS.yaml"]["level"], "error")
            self.assertIn("M9", " ".join(rep.rows["20_PROGRESS.yaml"]["details"]))

    def test_bad_yaml_is_not_rewritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp, "web-frontend")
            p = b / "20_PROGRESS.yaml"
            p.write_text("session_summary: Did X: then Y\n", encoding="utf-8")
            brain.doctor(b, fix=True)
            self.assertEqual(p.read_text(encoding="utf-8"), "session_summary: Did X: then Y\n")

    def test_missing_game_file_restored(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp, "game-design")
            (b / "80_PLAYTESTS.md").unlink()
            self.assertEqual(brain.doctor(b).rows["80_PLAYTESTS.md"]["level"], "error")
            brain.doctor(b, fix=True)
            self.assertTrue((b / "80_PLAYTESTS.md").exists())


class TestAppenders(unittest.TestCase):
    def test_ids_and_index_sync(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp, "roblox")
            fill_vision(b)
            self.assertEqual(quiet(brain.add_decision, b, "Use ProfileStore")[1].strip(), "DEC-001")
            self.assertEqual(quiet(brain.add_decision, b, "Server-authoritative combat")[1].strip(), "DEC-002")
            quiet(brain.add_milestone, b, "M1", "Vertical slice", None)
            quiet(brain.add_milestone, b, "M1.1", "Fishing loop", "M1")
            self.assertEqual(quiet(brain.add_milestone, b, "M1", "dup", None)[0], 1)
            self.assertEqual(quiet(brain.add_playtest, b, "First catch feels good?", "v0.1")[1].strip(), "PT-001")
            dec = (b / "30_DECISIONS.md").read_text(encoding="utf-8")
            self.assertIn("| DEC-002 | proposed |", dec)
            road = (b / "50_ROADMAP.md").read_text(encoding="utf-8")
            self.assertIn("| M1.1 | M1 | planned | Fishing loop |", road)
            self.assertIn("| PT-001 |", (b / "80_PLAYTESTS.md").read_text(encoding="utf-8"))
            self.assertEqual(brain.doctor(b).exit_code(), 0, brain.doctor(b).rows)

    def test_pipe_and_emoji_in_titles(self):
        """BUG-001: a '|' in a title broke the Index table and caused a permanent desync."""
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp, "roblox")
            fill_vision(b)
            quiet(brain.add_milestone, b, "M1", "Slice 🎣 | fish → sell", None)
            quiet(brain.add_decision, b, "A | B")
            self.assertEqual(brain.doctor(b).exit_code(), 0, brain.doctor(b).rows)
            self.assertIn("Slice 🎣 \\| fish → sell", (b / "50_ROADMAP.md").read_text(encoding="utf-8"))

    def test_playtest_requires_game_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            b = new_brain(tmp, "web-fullstack")
            self.assertEqual(quiet(brain.add_playtest, b, "x", None)[0], 1)


class TestDetect(unittest.TestCase):
    def test_roblox_and_web_game(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = Path(tmp)
            (r / "default.project.json").write_text("{}", encoding="utf-8")
            (r / "src/server").mkdir(parents=True)
            (r / "src/server/Main.server.luau").write_text("--", encoding="utf-8")
            self.assertEqual(brain.detect(r)[0][0], "roblox")
        with tempfile.TemporaryDirectory() as tmp:
            r = Path(tmp)
            (r / "package.json").write_text('{"dependencies": {"phaser": "^3.80.0"}}', encoding="utf-8")
            self.assertEqual(brain.detect(r)[0][0], "web-game")

    def test_blank(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(brain.detect(Path(tmp)), [])


class TestFrameworkConsistency(unittest.TestCase):
    def test_router_markdown_is_generated(self):
        self.assertEqual((REPO / "kernel/skill-router.md").read_text(encoding="utf-8"), brain.render_router(),
                         "run: python tools/brain.py skills --markdown > kernel/skill-router.md")

    def test_profiles(self):
        router = brain.load_router()
        routed = {s for d in router["domains"] for r in d["routes"] for s in r.get("skills", [])}
        ids = set()
        for p in brain.list_profiles():
            ids.add(p["id"])
            for key in ("id", "name", "description", "detect", "recommended_mcps", "recommended_agents",
                        "starter_systems", "skill_domains", "key_skills", "verify", "ship_gate", "brain_extras"):
                self.assertIn(key, p, f"{p['id']}: {key}")
            roles = {a["role"] for a in p["recommended_agents"]}
            self.assertIn("qa", roles, f"{p['id']} needs a QA agent for batch")
            self.assertTrue(roles & {"builder", "design"}, p["id"])
            for a in p["recommended_agents"]:
                if a.get("agency"):
                    self.assertRegex(a["agency"], r"^[a-z-]+/([a-z-]+/)?[a-z0-9-]+\.md$")
            for s in p["starter_systems"]:
                tpl = "GAME_SYSTEM" if p["brain_extras"] else "SYSTEM"
                self.assertEqual(s["template"], tpl, f"{p['id']}/{s['name']}")
            doms = {d["id"] for d in router["domains"]}
            self.assertTrue(set(p["skill_domains"]) <= doms, p["id"])
            for s in p["key_skills"]:
                self.assertIn(s, routed | set(router["builtin"]), f"{p['id']}: {s} not in router")
            self.assertIn(p["ship_gate"], {"web", "roblox", "engine", "mobile", "design", "docs"})
        self.assertTrue({"roblox", "web-game", "game-design", "web-frontend", "web-fullstack", "gamedev"} <= ids)

    def test_commands_point_at_real_files(self):
        kernel = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        for path in re.findall(r"`(kernel/[\w/.-]+\.md)`", kernel):
            self.assertTrue((REPO / path).exists(), path)
        skills = sorted((REPO / ".claude/skills").glob("axl-*/SKILL.md"))
        self.assertEqual(len(skills), 13)
        for s in skills:
            text = s.read_text(encoding="utf-8")
            self.assertTrue(text.startswith(f"---\nname: {s.parent.name}\n"), s)
            for path in re.findall(r"`<AXL>/([\w/.-]+\.md)`", text):
                self.assertTrue((REPO / path).exists(), f"{s.parent.name} -> {path}")
            name = s.parent.name[4:]
            self.assertIn(f"`{name}", kernel, f"command {name} missing from AGENTS.md")

    def test_kernel_is_lean(self):
        lines = (REPO / "AGENTS.md").read_text(encoding="utf-8").count("\n")
        self.assertLess(lines, 250, "keep the always-loaded kernel small; move detail to kernel/protocols/")

    def test_cli(self):
        rc, out = quiet(brain.main, ["--brain", str(REPO / "templates/brain"), "doctor"])
        self.assertEqual(rc, 2)
        self.assertIn("| Component | Status | Details |", out)
        rc, out = quiet(brain.main, ["profiles"])
        self.assertEqual(rc, 0)
        self.assertIn("roblox", out)


if __name__ == "__main__":
    unittest.main()
