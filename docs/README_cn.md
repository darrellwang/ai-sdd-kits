# 文档索引

> English：[English](./README.md)

SDD Agent Kit 的指南以英文撰写。中文版文件名在扩展名前加 `_cn`，每篇顶部链到另一种语言。`sdd-frameworks-comparison.md` 与 `maintenance/` 下的文件只有中文。

| 文档 | English | 中文 |
|------|---------|------|
| 快速上手（5 分钟） | [quickstart.md](./quickstart.md) | [quickstart_cn.md](./quickstart_cn.md) |
| 套件总览 | [sdd-kit-overview.md](./sdd-kit-overview.md) | [sdd-kit-overview_cn.md](./sdd-kit-overview_cn.md) |
| 使用指南（Cursor / CodeBuddy / Claude Code / Copilot） | [sdd-kit-usage-guide.md](./sdd-kit-usage-guide.md) | [sdd-kit-usage-guide_cn.md](./sdd-kit-usage-guide_cn.md) |
| Agent 常驻指令 | [../agent/STANDING.md](../agent/STANDING.md) | [../agent/STANDING_cn.md](../agent/STANDING_cn.md) |
| Skill 编写规范 | [skill-authoring-guide.md](./skill-authoring-guide.md) | [skill-authoring-guide_cn.md](./skill-authoring-guide_cn.md) |
| 样例演练 | [sample-walkthrough.md](./sample-walkthrough.md) | [sample-walkthrough_cn.md](./sample-walkthrough_cn.md) |
| SDD 框架对比（仅中文，背景材料） | — | [sdd-frameworks-comparison.md](./sdd-frameworks-comparison.md) |

## 建议阅读顺序

1. 总览 → 理解契约、1/N 生命周期、十二个 Skill，以及设计取舍
2. Agent 常驻指令 → 安装 `agent/`，让会话默认遵守铁律
3. 使用指南 → 在 Cursor / CodeBuddy 安装并跑通 empty-repo / existing-codebase
4. 样例演练 → 对照 `samples/memo-box`
5. 编写规范 → 仅在扩展 Skill 时阅读

框架对比是某一天的选型备忘，不在阅读顺序里。设计取舍在总览里；旧名对照表在使用指南 §4.6。

## 维护检查

```bash
python3 skills/sdd-check/scripts/check-doc-pairs.py
```

在套件仓库根目录运行。比对英文文档和对应 `_cn` 文件的标题层级。代码块里的标题不计入。层级不一致、`_cn` 文件缺少英文原件、或一对都没找到，都会失败。

维护记录（中文，不在阅读顺序里）放在 [maintenance/](./maintenance/)，例如 [2026-12 全量复核与修复计划](./maintenance/2026-12-review-fix-plan.md)。
