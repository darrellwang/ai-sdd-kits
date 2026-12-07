---
id: EN-CORE-001-memo-lifecycle-review-r2
artifact-kind: audit-report
status: done
owned-by: EN-CORE-001-memo-lifecycle
commit-range: 1d919d1..aa704c5
re-review-of: EN-CORE-001-memo-lifecycle-review
created: 2026-12-08
updated: 2026-12-08
---

# 评审报告：memo 生命周期核心命令（复评 r2）

> 复评原因：交付后复核发现首轮评审（`audit-report-2026-07-25.md`）漏掉的缺陷，以及 ER 在 2026-11-04 未经审计的原地行为变更。本报告评审快速通道修复提交 `aa704c5`，并核对自首轮评审以来的全部代码。

## 总体结论

**APPROVE_WITH_COMMENTS**

| 维度 | 结果 | 说明 |
|------|------|------|
| 1. Plan Compliance | ✅ | 7 条 AC 逐条核对通过；修复按快速通道登记在 `delivery-notes.md` 第 4 节（含 `unchanged:`），临时文件改法登记为 LOCAL D-2；规格缺口记入第 6 节 |
| 2. Style Compliance | ✅ | `gofmt -l` 无输出，`go vet ./...` 无告警；`usageError` 以 `Error` 结尾、错误以 `%w` 包装，符合 go.md |
| 3. Correctness & Safety | ✅ | `null` / 0 字节 / 非对象内容报 parse 错误并指明路径，不再崩溃；提交失败时原文件不变、无临时文件残留 |
| 4. New Tests | ✅ | 36 个测试（含子测试 56 个）：新增落盘断言、StartedAt 不变、用法错误退出码、CLI 级损坏文件矩阵、rename 失败、文件权限 |
| 5. Test Results | ✅ | `go test ./... -count=1` 全绿；internal/memo 86.8%（manager.go 86.3%、store.go 86.5%），cmd/memobox 91.8%，符合 `specs/acceptance-gates.md` |
| 6. Constitution Compliance | ✅ | C-1 `go.mod` 无 require；C-2 无 net 导入；C-3 由 `TestSave_FailedCommitKeepsOldFile` 守护（对直接写目标文件的实现必然失败）；C-4 水位上升（82.9%→86.8%，83.3%→91.8%） |

## AC 逐条核对

| AC-ID | design.md 声明覆盖 | 实测对应测试 | 结论 |
|-------|-------------|--------------|------|
| AC-001 | 是 | `TestStart_CreatesRunningMemo`、`TestStart_PersistsMemo`、`TestRun_StartStopStatusFlow` ✅ | 通过 |
| AC-002 | 是 | `TestStart_AlreadyRunning`、`TestStart_AlreadyRunningKeepsStartedAt`、`TestRun_DuplicateStartFails` ✅ | 通过 |
| AC-003 | 是 | `TestStop_Success`、`TestStop_PersistsStoppedAt`、`TestRun_StartStopStatusFlow` ✅ | 通过 |
| AC-004 | 是 | `TestStop_NotFound`、`TestRun_StopUnknownWithoutStateFile` ✅ | 通过 |
| AC-005 | 是 | `TestList_SortedByName` ✅ | 通过 |
| AC-006 | 是 | `TestRun_StatusAllEmpty`（含负向断言）✅ | 通过 |
| AC-007 | 是 | `TestLoad_UnreadableContentIsParseError`、`TestRun_UnreadableStateFile` ✅ | 通过 |

## 规格漂移检查

| 检查项 | 结果 |
|--------|------|
| design.md 的 AC 是否都能在父 ER 中找到来源 | 是（7 条全部来自 EN-CORE-001） |
| ER 的 AC 是否都被本 Story 或其他 Story 认领 | 是（AC-001 ~ AC-007 全部由本 Story 认领） |
| 偏差账本中的 SPEC-SPLIT 是否已闭环 | 是（D-1 不变；D-2 为 LOCAL） |
| 首轮评审之后 ER 的变更是否已同步到 design.md | 已补齐：2026-11-04 的"`stop`/`status` 去除首尾空白"此前未进 design.md，现已写入第 4 节（见 M-4） |

## 发现清单

### Critical

无

### High

#### H-1: 状态文件内容为 `null` 时 `start` / `stop` 崩溃

- **位置**：`internal/memo/store.go:Load`
- **维度**：Correctness & Safety
- **描述**：`json.Unmarshal("null")` 把 map 置为 nil 且不报错；随后 `start`/`stop` 写 nil map，`panic: assignment to entry in nil map`；`status` 把它显示成 `inbox empty`，掩盖数据丢失。违反 FR-004"损坏时给出可读错误而非崩溃"与 AC-007。首轮评审漏判。
- **修复**：

```diff
-	memos := map[string]Memo{}
+	var memos map[string]Memo
 	if err := json.Unmarshal(data, &memos); err != nil {
 		return nil, fmt.Errorf("parse store %s: %w", s.path, err)
 	}
+	if memos == nil {
+		return nil, fmt.Errorf("parse store %s: top-level value is not an object", s.path)
+	}
```

### Medium

#### M-1: 子命令缺参 / 多参退出码为 1

- **位置**：`cmd/memobox/main.go:cmdStart/cmdStop/cmdStatus`
- **维度**：Plan Compliance
- **描述**：ER 第 3 节规定用法错误退出码 2，"适用于全部子命令"；实现返回 1，`TestRun_MissingNameArg` 还把 1 固化成了期望。`status a b` 甚至被当作列出全部。修复替换了那条测试，评审确认这不是行为决策（ER 明文规定），按 bug 修复处理成立。
- **修复**：引入 `usageError`，`run` 对它返回 2；`status` 多于 1 个参数时报用法错误。

#### M-2: C-3 的守护测试永远不会失败

- **位置**：`internal/memo/store_test.go:TestSave_AtomicNoTempLeft`
- **维度**：New Tests
- **描述**：只断言 `.tmp` 不存在；直接 `os.WriteFile(path)` 的非原子实现照样通过，违反 `acceptance-gates.md`"不允许永远不会失败的断言"。
- **修复**：`Store.rename` 可注入；`TestSave_FailedCommitKeepsOldFile` 让提交失败，断言原文件字节不变且目录无残留。

#### M-3: 固定临时文件名、无 fsync

- **位置**：`internal/memo/store.go:Save`
- **维度**：Correctness & Safety
- **描述**：两个进程共用 `<path>.tmp`，rename 可能提交交错内容（真正的损坏，而规格只接受"后写覆盖先写"）；没有 fsync，断电可能留下空文件。
- **修复**：同目录 `os.CreateTemp`、`Chmod 0644`、`Sync`，失败时删除临时文件。

#### M-4: ER 在 `done` 状态下被原地加入行为变更

- **位置**：`specs/eng-req/EN-CORE-001/eng-spec.md` 修订记录 2026-11-04
- **维度**：Plan Compliance（流程）
- **描述**：`stop`/`status` 去除首尾空白是用户可见行为变更，应走 `sdd-revise`，实际原地改了 ER，design.md 与评审都没跟上。代码与测试（`TestStop_TrimsWhitespace`、`TestStatus_TrimsWhitespace`）本轮核对无误。
- **修复**：不改写历史；ER 修订记录补记违规，design.md 第 4 节补入该行为，本复评补上审计。

### Low

#### L-1: Duration 显示在跨天 memo 下可读性一般（沿用首轮）

- **位置**：`cmd/memobox/main.go:printMemo`
- **维度**：Correctness & Safety（可读性）
- **描述**：超过 24h 输出如 `26h13m0s`。
- **修复建议**：后续报表 Story 引入人性化时长格式化。

## 讨论项

- AC-007 没有定义"损坏"的范围（`null`、0 字节、非对象 JSON）；实现一律按 parse 错误处理。是否把这些写进 AC，交 `sdd-revise` 决定（已记入 `delivery-notes.md` 第 6 节）。
- 多进程并发写仍无锁，BR 已列为 Out of Scope；M-3 修复后最坏结果是"后写覆盖先写"，与规格声明一致。

## 处理记录

> 严重度门禁：Critical / High 禁止选择"忽略"。

| 发现 | 严重度 | 处理方式 | 验证结果 |
|------|--------|----------|----------|
| H-1 | High | B 手动修复（`aa704c5`） | `TestLoad_UnreadableContentIsParseError/null`、`TestRun_UnreadableStateFile/null/*` 通过；在修复前代码上运行同一测试会 panic |
| M-1 | Medium | B 手动修复（`aa704c5`） | `TestRun_UsageErrorsExit2` 4 个子用例通过；修复前代码上失败 |
| M-2 | Medium | B 手动修复（`aa704c5`） | `TestSave_FailedCommitKeepsOldFile` 通过 |
| M-3 | Medium | B 手动修复（`aa704c5`） | `TestSave_AtomicNoTempLeft`、`TestSave_ReadOnlyDirLeavesNothing`、`TestSave_FileMode` 通过 |
| M-4 | Medium | B 手动修复（文档） | ER 修订记录与 design.md 第 4 节已更新 |
| L-1 | Low | C 忽略 | 理由同首轮：不影响正确性；仍在 `delivery-notes.md` 第 6 节遗留事项 |

## 复评闭环

- 本报告是否为复评：是，复评 `EN-CORE-001-memo-lifecycle-review`（`audit-report-2026-07-25.md`）
- 上一轮未闭环项：L-1（已接受，仍为遗留项）；本轮新发现 H-1、M-1 ~ M-4 均已关闭
