# SDD Agent Kit — 总览

> SDD Agent Kit（仓库与插件名 `ai-sdd-kits`）是一套面向 AI IDE 的规格驱动开发（SDD）Agent 技能套件：规格进仓库、追溯可计算、实现走切片、变更走差分。
>
> 套件版本：**2.1**（2026-12-08；唯一来源 `.claude-plugin/plugin.json`，变更见 [CHANGELOG](../CHANGELOG.md)）· English：[English](./sdd-kit-overview.md)

## 这套模板解决什么问题

多人 + Agent 共同改同一代码库时，常见失败模式是：

1. 行为改在代码里，规格事后补或不补；
2. 同一门槛数字散落在多处，渐渐漂移；
3. 评审靠感觉，缺少与验收条目的硬对应。

SDD Agent Kit 把「可编辑真相」收敛到 Git 内的 Markdown/YAML，并用可执行校验脚本盯住结构与链路。

## 工作契约（Covenant）

下列约定用 `CV1`…`CV7` 标识（CV 即 covenant「契约」；本套件自有编号；`sdd-score` 评分细则里的 `C1`… 是评分维度，与契约无关）。违反时，评审应按 Critical 处理或阻断合并。

| ID | 约定 | 落地方式 |
|----|------|----------|
| CV1 | 规格以纯文本存于仓库 | `specs/` 下的 Markdown + YAML frontmatter；不在外部 Wiki/工单里维护「主规格」 |
| CV2 | 权威只存一处 | 门槛只在 `acceptance-gates.md`；偏差只在 `delivery-notes.md` |
| CV3 | 条目可判定，并由测试证明 | 需求句可证伪；验收用 Gherkin + `[AC-NNN]`；每个 AC 都通过 `verifies` 链到测试 |
| CV4 | 追溯可机器计算，格式锁定 | `sourced-from` / `owned-by` + `covers` / `verifies`；模板字段与任务勾选符固定；由 `validate-specs.py` 校验 |
| CV5 | 已发布规格只能通过增量修改 | 状态仅 `draft` / `in-review` / `ready` / `done` / `cancelled`；进入 `ready` 后，行为变更一律走 `sdd-revise`（ADDED / MODIFIED / REMOVED，归档时合并） |
| CV6 | 人在标明的关口做决定 | 步骤标 `[auto]`（可自动）或 `[gate]`（需人拍板）；落盘前确认；行为级偏差与已发布规格修订需批准 |
| CV7 | 流程与风险成正比 | 修 bug、行为不变的改动走快速通道；只有在决定或改变行为时才走完整链路 |

## 资产怎么组织

| 资产 | 作用 | 说明 |
|------|------|------|
| Skill | 教 Agent 完成单一工序 | `skills/<name>/` |
| Workflow | 多个 Skill 串成交付路径 | 见下方「完整生命周期」 |
| Agent | Skill + Workflow + 常驻指令 | `agent/STANDING_cn.md`（及 IDE 适配） |

Skill 装载顺序：**Index**（扫 name/description）→ **Load**（读完整 `SKILL.md`）→ **Run**（按需打开 templates/scripts）。

Skill 目录约定：

```
<skill-name>/
├── SKILL.md       # 工序指令
├── skill.yaml     # 版本与依赖元数据
├── README.md      # 给人看的说明
├── templates/
├── references/
└── scripts/
```

### Agent 常驻指令

常驻指令约束**每个会话默认怎么选 Workflow、何时停手**；不替代各 Skill 正文。

| 文件 | 用途 |
|------|------|
| `agent/STANDING_cn.md` | 中文正文（可复制为业务仓库根 `AGENTS.md`） |
| `agent/cursor/sdd-agent-kit_cn.mdc` | Cursor 项目规则（`alwaysApply`）—— `AGENTS.md` 的替代方案，不要叠加 |
| `agent/STANDING.md` | English |

装进业务仓库：

```bash
python3 scripts/install.py /path/to/app --ide cursor --lang cn   # cursor | codebuddy | claude | copilot
```

常驻指令写进 `AGENTS.md` 的一个受管块（所有支持的工具都读它，是唯一来源）。Cursor 规则只是给没有 `AGENTS.md` 的仓库的替代方案，二选一，不要同时装。

## 十二个 Skill

### 工程 Workflow

| Skill | 干什么 | 典型触发 | 产出 |
|-------|--------|----------|------|
| `sdd-init` | 建账本骨架与基线文档 | `Run sdd-init` | `specs/` 基线 |
| `sdd-derive` | 业务规格 → 工程规格 | `Derive eng-req from biz-req` | `specs/eng-req/EN-*/eng-spec.md` |
| `sdd-slice` | 打开工作切片 | `Run sdd-slice` | `design.md` + `build-plan.md` |
| `sdd-build` | 按 TDD 实现切片 | `Run sdd-build for <id>` | 代码 + `delivery-notes.md` |
| `sdd-audit` | 六维审计（含不可协商条款） | `Run sdd-audit` | `audit-report.md` |
| `sdd-revise` | 已发布规格的差分演进 | `Run sdd-revise` | `specs/changes/CH-*/` |
| `sdd-check` | 全账本一致性体检 | `Run sdd-check` | `integrity-report.md` |

### 业务规格侧

| Skill | 干什么 | 典型触发 |
|-------|--------|----------|
| `sdd-biz` | 起草业务规格（默认草稿优先） | `生成业务规格：…` |
| `sdd-score` | 多维评分门禁 | `评估规格质量 <path>` |
| `sdd-heal` | 按评分缺口修复 BR/ER | `改进规格 <path>` |
| `sdd-clarify` | 歧义分类与澄清（分类法唯一源） | `澄清规格 <path>` |
| `sdd-prio` | 可选投入优先级 Band-A…F | `评定优先级 <path>` |

`sdd-init` 会按技术栈复制 `code-style-guide/`（general / go / java / python / csharp / rust / typescript / react）。

## 完整生命周期

整条链路只有一件事：**先把可判定的规格写进仓库，再按规格切片实现；已发布规格改行为必须走差分。**

### 首次建项（1 的路径）

业务侧把「要什么」收到 `ready`；工程侧从骨架与 BR 派生 ER，再切片实现与审计。

```
sdd-init
  （骨架 / 不可协商条款 / 门槛）
      │
      ▼
┌──────────── 业务侧 ────────────┐
│                                │
│  sdd-biz（草稿优先）            │
│      │                         │
│      ▼                         │
│  sdd-score                    │
│      │过线          │未过线     │
│      │              ▼          │
│      │         sdd-heal /     │
│      │         sdd-clarify ───┘（可多轮）
│      ▼
│  人确认 → BR ready
│  （可选：sdd-prio）
└────────────┬───────────────────┘
             ▼
┌──────────── 工程侧 ────────────┐
│  sdd-derive（BR→ER）           │
│      │                         │
│      ▼                         │
│  sdd-slice（design + plan）    │
│      │                         │
│      ▼                         │
│  sdd-build（TDD）              │
│      │                         │
│      ▼                         │
│  sdd-audit（六维）             │
│      │                         │
│      ▼                         │
│  sdd-check（体检）             │
└────────────────────────────────┘
```

要点：

1. `sdd-init` 先搭 `specs/` 骨架；BR 在骨架上生长，ER 从已 `ready` 的 BR 派生。
2. 评分未过线则 `sdd-heal` / `sdd-clarify` 回环，直到人确认 BR `ready`。
3. 实现只认切片里的设计与验收；偏差记 `delivery-notes.md`。

已有代码库首次引入：仍先 `sdd-init`（只读推断）→ 为关键能力补 BR/ER（对齐现状）→ 按风险开切片 → 同上 build / audit / check。细节见 [使用指南](./sdd-kit-usage-guide_cn.md)。

### 迭代演进（N 的路径）

规格已 `ready` / `done` 后，行为变更走差分，不就地改正文。

```
sdd-check
  （体检：漂移 / 断链 / 缺口）
      │
      ▼
sdd-revise  PROPOSE
  （proposal + deltas）
      │
      │ ──人批准──→
      ▼
sdd-slice（design + plan）
      │
      ▼
sdd-build（TDD）
      │
      ▼
sdd-audit（六维）
      │
      ▼
sdd-revise  ARCHIVE
  （dry-run → 确定性合并 → 归档）
      │
      ▼
sdd-check
  （复查：零 Critical）
```

**已 `ready` 的规格禁止就地改行为**；行为变更只走 `sdd-revise` 的 delta。

### 横切能力（随时可用）

| Skill | 用途 |
|-------|------|
| `sdd-check` | 全账本结构与追溯体检（亦可单独跑校验脚本） |
| `sdd-clarify` | 定稿前深度歧义扫描 |
| `sdd-prio` | 投入优先级 Band-A…F（可选，非硬门禁） |
| `sdd-heal` | 按评分缺口修复 BR / ER |

### 阶段速查

| 域 | Skill | 做什么 |
|----|-------|--------|
| 业务 | `sdd-biz` | 起草 BR（FR / NFR / 成功标准） |
| 业务 | `sdd-score` | 多维评分门禁 |
| 业务 | `sdd-heal` / `sdd-clarify` | 补齐缺口或消歧 |
| 工程 | `sdd-init` | 建账本骨架（empty-repo / existing-codebase） |
| 工程 | `sdd-derive` | BR → ER（`EN-*` + `[AC-NNN]`） |
| 工程 | `sdd-slice` | `design.md` + `build-plan.md` |
| 工程 | `sdd-build` | TDD 实现 + `delivery-notes.md` |
| 工程 | `sdd-audit` | 六维审计（含不可协商条款） |
| 演进 | `sdd-revise` | 已发布规格的 delta 提案与归档合并 |
| 横切 | `sdd-check` | 一致性体检 |

### 追溯模型

文档级：

```
BZ-##### ──sourced-from──→ EN-<DOM>-NNN ──sourced-from──→ 切片 design.md
                                              └─owned-by─ plan / delivery-notes / audit-report
```

条目级：

```
FR-NNN ──covers──→ ENQ-NNN ──covers──→ [AC-NNN] ──verifies──→ 计划任务 ──→ 测试
```

## 结构校验

```bash
python3 skills/sdd-check/scripts/validate-specs.py specs/
# 0=通过  1=有 error  2=用法错误
```

## 安装

一条命令见 [快速上手](./quickstart_cn.md)。各 IDE 路径、手动复制、以及哪些文件该提交，见 [使用指南](./sdd-kit-usage-guide_cn.md) §2。逐步对照样例见 [样例演练](./sample-walkthrough_cn.md)。

## 仓库布局

```
ai-sdd-kits/
├── skills/                 # 12 个 Skill
├── agent/                  # Agent 常驻指令（STANDING + Cursor rule）
├── samples/memo-box/       # 本地备忘收件箱 CLI 样例
└── docs/                   # 英文版配 *_cn.md 中文版
```

## 设计取舍

### 坚持的

| 取舍 | 理由 |
|------|------|
| 规格与代码同仓 | 避免双源真相 |
| 条目级 ID + 机器校验 | 「有没有测到」可回答 |
| 已发布规格走 delta | 防止静默改写破坏下游追溯 |
| 偏差账本单点（`delivery-notes.md`） | 设计文档保持「应然」，账本保持「实然」 |
| 人拍板门禁 | Agent 速度快，决策责任仍在人 |

### 明确不做的

| 不做 | 理由 |
|------|------|
| 绑定单一云厂商或 IDE 品牌 | 模板应可移植 |
| 把优先级评分设为硬门禁 | `sdd-prio` 可选，跳过不扣质量分 |
| 在多个文件复制覆盖率数字 | 一律引用 `acceptance-gates.md` |
| 就地编辑 `ready` 行为条文 | 必须 `sdd-revise` |

### 与同类工具的相对位置

| 能力 | 本套件 | 常见清单式规格套件 |
|------|--------|-------------------|
| 结构校验脚本 | 有（零依赖） | 有的有、有的靠人工 |
| 发布后变更协议 | delta + 归档合并 | 常依赖手工改文 |
| 实现期漂移分级 | LOCAL / BEHAVIORAL / SPEC-SPLIT | 常只有「记一笔」 |
| 样例域 | 备忘收件箱 CLI | 多为任务/待办演示 |

这是本仓库选择的可执行纪律。某一天和其他框架的对照见 [框架对比](./sdd-frameworks-comparison.md)（背景材料，不在阅读顺序里）。
