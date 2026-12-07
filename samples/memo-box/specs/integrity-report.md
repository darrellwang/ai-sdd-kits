---
id: analysis-2026-12-08
artifact-kind: integrity-report
status: done
created: 2026-12-08
updated: 2026-12-08
---

# 规格一致性分析报告

> 本报告替换 2026-07-25 的首份报告（`analysis-2026-07-25`，见 git 历史）。首份报告的"扫描文档数 11"与实际不符，"追溯覆盖率 100%"只统计了 FR / ENQ / AC，没有说明 NFR 与成功指标的认领情况，也没有发现 ER 在 2026-11-04 的原地变更。下面的数字都是重跑所得。

## 健康度摘要

| 项 | 数值 |
|----|------|
| 扫描文档数 | 16（`specs/` 下全部 Markdown；2026-07-25 时为 15，本次新增复评报告 1 份） |
| 结构校验 | 0 error / 0 warning / 0 info（`validate-specs.py specs/`） |
| Critical 问题 | 0 |
| High 问题 | 0 |
| 追溯覆盖率（FR → ENQ → AC → 测试） | 4/4 FR、4/4 ENQ、7/7 AC 均有下游认领与测试 |
| 追溯覆盖率（NFR / 成功指标） | BR NFR 2/3 被 ER 认领；ER NFR 有测试的 1/3；成功指标 SC 0/3 有下游认领（见第 3 节 Medium） |
| 结论 | 主链健康；NFR / SC 有已知缺口，流程上有一次已补记的违规 |

## 1. 结构校验结果

```
扫描目录：specs/
结果：0 error / 0 warning / 0 info
结构校验通过。
```

## 2. 覆盖矩阵

覆盖口径：FR 由 ENQ 的 `covers` 认领，ENQ 由 AC 的 `# covers` 认领，AC 由 Story `design.md` 第 5 节认领，测试来自 `delivery-notes.md` 第 4 节并已实跑。

| FR | ENQ | AC | Story | Task | Test | 状态 |
|----|-----|----|-------|------|------|------|
| FR-001 | ENQ-001 | AC-001 | EN-CORE-001-memo-lifecycle | Task 1.1 / 2.1 | `TestStart_CreatesRunningMemo`、`TestStart_PersistsMemo` | ✅ |
| FR-001 | ENQ-001 | AC-002 | EN-CORE-001-memo-lifecycle | Task 2.1 | `TestStart_AlreadyRunning`、`TestStart_AlreadyRunningKeepsStartedAt` | ✅ |
| FR-002 | ENQ-002 | AC-003 | EN-CORE-001-memo-lifecycle | Task 2.2 | `TestStop_Success`、`TestStop_PersistsStoppedAt` | ✅ |
| FR-002 | ENQ-002 | AC-004 | EN-CORE-001-memo-lifecycle | Task 2.2 | `TestStop_NotFound`、`TestRun_StopUnknownWithoutStateFile` | ✅ |
| FR-003 | ENQ-003 | AC-005 | EN-CORE-001-memo-lifecycle | Task 2.2 | `TestList_SortedByName` | ✅ |
| FR-003 | ENQ-003 | AC-006 | EN-CORE-001-memo-lifecycle | Task 3.1 / 3.2 | `TestRun_StatusAllEmpty` | ✅ |
| FR-004 | ENQ-004 | AC-007 | EN-CORE-001-memo-lifecycle | Task 1.2 | `TestLoad_UnreadableContentIsParseError`、`TestRun_UnreadableStateFile` | ✅ |

非功能与成功指标：

| 上游 | 下游认领 | 验证 | 状态 |
|------|----------|------|------|
| BR NFR-001 性能 p95 < 100ms | ER NFR-001 | 无自动化测试或基准 | ⚠️ 未验证 |
| BR NFR-002 数据仅存本地 | ER NFR-002（另加"权限 0644"） | C-2 由评审核对无 net 导入；0644 由 `TestSave_FileMode` 验证 | ✅ |
| BR NFR-003 离线 100% 可用 | 无（ER 的 NFR-003 是"可观测性"，`covers` 为 `—`，编号相同但内容不同） | 零依赖、无网络调用，事实上满足，但无认领 | ⚠️ 未认领 |
| BR SC-001 首次追踪 < 60 秒 | 无 | 发布后度量 | ⚠️ 未认领 |
| BR SC-002 常规命令 < 100ms | 无（与 NFR-001 重复） | 无 | ⚠️ 未认领 |
| BR SC-003 损坏 100% 给出可读错误 | 无显式认领；AC-007 的测试实际覆盖 | `TestRun_UnreadableStateFile` 故障注入 3 类内容 × 4 条命令 | ⚠️ 有测试、无认领 |

## 3. 问题清单

### Critical — ID 断链

无。

### High — 未兑现的承诺

无。全部 FR、ENQ、AC 均有下游认领与测试。

### High — 幽灵需求

无。`design.md` 的 7 条 AC 全部来自 EN-CORE-001，无本地新增。

### Medium — 状态矛盾

无结构性矛盾：BZ-00001 `done` ← EN-CORE-001 `done` ← Story `done`。

流程违规 1 处（已补记）：EN-CORE-001 在 `done` 状态下于 2026-11-04 原地加入"`stop`/`status` 去除首尾空白"，违反 STANDING 硬规则 1。处置：ER 修订记录补记；design.md 第 4 节补入该行为；复评 `EN-CORE-001-memo-lifecycle-review-r2` 核对了代码与测试。

### Medium — NFR / 成功指标缺少认领

- BR NFR-003 没有 ER 认领，ER 的 NFR-003 与它同号不同义，容易误读为已认领。
- SC-001 ~ SC-003 没有任何下游认领；SC-003 实际由 AC-007 的测试覆盖。
- ER NFR-001 没有基准或测试。

建议：`sdd-revise` 为 EN-CORE-001 起一份 delta，给 ER 的 NFR 改号或补 `covers`，并决定 SC 是否需要工程侧认领。`validate-specs.py` 目前只追溯 FR → ENQ → AC，不检查 NFR / SC，这些缺口需要人工核对。

## 4. 其他发现

- **孤儿文档**：无。`audit-report-2026-07-25.md` 是首轮评审，被复评 `re-review-of` 引用。
- **编号复用**：FR / ENQ / AC 编号连续且未复用。NFR 见上：BR 与 ER 各有一套 NFR-001 ~ 003，ER 的 NFR-003 与 BR 的 NFR-003 含义不同。
- **未闭环 SPEC-SPLIT**：无。D-1 已闭环；D-2 为 LOCAL。
- **待 `sdd-revise` 的规格缺口**：2 条，见 `delivery-notes.md` 第 6 节（AC-007 的"损坏"范围；C-3 对临时文件唯一与 fsync 的要求）。

## 5. 建议执行顺序

1. `sdd-revise` PROPOSE：EN-CORE-001 的 NFR 编号与 SC 认领、AC-007 的损坏范围、C-3 的持久性要求（可合并为一份提案）。
2. 归档后重跑本 Skill，确认 NFR / SC 行的状态。
