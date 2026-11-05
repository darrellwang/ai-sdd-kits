#!/usr/bin/env python3
"""Tests for scripts/install.py (install and upgrade into a product repo)."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the kit repo

SCRIPT = Path(__file__).with_name("install.py")
KIT = SCRIPT.resolve().parent.parent
spec = importlib.util.spec_from_file_location("sdd_install", SCRIPT)
mod = importlib.util.module_from_spec(spec)
sys.modules["sdd_install"] = mod
spec.loader.exec_module(mod)

KIT_SKILLS = sorted(p.name for p in (KIT / "skills").iterdir() if (p / "SKILL.md").is_file())


def run(target: Path, *args: str) -> int:
    return mod.main(["install.py", str(target), *args])


class SkillInstallTests(unittest.TestCase):
    def test_each_ide_gets_all_skills_in_its_own_dir(self) -> None:
        for ide, rel in [
            ("cursor", ".cursor/skills"),
            ("codebuddy", ".codebuddy/skills"),
            ("claude", ".claude/skills"),
            ("copilot", ".github/skills"),
        ]:
            with self.subTest(ide=ide), tempfile.TemporaryDirectory() as tmp:
                self.assertEqual(run(Path(tmp), "--ide", ide), 0)
                installed = sorted(p.name for p in (Path(tmp) / rel).iterdir())
                self.assertEqual(installed, KIT_SKILLS)
                self.assertTrue((Path(tmp) / rel / "sdd-check/scripts/validate-specs.py").is_file())

    def test_multiple_ides_in_one_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run(Path(tmp), "--ide", "cursor", "--ide", "claude"), 0)
            self.assertTrue((Path(tmp) / ".cursor/skills/sdd-init/SKILL.md").is_file())
            self.assertTrue((Path(tmp) / ".claude/skills/sdd-init/SKILL.md").is_file())

    def test_upgrade_replaces_kit_skills_and_keeps_foreign_ones(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run(root, "--ide", "cursor")
            stale = root / ".cursor/skills/sdd-init/stale.txt"
            stale.write_text("old", encoding="utf-8")
            foreign = root / ".cursor/skills/my-own-skill/SKILL.md"
            foreign.parent.mkdir(parents=True)
            foreign.write_text("mine", encoding="utf-8")

            self.assertEqual(run(root, "--ide", "cursor"), 0)
            self.assertFalse(stale.exists())
            self.assertEqual(foreign.read_text(encoding="utf-8"), "mine")

    def test_caches_and_dev_tests_are_not_copied(self) -> None:
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as dst:
            scripts = Path(src) / "sdd-x/scripts"
            (scripts / "__pycache__").mkdir(parents=True)
            (Path(src) / "sdd-x/SKILL.md").write_text("x", encoding="utf-8")
            for name in ("tool.py", "test_tool.py", "__pycache__/tool.cpython-314.pyc"):
                (scripts / name).write_text("", encoding="utf-8")
            mod.install_skills(Path(dst), False, source=Path(src))
            copied = sorted(p.relative_to(dst).as_posix() for p in Path(dst).rglob("*") if p.is_file())
            self.assertEqual(copied, ["sdd-x/SKILL.md", "sdd-x/scripts/tool.py"])

    def test_dry_run_writes_nothing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run(Path(tmp), "--ide", "cursor", "--ide", "claude", "--dry-run"), 0)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_bad_ide_is_usage_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run(Path(tmp), "--ide", "vim"), 2)

    def test_missing_ide_is_usage_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(run(Path(tmp)), 2)

    def test_user_scope_targets_home(self) -> None:
        home = Path("/home/u")
        self.assertEqual(mod.skills_dir("claude", Path("/repo"), True, home), home / ".claude/skills")
        self.assertEqual(mod.skills_dir("copilot", Path("/repo"), True, home), home / ".copilot/skills")
        self.assertEqual(mod.skills_dir("copilot", Path("/repo"), False, home), Path("/repo/.github/skills"))


class StandingInstructionTests(unittest.TestCase):
    def agents(self, root: Path) -> str:
        return (root / "AGENTS.md").read_text(encoding="utf-8")

    def test_creates_agents_md_with_managed_block(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            run(Path(tmp), "--ide", "codebuddy")
            text = self.agents(Path(tmp))
            self.assertIn(mod.BEGIN, text)
            self.assertIn(mod.END, text)
            self.assertIn("sdd-revise", text)

    def test_existing_agents_md_is_appended_then_updated_in_place(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text("# Team rules\n\nBe kind.\n", encoding="utf-8")
            run(root, "--ide", "copilot")
            run(root, "--ide", "copilot")
            text = self.agents(root)
            self.assertTrue(text.startswith("# Team rules\n\nBe kind.\n"))
            self.assertEqual(text.count(mod.BEGIN), 1)

    def test_language_switch_replaces_block(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run(root, "--ide", "copilot")
            run(root, "--ide", "copilot", "--lang", "cn")
            cn = (KIT / "agent/STANDING_cn.md").read_text(encoding="utf-8").strip()
            self.assertIn(cn, self.agents(root))
            self.assertEqual(self.agents(root).count(mod.BEGIN), 1)

    def test_legacy_plain_copy_is_converted_not_duplicated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = (KIT / "agent/STANDING.md").read_text(encoding="utf-8")
            (root / "AGENTS.md").write_text(legacy, encoding="utf-8")
            run(root, "--ide", "cursor")
            text = self.agents(root)
            self.assertEqual(text.count("# SDD Agent Kit — Agent standing instructions"), 1)
            self.assertIn(mod.BEGIN, text)

    def test_old_kit_version_copy_is_replaced_and_user_rules_kept(self) -> None:
        # A plain copy of an older STANDING.md (text differs from today's) followed by team rules.
        old = "# SDD Agent Kit — Agent standing instructions\n\nold body\n\n" + mod.LEGACY_END_LINES[0] + "\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text(old + "\n## Our team rules\n", encoding="utf-8")
            run(root, "--ide", "cursor")
            text = self.agents(root)
            self.assertEqual(text.count("# SDD Agent Kit — Agent standing instructions"), 1)
            self.assertNotIn("old body", text)
            self.assertTrue(text.rstrip().endswith("## Our team rules"))

    def test_unrecognised_old_copy_is_left_alone_not_duplicated(self) -> None:
        odd = "# SDD Agent Kit — Agent 常驻指令\n\nhand-edited, unknown ending\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text(odd, encoding="utf-8")
            run(root, "--ide", "cursor")
            self.assertEqual(self.agents(root), odd)

    def test_cursor_uses_agents_md_and_removes_legacy_rule(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rules = root / ".cursor/rules"
            rules.mkdir(parents=True)
            (rules / "sdd-agent-kit.mdc").write_text("old kit rule", encoding="utf-8")
            (rules / "team.mdc").write_text("team rule", encoding="utf-8")
            run(root, "--ide", "cursor")
            self.assertFalse((rules / "sdd-agent-kit.mdc").exists())
            self.assertEqual((rules / "team.mdc").read_text(encoding="utf-8"), "team rule")
            self.assertIn(mod.BEGIN, self.agents(root))

    def test_claude_imports_agents_md_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "CLAUDE.md").write_text("# Notes\n", encoding="utf-8")
            run(root, "--ide", "claude")
            run(root, "--ide", "claude")
            text = (root / "CLAUDE.md").read_text(encoding="utf-8")
            self.assertTrue(text.startswith("# Notes\n"))
            self.assertEqual(text.count("@AGENTS.md"), 1)

    def test_copilot_uses_agents_md_and_leaves_its_file_alone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            path = root / ".github/copilot-instructions.md"
            path.parent.mkdir(parents=True)
            path.write_text("Use tabs.\n", encoding="utf-8")
            run(root, "--ide", "copilot")
            self.assertEqual(path.read_text(encoding="utf-8"), "Use tabs.\n")
            self.assertIn(mod.BEGIN, self.agents(root))

    def test_standing_text_is_written_exactly_once(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run(root, *[a for ide in mod.SKILL_DIRS for a in ("--ide", ide)])
            marker = "# SDD Agent Kit — Agent standing instructions"
            hits = [p for p in root.rglob("*.md*") if ".git" not in p.parts and "skills" not in p.parts
                    and marker in p.read_text(encoding="utf-8")]
            self.assertEqual([p.name for p in hits], ["AGENTS.md"])
            self.assertFalse((root / ".cursor/rules").exists())
            self.assertFalse((root / ".github/copilot-instructions.md").exists())

    def test_user_scope_skips_repo_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as home:
            self.assertEqual(mod.main(["install.py", tmp, "--ide", "claude", "--user", "--home", home]), 0)
            self.assertTrue((Path(home) / ".claude/skills/sdd-init/SKILL.md").is_file())
            self.assertEqual(list(Path(tmp).iterdir()), [])


if __name__ == "__main__":
    unittest.main()
