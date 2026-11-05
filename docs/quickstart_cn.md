# 快速上手（5 分钟）

> SDD Agent Kit 的最短路径。完整说明见 [使用指南](./sdd-kit-usage-guide_cn.md)。
>
> English：[English](./quickstart.md)

## 1. 十个术语

| 术语 | 一句话解释 | 放在哪 |
|------|------------|--------|
| BR（业务需求） | 要什么、为什么，用业务语言写。条目：`FR-*` 功能、`NFR-*` 非功能、`SC-*` 成功标准 | `specs/biz-req/BZ-*/` |
| ER（工程需求） | 系统必须做什么，由 BR 派生。条目：`ENQ-*`，每条 `covers` 一个 FR | `specs/eng-req/EN-*/eng-spec.md` |
| AC `[AC-NNN]` | 一个 Gherkin 场景，判定某条 ENQ 是否达成 | 写在 ER 里 |
| 切片（Story） | 一个实现单元：`design.md` + `build-plan.md`；每个任务 `verifies` 一个 AC | `specs/stories/<id>/` |
| 门禁（Gate） | 覆盖率等阈值，只放一个地方 | `specs/acceptance-gates.md` |
| 不可协商项 | 每次改动都必须遵守的项目规则 | `specs/non-negotiables.md` |
| 偏差（Drift） | 实现时代码偏离了设计：LOCAL（只影响内部）、BEHAVIORAL（需人批准）、SPEC-SPLIT（设计与 ER 冲突） | 该切片的 `delivery-notes.md` |
| 增量（Delta） | `ready` 规格怎么改：ADDED / MODIFIED / REMOVED 条目，归档时合并回去 | `specs/changes/CH-*/` |
| 打分 / 修复 / 澄清 | 给规格打分 / 按打分结果补缺口 / 就歧义最多问 5 个问题 | — |
| 状态 | `draft` → `in-review` → `ready` → `done`（或 `cancelled`） | YAML frontmatter |

## 2. 安装（1 分钟）

```bash
# 在你的业务仓库里（Windows 用 python）
python3 /path/to/ai-sdd-kits/scripts/install.py . --ide cursor --lang cn   # 或 codebuddy / claude / copilot
```

升级时重跑同一条命令。然后在 Agent 对话里说 `Run sdd-init`。

## 3. 选一条路

| 你想要… | 在 Agent 对话里说 | 会走什么 |
|---------|-------------------|----------|
| 在仓库里启用 SDD | `Run sdd-init` | `sdd-init` |
| 做一个新功能 | `生成业务规格：<一句话>` | `sdd-biz` → `sdd-score` → `sdd-derive` → `sdd-slice` → `sdd-build` → `sdd-audit` |
| 改已经 `ready` 的行为 | `提出变更：<一句话>` | `sdd-revise` → slice → build → audit → `sdd-revise` 归档 |
| 给 `ready` 的 ER 加个小功能（≤ 3 个 AC，不动 BR） | `快速变更：<一句话>` | `sdd-revise` 快速模式：一次批准 → build → audit → 归档 |
| 修 bug | 快速通道：修复 + 回归测试，不开新切片 | 按 `sdd-build` 规则，不新增规格 |
| 错别字、格式、只补测试 | 直接改 | 不走 Skill |
| 检查一致性（随时、CI） | `Run sdd-check` | `sdd-check` |

只需问一个问题来选路：**这次改动需要决定行为「应该是什么」，或会让已通过的测试失败吗？** 是 → `sdd-revise`；否 → 快速通道。

## 4. 在样例上试一下（3 分钟）

```bash
python3 skills/sdd-check/scripts/validate-specs.py samples/memo-box/specs
```

然后在 `samples/memo-box/specs/` 里手动追一条链：

1. `biz-req/BZ-00001/…-spec.md` — `FR-001`：`start <name>`
2. `eng-req/EN-CORE-001/eng-spec.md` — `ENQ-001` covers `FR-001`；它的 Gherkin 场景带 `[AC-001]` …
3. `stories/EN-CORE-001-memo-lifecycle/build-plan.md` — Task 1.1 `verifies: AC-001`，并写明对应测试

在副本里断开一条链（比如把 `verifies: AC-001` 改成 `AC-999`）再跑校验：会报 `VERIFIES_BROKEN`，退出码 1。

## 5. 接下来读什么

- [使用指南](./sdd-kit-usage-guide_cn.md) — 所有场景、所有 IDE
- [套件总览](./sdd-kit-overview_cn.md) — 公约与完整生命周期
- [样例演练](./sample-walkthrough_cn.md) — memo-box 样例从头到尾
