#!/usr/bin/env python3
"""Tests for the frontmatter subset and cancelled-upstream check."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("validate-specs.py")
spec = importlib.util.spec_from_file_location("validate_specs", SCRIPT)
mod = importlib.util.module_from_spec(spec)
sys.modules["validate_specs"] = mod
spec.loader.exec_module(mod)

BR_BODY = """
# BZ

## 问题陈述

x

## 范围

x

## 功能需求

| FR-001 | a |

## 非功能需求

x
"""

ER_BODY = """
# ER

## 工程目标

x

## 功能规格

x

## 验收标准

x

## 覆盖自检

x
"""


def write(root: str, rel: str, text: str) -> None:
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def pair(root: str, parent_status: str, child_status: str) -> list:
    write(
        root,
        "br.md",
        f"""---
id: BZ-00001
artifact-kind: business-requirement
status: {parent_status}
created: 2026-01-01
updated: 2026-01-01
---
{BR_BODY}""",
    )
    write(
        root,
        "er.md",
        f"""---
id: EN-CORE-001
artifact-kind: engineering-requirement
status: {child_status}
created: 2026-01-01
updated: 2026-01-01
sourced-from: BZ-00001
---
{ER_BODY}""",
    )
    return mod.run(root)


class FrontmatterTests(unittest.TestCase):
    def test_quoted_scalar_is_unwrapped(self) -> None:
        meta, _, warnings = mod.parse_frontmatter('---\nid: "BZ-00001"\n---\n')
        self.assertEqual(meta["id"], "BZ-00001")
        self.assertEqual(warnings, [])

    def test_block_list_still_parses(self) -> None:
        meta, _, warnings = mod.parse_frontmatter("---\ntags:\n  - a\n  - b\n---\n")
        self.assertEqual(meta["tags"], ["a", "b"])
        self.assertEqual(warnings, [])

    def test_inline_list_is_ignored(self) -> None:
        meta, _, warnings = mod.parse_frontmatter("---\nid: BZ-00001\ntags: [a, b]\n---\n")
        self.assertNotIn("tags", meta)
        self.assertTrue(any("tags" in item for item in warnings))

    def test_multiline_block_warns(self) -> None:
        _, _, warnings = mod.parse_frontmatter("---\nnotes: |\n  hello\n---\n")
        self.assertTrue(any("notes" in item for item in warnings))

    def test_unparsed_line_warns(self) -> None:
        _, _, warnings = mod.parse_frontmatter("---\nthis is not yaml\n---\n")
        self.assertTrue(any("无法解析" in item for item in warnings))


class SectionLanguageTests(unittest.TestCase):
    def test_english_headings_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(
                tmp,
                "br.md",
                """---
id: BZ-00001
artifact-kind: business-requirement
status: draft
created: 2026-01-01
updated: 2026-01-01
---

# BZ-00001

## Problem statement

x

## Scope

x

### Out of Scope

x

## Functional requirements

| FR-001 | a |

## Non-functional requirements

x
""",
            )
            findings = mod.run(tmp)
            self.assertFalse(any(item.code == "SECTION_MISSING" for item in findings))

    def test_out_of_scope_alone_does_not_count_as_scope(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(
                tmp,
                "br.md",
                """---
id: BZ-00001
artifact-kind: business-requirement
status: draft
created: 2026-01-01
updated: 2026-01-01
---

# BZ-00001

## Problem statement

x

### Out of Scope

x

## Functional requirements

x

## Non-functional requirements

x
""",
            )
            findings = mod.run(tmp)
            self.assertTrue(
                any(item.code == "SECTION_MISSING" and "Scope" in item.message for item in findings)
            )


class StatusTests(unittest.TestCase):
    def test_cancelled_parent_with_live_child_warns(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            findings = pair(tmp, "cancelled", "done")
            self.assertTrue(
                any(item.level == "warning" and item.code == "STATUS_CONFLICT" for item in findings)
            )
            self.assertFalse(any(item.code == "STATUS_PROMOTABLE" for item in findings))

    def test_cancelled_child_is_consistent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            findings = pair(tmp, "cancelled", "cancelled")
            self.assertFalse(any(item.code == "STATUS_CONFLICT" for item in findings))


if __name__ == "__main__":
    unittest.main()
