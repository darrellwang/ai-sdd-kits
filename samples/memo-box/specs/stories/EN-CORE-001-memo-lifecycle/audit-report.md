---
id: EN-CORE-001-memo-lifecycle-review
artifact-kind: audit-report
status: done
owned-by: EN-CORE-001-memo-lifecycle
commit-range: a1b2c3d..c2d3e4f
re-review-of: none
created: 2026-07-23
updated: 2026-07-25
---

# 评审报告：任务生命周期核心命令

## 总体结论

**APPROVE**

| 维度 | 结果 | 说明 |
|------|------|------|
| 1. Plan Compliance | ✅ | build-plan.md 三个 Phase 加一个收敛 `[+]` Task 全部完成；AC 映射表 7 条逐条核对通过；偏差账本完整且 D-1 的 SPEC-SPLIT 分级正确 |
| 2. Style Compliance | ✅ | `gofmt -l` 无输出，`go vet` 无告警；哨兵错误 `ErrXxx`、错误包装 `%w`、文档注释均符合 go.md |
| 3. Correctness & Safety | ✅ | 原子写入防损坏；无网络调用、无遥测、无密钥；错误均含上下文 |
| 4. New Tests | ✅ | 26 个测试，覆盖正常/异常/边界（空名、重复、重启、去空白、损坏文件、空列表） |
| 5. Test Results | ✅ | `go test ./... -count=1` 全绿；internal/memo 82.9%、cmd/memobox 83.3%，符合 `specs/acceptance-gates.md` |
| 6. Constitution Compliance | ✅ | C-1 `go.mod` require 块为空；C-2 无 net 导入、无上报；C-3 `Save` 走 tmp+rename 且有 `TestSave_AtomicNoTempLeft`；C-4 首个 Story，无历史水位 |

## AC 逐条核对

| AC-ID | design.md 声明覆盖 | 实测对应测试 | 结论 |
|-------|-------------|--------------|------|
| AC-001 | 是 | `TestStart_CreatesRunningMemo`、`TestRun_StartStopStatusFlow` ✅ | 通过 |
| AC-002 | 是 | `TestStart_AlreadyRunning`、`TestRun_DuplicateStartFails` ✅ | 通过 |
| AC-003 | 是 | `TestStop_Success` ✅ | 通过 |
| AC-004 | 是 | `TestStop_NotFound` ✅ | 通过 |
| AC-005 | 是 | `TestList_SortedByName` ✅ | 通过 |
| AC-006 | 是 | `TestRun_StatusAllEmpty`（含负向断言）✅ | 通过 |
| AC-007 | 是 | `TestLoad_CorruptFile` ✅ | 通过 |

## 规格漂移检查

| 检查项 | 结果 |
|--------|------|
| design.md 的 AC 是否都能在父 ER 中找到来源 | 是（7 条全部来自 EN-CORE-001，无本地新增） |
| ER 的 AC 是否都被本 Story 或其他 Story 认领 | 是（AC-001 ~ AC-007 全部由本 Story 认领） |
| 偏差账本中的 SPEC-SPLIT 是否已闭环 | 是（D-1：design.md 第 4 节已修正为"提前返回引导语，不打印表头"；ER 的 AC-006 已补负向断言，歧义根因消除） |

## 发现清单

### Critical

无

### High

无

### Medium

无

### Low

#### L-1: Duration 显示在跨天任务下可读性一般

- **位置**：`cmd/memobox/main.go:printMemo`
- **维度**：Correctness & Safety（可读性）
- **描述**：`time.Duration.Round(time.Second)` 对超过 24h 的任务输出如 `26h13m0s`，不如 `1d2h` 直观。
- **修复建议**：后续报表 Story 中引入人性化时长格式化，本 Story 不阻塞。

```diff
- fmt.Fprintf(w, "%s\t%s\t%s\n", item.Name, item.Status, item.Duration(time.Now()).Round(time.Second))
+ fmt.Fprintf(w, "%s\t%s\t%s\n", item.Name, item.Status, humanizeDuration(item.Duration(time.Now())))
```

## 讨论项

- 多实例并发写同一状态文件目前无保护（BR 已列为 Out of Scope，附重评触发条件，符合规格纪律）。

## 处理记录

> 严重度门禁：Critical / High 禁止选择"忽略"。本轮无 Critical/High 发现。

| 发现 | 严重度 | 处理方式 | 验证结果 |
|------|--------|----------|----------|
| L-1 | Low | C 忽略 | 理由：不影响正确性，人性化时长属报表能力；已记入 `delivery-notes.md` 第 6 节遗留事项，去向为后续报表 Story |

## 复评闭环

- 本报告是否为复评：否
- 上一轮未闭环项：不适用
