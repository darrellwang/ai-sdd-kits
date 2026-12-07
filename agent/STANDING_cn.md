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
| **快速变更**：在一个 `ready` 的 ER 内加小功能（新增或修改 ≤ 3 个 AC，不动 BR，不涉及不可协商项 / 技术栈 / 门禁，一个 Story） | `sdd-revise` 快速模式：提案 + delta + 精简 Story 一次完成，**只批准一次** → build → audit → ARCHIVE |
| 只改实现、不改对外行为 | 在当前切片内 `sdd-build`；LOCAL 偏差记 `delivery-notes.md`，不改 ready 正文 |
| **快速通道 — 修 bug**：代码违背已有 AC | 不开新切片。认领该 AC 的 Story 未完成 → 在该切片内用 `sdd-build` 修；已 `done` → 先列出这次修复必须保持不变的 AC，再修复 + 回归测试，把测试、修复提交和不变 AC 一起补进该 Story `delivery-notes.md` 的收敛检查表（§4）。还没有 Story 认领该 AC → 属于未实现范围 → `sdd-slice` |
| **快速通道 — 规格未覆盖的明显缺陷**（崩溃、卡死、丢数据、安全漏洞） | 修复 + 回归测试；把规格缺口记为最相关 Story `delivery-notes.md` §6 遗留项中的未完成条目（还没有 Story 时写在提交信息里），由 `sdd-check` 提示后走 `sdd-revise` 补 AC |
| 需要决定行为「应该是什么」、会让已通过的测试失败、或与 ready 正文矛盾的修复 | 不算修 bug，是行为变更 → `sdd-revise` |
| **快速通道 — 行为不变**：错别字、格式、注释、只补测试 | 直接改，不走流程 |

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
| 推荐 | `python3 <kit>/scripts/install.py . --ide <cursor\|codebuddy\|claude\|copilot> --lang cn` —— 安装 Skill，并在 `AGENTS.md` 写入受管块；升级时重跑 |
| 手动 | 把本文件复制到业务仓库根目录，命名为 `AGENTS.md`；Claude Code 还需在 `CLAUDE.md` 中写一行 `@AGENTS.md` |
| 不想要 `AGENTS.md` 的 Cursor 仓库（仅限手动安装） | 把 `agent/cursor/sdd-agent-kit_cn.mdc` 放进 `.cursor/rules/` —— **代替** `AGENTS.md`，不要两者都装。`install.py` 总会写 `AGENTS.md`，因此会删除这条规则 |

规则只放一处：所有支持的工具都会读 `AGENTS.md`，再放一份就会被加载两次。
