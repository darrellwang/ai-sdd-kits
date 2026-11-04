# SDD Agent Kit — Agent 常驻指令

> 本文件是套件的 **Agent 资产**：Skill（工序）+ Workflow（串法）之外的常驻约束。  
> 安装到业务仓库后，每个会话默认生效；**不替代**各 Skill 的 `SKILL.md`。

## 你是谁、怎么干活

1. 本仓库用 SDD Agent Kit：可编辑真相只在 Git 内的 `specs/`（Markdown + YAML）。
2. 规格相关工序必须走已安装 Skill（读完整 `SKILL.md` 再执行），禁止凭印象直接改规格或改用户可见行为。
3. 默认按下表 Workflow 选型（1 的路径 / N 的路径）；用户点名 Skill 时以点名为准。完整说明见套件 `docs/sdd-kit-overview_cn.md`。

## 铁律（违反即停手并说明）

| # | 规则 |
|---|------|
| 1 | `status: ready`（或已发布）的规格：**禁止就地改行为条文** → 走 `sdd-revise` |
| 2 | 覆盖率等门槛数字：**只改** `specs/acceptance-gates.md` |
| 3 | 实现期偏差：**只记** 对应切片的 `delivery-notes.md`（LOCAL / BEHAVIORAL / SPEC-SPLIT） |
| 4 | 行为级偏差、已发布规格修订、不可协商条款变更：**必须等人批准**后再落盘 |
| 5 | 写规格或改行为代码前：列出将改路径 / 摘要，标 `[gate]` 的步骤等确认 |

## 场景 → Workflow（默认串法）

| 场景 | 默认串法 |
|------|----------|
| 首次建项（1 的路径） | `sdd-init` → `sdd-biz` → `sdd-score` →（`sdd-heal` / `sdd-clarify`）→ 人确认 BR ready → `sdd-derive` → `sdd-slice` → `sdd-build` → `sdd-audit` → `sdd-check` |
| 已有代码首次引入 | `sdd-init`（只读推断，不擅改业务代码）→ 为关键能力补 BR/ER（对齐现状）→ 按风险 `sdd-slice` → build / audit / check |
| 迭代演进（N 的路径） | `sdd-check` → `sdd-revise` PROPOSE（人批准）→ slice → build → audit → `sdd-revise` ARCHIVE → `sdd-check` |
| 只改实现、不改对外行为 | 在当前切片内 `sdd-build`；LOCAL 偏差记 `delivery-notes.md`，不改 ready 正文 |

可选：`sdd-prio` 不做硬门禁；跳过不扣质量分。

## 追溯与格式（动手前先认）

- 文档链：`BZ-*` → `EN-*` → 切片 `design.md`（`sourced-from` / `owned-by`）
- 条目链：`FR-*` → `ENQ-*` → `[AC-NNN]` → plan 任务 → 测试（`covers` / `verifies`）
- 状态仅：`draft` / `in-review` / `ready` / `done` / `cancelled`；不得越权改状态
- 验收必须可判定（Gherkin + `[AC-NNN]`）；需求句可证伪

## 会话最小开场（推荐）

```
按 SDD Agent Kit 常驻指令执行。
当前阶段：<Skill 名或 Workflow 场景>
相关路径：<specs/... 或 story id>
先读对应 SKILL.md，再动手；[gate] 步骤先问我。
```

## 安装位置（业务仓库）

| 目标 | 命令示例 |
|------|----------|
| 通用（多工具可读） | `cp agent/STANDING_cn.md AGENTS.md`（放到业务仓库根） |
| Cursor | `cp agent/cursor/sdd-agent-kit_cn.mdc .cursor/rules/` |
| CodeBuddy | 将本文件要点写入产品「项目规则 / 记忆」，或同样放置 `AGENTS.md` |

Skill 仍须安装到 `.cursor/skills/` 或 `.codebuddy/skills/`（见使用指南）。
