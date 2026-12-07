#!/usr/bin/env python3
"""Tests for scripts/install.py (install and upgrade into a product repo)."""

from __future__ import annotations

import importlib.util
import os
import stat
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

    def test_symlinked_skill_dir_stops_before_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryDirectory() as shared:
            root = Path(tmp)
            skills = root / ".cursor/skills"
            skills.mkdir(parents=True)
            (skills / KIT_SKILLS[-1]).symlink_to(shared, target_is_directory=True)
            self.assertEqual(run(root, "--ide", "cursor"), 1)
            self.assertEqual(sorted(p.name for p in skills.iterdir()), [KIT_SKILLS[-1]])
            self.assertFalse((root / "AGENTS.md").exists())
            self.assertEqual(list(Path(shared).iterdir()), [])

    def test_file_in_place_of_skill_dir_stops_before_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            skills = root / ".cursor/skills"
            skills.mkdir(parents=True)
            (skills / KIT_SKILLS[-1]).write_text("not a dir", encoding="utf-8")
            self.assertEqual(run(root, "--ide", "cursor"), 1)
            self.assertEqual(sorted(p.name for p in skills.iterdir()), [KIT_SKILLS[-1]])

    def test_upgrade_replaces_read_only_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run(root, "--ide", "cursor")
            locked_dir = root / ".cursor/skills/sdd-init/locked"
            locked_dir.mkdir()
            (locked_dir / "f.txt").write_text("x", encoding="utf-8")
            os.chmod(locked_dir / "f.txt", stat.S_IREAD)
            os.chmod(locked_dir, stat.S_IREAD | stat.S_IEXEC)
            try:
                self.assertEqual(run(root, "--ide", "cursor"), 0)
                self.assertFalse(locked_dir.exists())
                self.assertTrue((root / ".cursor/skills/sdd-init/SKILL.md").is_file())
            finally:
                if locked_dir.exists():
                    os.chmod(locked_dir, stat.S_IRWXU)

    def test_failed_copy_keeps_the_old_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run(root, "--ide", "cursor")
            marker = root / ".cursor/skills" / KIT_SKILLS[1] / "old.txt"
            marker.write_text("old", encoding="utf-8")
            real_copytree = mod.shutil.copytree
            calls = []

            def flaky(src, dst, *args, **kwargs):
                result = real_copytree(src, dst, *args, **kwargs)
                if Path(dst).name.endswith(".sdd-new"):
                    calls.append(src)
                    if len(calls) == 2:
                        raise OSError("disk full")
                return result

            mod.shutil.copytree = flaky
            try:
                with self.assertRaises(OSError):
                    run(root, "--ide", "cursor")
            finally:
                mod.shutil.copytree = real_copytree
            self.assertEqual(marker.read_text(encoding="utf-8"), "old")
            leftovers = [p.name for p in (root / ".cursor/skills").iterdir() if p.name.startswith(".")]
            self.assertEqual(leftovers, [f".{KIT_SKILLS[1]}.sdd-new"])
            self.assertEqual(run(root, "--ide", "cursor"), 0)
            self.assertFalse(any(p.name.startswith(".") for p in (root / ".cursor/skills").iterdir()))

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
            self.assertIn(mod.standing_text("cn"), self.agents(root))
            self.assertEqual(self.agents(root).count(mod.BEGIN), 1)

    def test_install_section_stays_in_the_kit(self) -> None:
        for lang, heading in (("en", "## Install"), ("cn", "## 安装位置")):
            with self.subTest(lang=lang), tempfile.TemporaryDirectory() as tmp:
                run(Path(tmp), "--ide", "codebuddy", "--lang", lang)
                text = self.agents(Path(tmp))
                self.assertNotIn(heading, text)
                self.assertNotIn(".mdc", text)
                self.assertIn("## ", text)

    def test_legacy_plain_copy_is_converted_not_duplicated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            legacy = (KIT / "agent/STANDING.md").read_text(encoding="utf-8")
            (root / "AGENTS.md").write_text(legacy, encoding="utf-8")
            run(root, "--ide", "cursor")
            text = self.agents(root)
            self.assertEqual(text.count("# SDD Agent Kit — Agent standing instructions"), 1)
            self.assertIn(mod.BEGIN, text)
            self.assertEqual((root / "AGENTS.md.bak").read_text(encoding="utf-8"), legacy)

    def test_end_line_quoted_in_user_rules_does_not_cut_them(self) -> None:
        last_line = mod.standing_file("en").splitlines()[-1]
        old = ("# SDD Agent Kit — Agent standing instructions\n\nold body\n\n" + mod.LEGACY_END_LINES[0]
               + "\n\n## Team rules\n\nKEEP ME\n\n" + last_line + "\n\nKEEP ME TOO\n")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text(old, encoding="utf-8")
            self.assertEqual(run(root, "--ide", "cursor"), 0)
            text = self.agents(root)
            self.assertNotIn("old body", text)
            for kept in ("## Team rules", "KEEP ME\n", last_line, "KEEP ME TOO"):
                self.assertIn(kept, text)
            self.assertEqual((root / "AGENTS.md.bak").read_text(encoding="utf-8"), old)

    def test_existing_backup_is_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGENTS.md").write_text((KIT / "agent/STANDING.md").read_text(encoding="utf-8"), encoding="utf-8")
            (root / "AGENTS.md.bak").write_text("earlier backup", encoding="utf-8")
            run(root, "--ide", "cursor")
            self.assertEqual((root / "AGENTS.md.bak").read_text(encoding="utf-8"), "earlier backup")
            self.assertTrue((root / "AGENTS.md.bak.1").is_file())

    def assert_refused(self, root: Path, original: str) -> None:
        self.assertEqual(run(root, "--ide", "cursor"), 1)
        self.assertEqual(self.agents(root), original)
        self.assertFalse((root / ".cursor").exists())

    def test_reversed_markers_stop_before_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = f"{mod.END}\nnote\n{mod.BEGIN}\n"
            (root / "AGENTS.md").write_text(original, encoding="utf-8")
            self.assert_refused(root, original)

    def test_begin_without_end_stops_before_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            original = f"# Rules\n\n{mod.BEGIN}\n\nhalf a block\n"
            (root / "AGENTS.md").write_text(original, encoding="utf-8")
            self.assert_refused(root, original)

    def test_two_blocks_stop_before_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            block = f"{mod.BEGIN}\n\nx\n\n{mod.END}\n"
            original = block + "\n" + block
            (root / "AGENTS.md").write_text(original, encoding="utf-8")
            self.assert_refused(root, original)

    def test_markers_inside_a_code_fence_are_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fenced = f"# Notes\n\n```\n{mod.END}\n{mod.BEGIN}\n```\n"
            (root / "AGENTS.md").write_text(fenced, encoding="utf-8")
            self.assertEqual(run(root, "--ide", "cursor"), 0)
            self.assertEqual(run(root, "--ide", "cursor"), 0)
            text = self.agents(root)
            self.assertTrue(text.startswith(fenced))
            self.assertEqual(text.count(mod.BEGIN), 2)
            self.assertEqual(text.count(mod.standing_text("en")), 1)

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
            self.assert_refused(root, odd)

    def test_cursor_uses_agents_md_and_removes_legacy_rules(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rules = root / ".cursor/rules"
            rules.mkdir(parents=True)
            (rules / "sdd-agent-kit.mdc").write_text("old kit rule", encoding="utf-8")
            (rules / "sdd-agent-kit_cn.mdc").write_text("old kit rule", encoding="utf-8")
            (rules / "team.mdc").write_text("team rule", encoding="utf-8")
            run(root, "--ide", "cursor")
            self.assertEqual([p.name for p in rules.iterdir()], ["team.mdc"])
            self.assertIn(mod.BEGIN, self.agents(root))

    def test_legacy_rules_are_removed_for_any_ide(self) -> None:
        # The block lands in AGENTS.md whatever --ide says, and Cursor users of the repo would read both.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            rules = root / ".cursor/rules"
            rules.mkdir(parents=True)
            (rules / "sdd-agent-kit_cn.mdc").write_text("old kit rule", encoding="utf-8")
            run(root, "--ide", "claude")
            self.assertFalse((rules / "sdd-agent-kit_cn.mdc").exists())

    def test_files_are_written_with_lf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            run(Path(tmp), "--ide", "claude")
            for name in ("AGENTS.md", "CLAUDE.md"):
                self.assertNotIn(b"\r\n", (Path(tmp) / name).read_bytes())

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
