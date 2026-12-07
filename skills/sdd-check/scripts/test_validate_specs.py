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

    def test_waves_with_no_tasks_exits_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            write(tmp, "build-plan.md", "---\nid: x\n---\n## Phase 1: p\n\n##### Task 1.1: too deep\n")
            result = self.run_cli("--waves", str(Path(tmp) / "build-plan.md"))
            self.assertEqual(result.returncode, 1)
            self.assertIn(b"NO_TASKS", result.stdout)

    def test_waves_needs_a_file(self) -> None:
        self.assertEqual(self.run_cli("--waves", "no-such-plan.md").returncode, 2)


def chain(**override: str) -> dict:
    """A complete, clean BR -> ER -> story -> plan chain. Override any file's text by key."""
    files = {
        "biz-req/BZ-00001/br.md": f"""---
id: BZ-00001
artifact-kind: business-requirement
status: ready
created: 2026-01-01
updated: 2026-01-01
---
{BR_BODY}""",
        "eng-req/EN-CORE-001/eng-spec.md": """---
id: EN-CORE-001
artifact-kind: engineering-requirement
status: ready
created: 2026-01-01
updated: 2026-01-01
sourced-from: BZ-00001
---

## 工程目标

x

## 功能规格

| ENQ-ID | covers | 处理 |
|--------|--------|------|
| ENQ-001 | FR-001 | a |

## 验收标准

```gherkin
  # covers: ENQ-001
  Scenario: [AC-001] a
```

## 覆盖自检

x
""",
        "stories/S/design.md": """---
id: EN-CORE-001-s
artifact-kind: story-design
slice-kind: feature
status: in-review
created: 2026-01-01
updated: 2026-01-01
sourced-from: EN-CORE-001
---

## 代码触点分析

x

## 设计决策

x

## 验收标准

| AC-ID | 来源 |
|-------|------|
| AC-001 | EN-CORE-001 |
""",
        "stories/S/build-plan.md": """---
id: EN-CORE-001-s-plan
artifact-kind: implementation-plan
status: draft
created: 2026-01-01
owned-by: EN-CORE-001-s
---

## Phase 1: p

### Task 1.1: t

- **verifies**: AC-001

## 完成定义

x
""",
    }
    files.update(override)
    return files


def run_tree(files: dict) -> list:
    with tempfile.TemporaryDirectory() as tmp:
        for rel, text in files.items():
            write(tmp, rel, text)
        return mod.run(tmp)


def codes(findings: list) -> list:
    return sorted(f.code for f in findings)


def edit(files: dict, rel: str, old: str, new: str) -> dict:
    assert old in files[rel], old
    return {**files, rel: files[rel].replace(old, new)}


ER = "eng-req/EN-CORE-001/eng-spec.md"
DESIGN = "stories/S/design.md"
PLAN = "stories/S/build-plan.md"


class TraceChainTests(unittest.TestCase):
    """Each check on the FR -> ENQ -> AC -> Task chain fails when its link is broken."""

    def test_clean_chain_has_no_findings(self) -> None:
        self.assertEqual(codes(run_tree(chain())), [])

    def test_covers_pointing_at_missing_fr(self) -> None:
        files = edit(chain(), ER, "| ENQ-001 | FR-001 |", "| ENQ-001 | FR-009 |")
        self.assertIn("COVERS_BROKEN", codes(run_tree(files)))

    def test_fr_not_covered_by_any_enq(self) -> None:
        files = edit(chain(), "biz-req/BZ-00001/br.md", "| FR-001 | a |", "| FR-001 | a |\n| FR-002 | b |")
        self.assertEqual(codes(run_tree(files)), ["FR_UNCOVERED"])

    def test_scenario_covers_missing_enq(self) -> None:
        files = edit(chain(), ER, "# covers: ENQ-001", "# covers: ENQ-001\n  # covers: ENQ-007")
        self.assertIn("AC_COVERS_BROKEN", codes(run_tree(files)))

    def test_enq_without_scenario(self) -> None:
        files = edit(chain(), ER, "# covers: ENQ-001", "# no covers here")
        self.assertEqual(codes(run_tree(files)), ["ENQ_NO_AC"])

    def test_story_maps_ac_missing_from_parent(self) -> None:
        files = edit(chain(), DESIGN, "| AC-001 | EN-CORE-001 |", "| AC-001 | EN-CORE-001 |\n| AC-002 | EN-CORE-001 |")
        self.assertEqual(codes(run_tree(files)), ["AC_ORPHAN"])

    def test_plan_verifies_ac_missing_from_design(self) -> None:
        files = edit(chain(), PLAN, "- **verifies**: AC-001", "- **verifies**: AC-001, AC-005")
        self.assertEqual(codes(run_tree(files)), ["VERIFIES_BROKEN"])

    def test_plan_without_verifies(self) -> None:
        files = edit(chain(), PLAN, "- **verifies**: AC-001", "")
        self.assertEqual(codes(run_tree(files)), ["PLAN_NO_VERIFIES"])

    def test_sourced_from_missing_doc(self) -> None:
        files = edit(chain(), DESIGN, "sourced-from: EN-CORE-001", "sourced-from: EN-CORE-404")
        self.assertIn("LINK_BROKEN", codes(run_tree(files)))

    def test_sourced_from_wrong_layer(self) -> None:
        files = edit(chain(), DESIGN, "sourced-from: EN-CORE-001", "sourced-from: BZ-00001")
        self.assertIn("LINK_WRONG_LAYER", codes(run_tree(files)))

    def test_owned_by_missing_story(self) -> None:
        files = edit(chain(), PLAN, "owned-by: EN-CORE-001-s", "owned-by: nope")
        self.assertIn("LINK_BROKEN", codes(run_tree(files)))


class EmptyFieldTests(unittest.TestCase):
    """`key:` with no value must not switch the trace checks off."""

    def test_empty_sourced_from_is_missing(self) -> None:
        files = edit(chain(), ER, "sourced-from: BZ-00001", "sourced-from:")
        self.assertIn("FM_FIELD_MISSING", codes(run_tree(files)))

    def test_empty_owned_by_is_missing(self) -> None:
        files = edit(chain(), PLAN, "owned-by: EN-CORE-001-s", "owned-by:")
        self.assertIn("FM_FIELD_MISSING", codes(run_tree(files)))

    def test_sourced_from_list_is_invalid(self) -> None:
        files = edit(chain(), ER, "sourced-from: BZ-00001", "sourced-from:\n  - BZ-00001\n  - BZ-00002")
        self.assertIn("FM_FIELD_INVALID", codes(run_tree(files)))

    def test_missing_status_and_unknown_kind(self) -> None:
        files = edit(chain(), ER, "status: ready\n", "")
        files = edit(files, DESIGN, "artifact-kind: story-design", "artifact-kind: story")
        found = codes(run_tree(files))
        self.assertIn("FM_NO_STATUS", found)
        self.assertIn("FM_DOCTYPE_INVALID", found)

    def test_bad_id_shape(self) -> None:
        files = edit(chain(), "biz-req/BZ-00001/br.md", "id: BZ-00001", "id: BZ-1")
        self.assertIn("ID_FORMAT", codes(run_tree(files)))

    def test_missing_frontmatter(self) -> None:
        self.assertIn("FM_MISSING", codes(run_tree({"x.md": "# no frontmatter\n"})))


class HeadingTests(unittest.TestCase):
    def test_title_case_english_headings_pass(self) -> None:
        er = chain()[ER]
        for zh, en in (("工程目标", "Engineering Goal"), ("功能规格", "Functional Specification"),
                       ("验收标准", "Acceptance Criteria"), ("覆盖自检", "Coverage Check")):
            er = er.replace(f"## {zh}", f"## {en}")
        self.assertEqual(codes(run_tree({**chain(), ER: er})), [])

    def test_heading_inside_code_fence_does_not_count(self) -> None:
        files = edit(chain(), DESIGN, "## 设计决策\n", "```\n## 设计决策\n```\n")
        self.assertIn("SECTION_MISSING", codes(run_tree(files)))


class StatusConsistencyTests(unittest.TestCase):
    def test_child_ready_while_parent_in_review(self) -> None:
        files = edit(chain(), "biz-req/BZ-00001/br.md", "status: ready", "status: in-review")
        self.assertEqual(codes(run_tree(files)), ["STATUS_CONFLICT"])

    def test_owned_artifact_done_before_story(self) -> None:
        files = edit(chain(), PLAN, "status: draft", "status: done")
        self.assertEqual(codes(run_tree(files)), ["STATUS_CONFLICT"])

    def test_owned_artifact_live_under_cancelled_story(self) -> None:
        files = edit(chain(), DESIGN, "status: in-review", "status: cancelled")
        self.assertEqual(codes(run_tree(files)), ["STATUS_CONFLICT"])

    def test_all_children_done_suggests_promotion(self) -> None:
        files = edit(chain(), DESIGN, "status: in-review", "status: done")
        files = edit(files, PLAN, "status: draft", "status: done")
        self.assertEqual(codes(run_tree(files)), ["STATUS_PROMOTABLE"])


class PendingDeltaTests(unittest.TestCase):
    DELTA = """---
id: CH-001-delta-EN-CORE-001
artifact-kind: change-delta
status: {status}
created: 2026-01-01
target: EN-CORE-001
---

## ADDED

### [AC-012] new scenario (covers: ENQ-001)
"""

    def story_with_new_ac(self, delta_status: str | None) -> list:
        files = edit(chain(), DESIGN, "| AC-001 | EN-CORE-001 |", "| AC-001 | EN-CORE-001 |\n| AC-012 | CH-001 |")
        if delta_status:
            files["changes/CH-001-x/deltas/EN-CORE-001.md"] = self.DELTA.format(status=delta_status)
        return codes(run_tree(files))

    def test_ac_added_by_open_delta_is_pending_not_orphan(self) -> None:
        self.assertEqual(self.story_with_new_ac("in-review"), ["AC_PENDING_DELTA"])

    def test_without_the_delta_it_is_an_orphan(self) -> None:
        self.assertEqual(self.story_with_new_ac(None), ["AC_ORPHAN"])

    def test_cancelled_delta_does_not_vouch_for_the_ac(self) -> None:
        self.assertEqual(self.story_with_new_ac("cancelled"), ["AC_ORPHAN"])

    def test_delta_target_must_exist(self) -> None:
        files = dict(chain())
        files["changes/CH-001-x/deltas/EN-CORE-404.md"] = self.DELTA.format(status="draft").replace(
            "target: EN-CORE-001", "target: EN-CORE-404")
        self.assertIn("LINK_BROKEN", codes(run_tree(files)))


class AuditReportTests(unittest.TestCase):
    REPORT = """---
id: EN-CORE-001-s-review
artifact-kind: audit-report
status: in-review
created: 2026-01-01
owned-by: EN-CORE-001-s
commit-range: {range}
---

## 总体结论

x

## 处理记录

x
"""

    def test_hex_commit_range_passes(self) -> None:
        files = {**chain(), "stories/S/audit-report.md": self.REPORT.format(range="a1b2c3d..0f9e8d7c")}
        self.assertEqual(codes(run_tree(files)), [])

    def test_non_hex_commit_range_warns(self) -> None:
        files = {**chain(), "stories/S/audit-report.md": self.REPORT.format(range="e4f5g6h..i7j8k9l")}
        self.assertEqual(codes(run_tree(files)), ["COMMIT_RANGE_FORMAT"])


class DependsParsingTests(unittest.TestCase):
    def report(self, *lines: str) -> list:
        body = "## Phase 1: p\n\n" + "\n".join(lines) + "\n"
        return [code for code, _ in mod.plan_report(body)[1]]

    def test_missing_minor_number_is_an_error_not_no_deps(self) -> None:
        body = plan_body(["1.1", "1.2 <- Task 1"])
        self.assertEqual(waves(body), [[["1.1"], ["1.2"]]])
        self.assertEqual([c for c, _ in mod.plan_report(body)[1]], ["DEPENDS_UNPARSED"])

    def test_one_bad_item_keeps_the_conservative_wait(self) -> None:
        body = plan_body(["1.1", "1.2", "1.3 <- Task 1.1, Task two"])
        self.assertEqual(waves(body), [[["1.1"], ["1.2"], ["1.3"]]])

    def test_several_ids_and_notes(self) -> None:
        body = plan_body(["1.1", "1.2", "1.3", "1.4 <- Task 1.1 and 1.2（共享 store.go）"])
        self.assertEqual(waves(body), [[["1.1"], ["1.2"], ["1.3", "1.4"]]])
        self.assertEqual(mod.plan_report(body)[1], [])

    def test_star_bullet_and_bare_line_are_read(self) -> None:
        for line in ("* **depends-on**: none", "depends-on: none"):
            with self.subTest(line=line):
                body = "## Phase 1: p\n\n### Task 1.1: a\n\n### Task 1.2: b\n" + line + "\n"
                self.assertEqual(waves(body), [[["1.1", "1.2"]]])

    def test_prose_mentioning_depends_on_is_ignored(self) -> None:
        body = "## Phase 1: p\n\n### Task 1.1: a\n\n### Task 1.2: b\nThis task has no depends-on: none needed.\n"
        self.assertEqual(waves(body), [[["1.1"], ["1.2"]]])

    def test_duplicate_task_id(self) -> None:
        self.assertIn("TASK_DUPLICATE", self.report("### Task 1.1: a", "### Task 1.1: b"))

    def test_unrecognised_task_heading(self) -> None:
        self.assertIn("TASK_HEAD_INVALID", self.report("### Task 1.1: a", "### Task 2: b"))

    def test_level_four_and_chinese_headings_are_tasks(self) -> None:
        body = "## 阶段 1：p\n\n#### Task 1.1: a\n\n### 任务 1.2：b\n"
        self.assertEqual(waves(body), [[["1.1"], ["1.2"]]])

    def test_no_tasks(self) -> None:
        self.assertEqual(self.report("## nothing here"), ["NO_TASKS"])

    def test_tree_check_warns_on_plan_without_tasks(self) -> None:
        files = edit(chain(), PLAN, "### Task 1.1: t\n", "")
        self.assertIn("PLAN_NO_TASKS", codes(run_tree(files)))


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
