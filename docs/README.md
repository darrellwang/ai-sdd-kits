# Documentation index

> 中文：[中文](./README_cn.md)

SDD Agent Kit docs are English by default. A Chinese copy, when it exists, uses the same name with `_cn` before the extension. Each file links to the other language at the top.

| Document | English | 中文 |
|----------|---------|------|
| Quickstart (5 minutes) | [quickstart.md](./quickstart.md) | [quickstart_cn.md](./quickstart_cn.md) |
| Kit overview | [sdd-kit-overview.md](./sdd-kit-overview.md) | [sdd-kit-overview_cn.md](./sdd-kit-overview_cn.md) |
| Usage guide (Cursor / CodeBuddy / Claude Code / Copilot) | [sdd-kit-usage-guide.md](./sdd-kit-usage-guide.md) | [sdd-kit-usage-guide_cn.md](./sdd-kit-usage-guide_cn.md) |
| Agent standing instructions | [../agent/STANDING.md](../agent/STANDING.md) | [../agent/STANDING_cn.md](../agent/STANDING_cn.md) |
| Skill authoring | [skill-authoring-guide.md](./skill-authoring-guide.md) | [skill-authoring-guide_cn.md](./skill-authoring-guide_cn.md) |
| Sample walkthrough | [sample-walkthrough.md](./sample-walkthrough.md) | [sample-walkthrough_cn.md](./sample-walkthrough_cn.md) |
| Method review | [method-review.md](./method-review.md) | [method-review_cn.md](./method-review_cn.md) |
| Evolution notes | [evolution-notes.md](./evolution-notes.md) | [evolution-notes_cn.md](./evolution-notes_cn.md) |
| SDD frameworks comparison (中文) | — | [sdd-frameworks-comparison.md](./sdd-frameworks-comparison.md) |

## Suggested reading order

1. Overview → covenants, the path of 1 / N, and the twelve skills
2. Standing instructions → install `agent/` so every session keeps the hard rules
3. Usage guide → install into Cursor / CodeBuddy and run empty-repo / existing-codebase
4. Sample walkthrough → follow `samples/memo-box`
5. Authoring guide → only when adding a skill

## Maintenance check

```bash
python3 skills/sdd-check/scripts/check-doc-pairs.py
```

Compares heading levels of each English doc and its `_cn` copy. Headings inside fenced code blocks are ignored. A mismatch fails the check.
