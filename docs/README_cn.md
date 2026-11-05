# 文档索引

> English：[English](./README.md)

SDD Agent Kit 文档默认是英文。有中文版时，文件名在扩展名前加 `_cn`。每篇顶部链到另一种语言。

| 文档 | English | 中文 |
|------|---------|------|
| 快速上手（5 分钟） | [quickstart.md](./quickstart.md) | [quickstart_cn.md](./quickstart_cn.md) |
| 套件总览 | [sdd-kit-overview.md](./sdd-kit-overview.md) | [sdd-kit-overview_cn.md](./sdd-kit-overview_cn.md) |
| 使用指南（Cursor / CodeBuddy / Claude Code / Copilot） | [sdd-kit-usage-guide.md](./sdd-kit-usage-guide.md) | [sdd-kit-usage-guide_cn.md](./sdd-kit-usage-guide_cn.md) |
| Agent 常驻指令 | [../agent/STANDING.md](../agent/STANDING.md) | [../agent/STANDING_cn.md](../agent/STANDING_cn.md) |
| Skill 编写规范 | [skill-authoring-guide.md](./skill-authoring-guide.md) | [skill-authoring-guide_cn.md](./skill-authoring-guide_cn.md) |
| 样例演练 | [sample-walkthrough.md](./sample-walkthrough.md) | [sample-walkthrough_cn.md](./sample-walkthrough_cn.md) |
| 方法取舍说明 | [method-review.md](./method-review.md) | [method-review_cn.md](./method-review_cn.md) |
| 演进笔记 | [evolution-notes.md](./evolution-notes.md) | [evolution-notes_cn.md](./evolution-notes_cn.md) |
| SDD 框架对比（仅中文） | — | [sdd-frameworks-comparison.md](./sdd-frameworks-comparison.md) |

## 建议阅读顺序

1. 总览 → 理解契约、1/N 生命周期与十二个 Skill
2. Agent 常驻指令 → 安装 `agent/`，让会话默认遵守铁律
3. 使用指南 → 在 Cursor / CodeBuddy 安装并跑通 empty-repo / existing-codebase
4. 样例演练 → 对照 `samples/memo-box`
5. 编写规范 → 仅在扩展 Skill 时阅读

## 维护检查

```bash
python3 skills/sdd-check/scripts/check-doc-pairs.py
```

比对英文文档和对应 `_cn` 文件的标题层级。代码块里的标题不计入。层级不一致则失败。
