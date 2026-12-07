# Documentation index

> 中文：[中文](./README_cn.md)

SDD Agent Kit guides are written in English. A Chinese copy uses the same name with `_cn` before the extension, and each file links to the other language at the top. `sdd-frameworks-comparison.md` and the files under `maintenance/` are in Chinese only.

| Document | English | 中文 |
|----------|---------|------|
| Quickstart (5 minutes) | [quickstart.md](./quickstart.md) | [quickstart_cn.md](./quickstart_cn.md) |
| Kit overview | [sdd-kit-overview.md](./sdd-kit-overview.md) | [sdd-kit-overview_cn.md](./sdd-kit-overview_cn.md) |
| Usage guide (Cursor / CodeBuddy / Claude Code / Copilot) | [sdd-kit-usage-guide.md](./sdd-kit-usage-guide.md) | [sdd-kit-usage-guide_cn.md](./sdd-kit-usage-guide_cn.md) |
| Agent standing instructions | [../agent/STANDING.md](../agent/STANDING.md) | [../agent/STANDING_cn.md](../agent/STANDING_cn.md) |
| Skill authoring | [skill-authoring-guide.md](./skill-authoring-guide.md) | [skill-authoring-guide_cn.md](./skill-authoring-guide_cn.md) |
| Sample walkthrough | [sample-walkthrough.md](./sample-walkthrough.md) | [sample-walkthrough_cn.md](./sample-walkthrough_cn.md) |
| SDD frameworks comparison (中文, background) | — | [sdd-frameworks-comparison.md](./sdd-frameworks-comparison.md) |

## Suggested reading order

1. Overview → covenants, the path of 1 / N, the twelve skills, and the design choices
2. Standing instructions → install `agent/` so every session keeps the hard rules
3. Usage guide → install into Cursor / CodeBuddy and run empty-repo / existing-codebase
4. Sample walkthrough → follow `samples/memo-box`
5. Authoring guide → only when adding a skill

The frameworks comparison is a point-in-time design note. It is not part of the reading order. Design choices live in the overview; the old-name map lives in the usage guide §4.6.

## Maintenance check

```bash
python3 skills/sdd-check/scripts/check-doc-pairs.py
```

Run it from the kit repo root. It compares heading levels of each English doc and its `_cn` copy. Headings inside fenced code blocks are ignored. A mismatch, a `_cn` file with no English original, or finding no pair fails the check.

Maintenance records (Chinese, not part of the reading order) live in [maintenance/](./maintenance/), for example the [2026-12 review and fix plan](./maintenance/2026-12-review-fix-plan.md).
