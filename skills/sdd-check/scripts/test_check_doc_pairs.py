#!/usr/bin/env python3
"""Tests for check-doc-pairs.py (bilingual heading outlines)."""

from __future__ import annotations

import importlib.util
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the kit repo

SCRIPT = Path(__file__).with_name("check-doc-pairs.py")
spec = importlib.util.spec_from_file_location("check_doc_pairs", SCRIPT)
mod = importlib.util.module_from_spec(spec)
sys.modules["check_doc_pairs"] = mod
spec.loader.exec_module(mod)


def write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def check(root: Path, *args: str) -> tuple[int, str]:
    out = io.StringIO()
    with redirect_stdout(out):
        code = mod.main(["check-doc-pairs.py", *([str(root)] if root else []), *args])
    return code, out.getvalue()


class DocPairTests(unittest.TestCase):
    def test_matching_pair_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), "docs/guide.md", "# A\n\n## B\n")
            write(Path(tmp), "docs/guide_cn.md", "# 甲\n\n## 乙\n")
            self.assertEqual(check(Path(tmp)), (0, "heading outlines match (1 pairs)\n"))

    def test_outline_difference_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), "guide.md", "# A\n\n## B\n")
            write(Path(tmp), "guide_cn.md", "# 甲\n")
            code, out = check(Path(tmp))
            self.assertEqual(code, 1)
            self.assertIn("heading outline differs", out)

    def test_headings_in_code_fences_are_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), "rule.mdc", "# A\n\n```\n# not a heading\n```\n")
            write(Path(tmp), "rule_cn.mdc", "# 甲\n")
            self.assertEqual(check(Path(tmp))[0], 0)

    def test_chinese_copy_without_english_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), "a.md", "# A\n")
            write(Path(tmp), "a_cn.md", "# 甲\n")
            write(Path(tmp), "lonely_cn.md", "# 孤\n")
            code, out = check(Path(tmp))
            self.assertEqual(code, 1)
            self.assertIn("missing English original for lonely_cn.md", out)

    def test_no_pairs_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), "only.md", "# A\n")
            code, out = check(Path(tmp))
            self.assertEqual(code, 1)
            self.assertIn("no bilingual pairs", out)

    def test_missing_root_is_usage_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(check(Path(tmp) / "nope")[0], 2)

    def test_hidden_dirs_are_skipped_relative_to_root(self) -> None:
        # A repo that itself lives under a hidden directory (~/.dotfiles, .cursor/skills/...) is still checked.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / ".hidden" / "repo"
            write(root, "guide.md", "# A\n")
            write(root, "guide_cn.md", "# 甲\n## 乙\n")
            write(root, ".cache/x_cn.md", "# 甲\n")
            code, out = check(root)
            self.assertEqual(code, 1)
            self.assertIn("heading outline differs: guide_cn.md", out)
            self.assertNotIn("x_cn.md", out)

    def test_default_root_is_the_current_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(Path(tmp), "guide.md", "# A\n")
            write(Path(tmp), "guide_cn.md", "# 甲\n## 乙\n")
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                out = io.StringIO()
                with redirect_stdout(out):
                    self.assertEqual(mod.main(["check-doc-pairs.py"]), 1)
                self.assertIn("guide_cn.md", out.getvalue())
            finally:
                os.chdir(cwd)


if __name__ == "__main__":
    unittest.main()
