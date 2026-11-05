---
id: EN-CORE-001-memo-lifecycle-summary
artifact-kind: implementation-summary
status: done
owned-by: EN-CORE-001-memo-lifecycle
created: 2026-07-23
updated: 2026-07-25
---

# 实现总结：任务生命周期核心命令

## 1. 交付内容

| 项 | 说明 |
|----|------|
| 变更文件 | `internal/memo/{memo,store,manager}.go`、`cmd/memobox/main.go` + 3 个测试文件 |
| Commit 范围 | `a1b2c3d..c2d3e4f`（7 commits，含 3 个 checkpoint） |
| 测试结果 | 26 passed, 0 failed（`go test ./... -count=1`） |
| 覆盖率 | internal/memo 82.9%，cmd/memobox 83.3%（门槛见 `specs/acceptance-gates.md`，达标） |
| 门槛豁免 | 无 |

## 2. 架构决策

1. **零依赖手写子命令解析**：三个子命令用 switch 即可，引入 CLI 框架违反不可协商条款 C-1。落地与 design.md 决策 1 一致。
2. **原子写入**：`Save` 固定走 tmp + rename（不可协商条款 C-3），`TestSave_AtomicNoTempLeft` 固化该行为。
3. **时钟注入**：`Manager.now` 使 StartedAt/StoppedAt 可精确断言；CLI 层耗时计算仍用真实时钟。

## 3. 偏差记录（Drift）

> 本节是偏差账本的唯一落点。`design.md` 只保存修正后的正确设计，不设偏差小节。

| # | 偏差 | 级别 | 判定依据 | 处置结果 |
|---|------|------|----------|----------|
| D-1 | 空 `status` 的输出：`design.md` 第 4 节原写"`tabwriter` 表格 `NAME STATUS DURATION`；空列表输出引导语"，实现时发现该表述会打印孤立表头，而 ER 的 AC-006 要求"输出包含 inbox empty"的引导 | **SPEC-SPLIT** | 实现符合父 ER 的 AC-006，但与 `design.md` 第 4 节不一致 —— 这不是实现偏离规格，而是**两份规格之间的冲突**。按判定清单，它改变了用户可见输出，因此不可作为 LOCAL 处理 | 暂停实现，与用户确认**以 ER 为准**：修正 `design.md` 第 4 节（明确"提前返回引导语，不打印表头"）；同时回补 ER 的 AC-006 断言"输出中不包含表头 NAME"，消除歧义根因。两份文档均已更新，冲突闭环 |

### 为什么它不是 LOCAL

`sdd-build` 的判定清单第一条是"改变用户可见输出（stdout/stderr 文案、格式、排序）"。空列表从"表头"变为"引导语"正是用户可见输出的变化，把它记成 LOCAL 会绕过"暂停 + 用户批准"这一步。这是本套件最容易被误用的地方，样例在此显式演示正确分级。

## 4. 收敛检查

| AC-ID | 对应测试 | 状态 |
|-------|----------|------|
| AC-001 | `TestStart_CreatesRunningMemo`、`TestRun_StartStopStatusFlow` | ✅ 通过 |
| AC-002 | `TestStart_AlreadyRunning`、`TestRun_DuplicateStartFails` | ✅ 通过 |
| AC-003 | `TestStop_Success` | ✅ 通过 |
| AC-004 | `TestStop_NotFound` | ✅ 通过 |
| AC-005 | `TestList_SortedByName` | ✅ 通过 |
| AC-006 | `TestRun_StatusAllEmpty`（含"不含表头"负向断言） | ✅ 通过 |
| AC-007 | `TestLoad_CorruptFile` | ✅ 通过 |

- 收敛轮次：2（追加 `[+]` Task 数：1）
- 零缺口确认：是

## 5. 踩坑与经验教训

- **坑**：初版 `List` 直接返回 map 遍历结果，测试间歇性失败（Go map 遍历无序）。
  - **解法**：排序后返回切片。
  - **经验**：面向用户的输出必须确定性排序；这类 bug 单测必须断言顺序，不能只看集合相等。
- **坑**：`status` 不带参数且列表为空时，`tabwriter` 会输出孤立表头。
  - **解法**：空列表提前返回引导语。
  - **经验**：表格输出永远先判空。**更重要的经验**：这个问题的根因不在代码，而在 ER 的 AC-006 只写了"输出引导提示"却没说"不要表头"，design.md 于是按自己的理解写了表格。规格的模糊会在下游变成规格之间的冲突——补一条负向断言比修十行代码更值。
- **坑**：收敛循环第 1 轮才发现 AC-006 的测试只做了正向断言。
  - **经验**：AC 有对应测试 ≠ AC 被充分验证；收敛检查要看断言是否覆盖 AC 的全部判定条件。

## 6. 遗留事项

- [ ] 状态文件并发写保护（触发条件：出现真实损坏报告 → 新 ER）
- [ ] `memobox rm <name>` 删除任务（候选 Story）
- [ ] L-1：跨天任务的 Duration 可读性（评审 Low 项，已接受，见 `audit-report.md`）

## 7. 文档同步

- [x] `project.md` 无需更新（范围未变）
- [x] `tech-stack.md` 无需更新（维持零依赖）
- [x] `non-negotiables.md` 无冲突（C-1/C-2/C-3/C-4 均满足）
