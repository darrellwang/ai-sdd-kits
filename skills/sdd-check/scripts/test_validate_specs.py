#!/usr/bin/env python3
"""Tests for the frontmatter subset and cancelled-upstream check."""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True  # keep __pycache__ out of the kit repo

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


def plan_body(*phases: list[str]) -> str:
    """Build a plan body: each phase is a list of task specs like "1.1", "1.2 [P]", "1.3 <- 1.1"."""
    lines = []
    for n, tasks in enumerate(phases, start=1):
        lines.append(f"## Phase {n}: p{n}\n")
        for spec in tasks:
            head, _, deps = spec.partition("<-")
            tid, _, mark = head.strip().partition(" ")
            title = f"### Task {tid} `[P]`: t" if mark == "[P]" else f"### Task {tid}: t"
            lines.append(title)
            lines.append("- **verifies**: AC-001")
            if deps:
                lines.append(f"- **depends-on**: {deps.strip()}")
            lines.append("")
    return "\n".join(lines)


def waves(body: str) -> list:
    return [[w for w in phase["waves"]] for phase in mod.plan_waves(mod.parse_plan_tasks(body))]


class PlanWaveTests(unittest.TestCase):
    def test_sequential_tasks_get_one_wave_each(self) -> None:
        self.assertEqual(waves(plan_body(["1.1", "1.2", "1.3"])), [[["1.1"], ["1.2"], ["1.3"]]])

    def test_parallel_run_shares_a_wave_and_next_task_waits_for_all(self) -> None:
        body = plan_body(["1.1", "1.2 [P]", "1.3 [P]", "1.4"])
        self.assertEqual(waves(body), [[["1.1"], ["1.2", "1.3"], ["1.4"]]])

    def test_phases_are_waved_separately(self) -> None:
        body = plan_body(["1.1 [P]", "1.2 [P]"], ["2.1"])
        self.assertEqual(waves(body), [[["1.1", "1.2"]], [["2.1"]]])

    def test_depends_on_replaces_implicit_wait(self) -> None:
        # 1.3 only needs 1.1, so it can run alongside 1.2.
        body = plan_body(["1.1", "1.2", "1.3 <- Task 1.1", "1.4"])
        self.assertEqual(waves(body), [[["1.1"], ["1.2", "1.3"], ["1.4"]]])

    def test_depends_on_none_starts_in_first_wave(self) -> None:
        body = plan_body(["1.1", "1.2 <- none"])
        self.assertEqual(waves(body), [[["1.1", "1.2"]]])

    def test_depends_on_moves_only_that_task(self) -> None:
        # 1.3 may start at once, but 1.4 still waits for everything before it (1.1, 1.2, 1.3).
        body = plan_body(["1.1", "1.2", "1.3 <- none", "1.4"])
        self.assertEqual(waves(body), [[["1.1", "1.3"], ["1.2"], ["1.4"]]])

    def test_earlier_phase_dependency_is_already_satisfied(self) -> None:
        body = plan_body(["1.1"], ["2.1", "2.2 <- Task 1.1"])
        self.assertEqual(waves(body), [[["1.1"]], [["2.1", "2.2"]]])

    def test_sample_plan_keeps_its_order(self) -> None:
        sample = Path(__file__).resolve().parents[3] / "samples/memo-box/specs/stories/EN-CORE-001-memo-lifecycle/build-plan.md"
        _, body, _ = mod.parse_frontmatter(sample.read_text(encoding="utf-8"))
        flat = [w for phase in waves(body) for w in phase]
        self.assertTrue(flat)
        self.assertTrue(all(len(w) == 1 for w in flat))


class PlanDependencyCheckTests(unittest.TestCase):
    def codes(self, body: str) -> list:
        out: list = []
        mod.check_plan_dependencies("plan.md", body, out)
        return [f.code for f in out]

    def test_clean_plan_has_no_findings(self) -> None:
        self.assertEqual(self.codes(plan_body(["1.1", "1.2 <- Task 1.1"])), [])

    def test_unknown_task_is_broken(self) -> None:
        self.assertEqual(self.codes(plan_body(["1.1 <- Task 9.9"])), ["DEPENDS_BROKEN"])

    def test_later_phase_dependency_is_an_error(self) -> None:
        self.assertEqual(self.codes(plan_body(["1.1 <- Task 2.1"], ["2.1"])), ["DEPENDS_LATER_PHASE"])

    def test_cycle_is_an_error(self) -> None:
        body = plan_body(["1.1 <- Task 1.2", "1.2 <- Task 1.1"])
        self.assertEqual(self.codes(body), ["DEPENDS_CYCLE"])

    def test_run_reports_dependency_errors(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "plan.md", "---\nid: S-plan\nartifact-kind: implementation-plan\nstatus: draft\n---\n"
                  + "## 完成定义\n\n" + plan_body(["1.1 <- Task 1.2", "1.2 <- Task 1.1"]))
            self.assertIn("DEPENDS_CYCLE", [f.code for f in mod.run(tmp)])


class WavesCliTests(unittest.TestCase):
    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True)

    def test_waves_prints_plan(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "build-plan.md", "---\nid: x\n---\n" + plan_body(["1.1", "1.2 [P]", "1.3 [P]"]))
            result = self.run_cli("--waves", str(Path(tmp) / "build-plan.md"), "--json")
            self.assertEqual(result.returncode, 0)
            data = json.loads(result.stdout.decode("utf-8"))
            self.assertEqual(data["phases"][0]["waves"], [["1.1"], ["1.2", "1.3"]])

    def test_waves_with_cycle_exits_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "build-plan.md", "---\nid: x\n---\n" + plan_body(["1.1 <- 1.2", "1.2 <- 1.1"]))
            self.assertEqual(self.run_cli("--waves", str(Path(tmp) / "build-plan.md")).returncode, 1)

    def test_waves_needs_a_file(self) -> None:
        self.assertEqual(self.run_cli("--waves", "no-such-plan.md").returncode, 2)


class ConsoleEncodingTests(unittest.TestCase):
    """CLI output is Chinese; a non-UTF-8 console (e.g. Windows cp1252) must not crash it."""

    def run_cli(self, *args: str) -> subprocess.CompletedProcess:
        env = dict(os.environ, PYTHONIOENCODING="cp1252")
        env.pop("PYTHONUTF8", None)
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True,
            env=env,
        )

    def test_report_on_cp1252_console(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli(tmp)
            self.assertNotIn(b"UnicodeEncodeError", result.stderr)
            self.assertIn(result.returncode, (0, 1))

    def test_missing_dir_on_cp1252_console(self) -> None:
        result = self.run_cli("no-such-dir-xyz")
        self.assertNotIn(b"UnicodeEncodeError", result.stderr)
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
