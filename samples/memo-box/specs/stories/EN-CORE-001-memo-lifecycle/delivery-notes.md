---
id: EN-CORE-001-memo-lifecycle-summary
artifact-kind: implementation-summary
status: done
owned-by: EN-CORE-001-memo-lifecycle
created: 2026-07-23
updated: 2026-12-08
---

# 实现总结：memo 生命周期核心命令

## 1. 交付内容

| 项 | 说明 |
|----|------|
| 变更文件 | `internal/memo/{memo,store,manager}.go`、`cmd/memobox/main.go` + 3 个测试文件 |
| Commit 范围 | `a1b2c3d..c2d3e4f`（9 commits：6 个 Task + 3 个 checkpoint；示意 SHA，见 `build-plan.md` 文首） |
| 测试结果 | 交付时 26 passed；2026-12-08 快速通道修复后 36 passed（含子测试 56），0 failed（`go test ./... -count=1`） |
| 覆盖率 | 交付时 internal/memo 82.9%、cmd/memobox 83.3%；修复后 internal/memo 86.8%（manager.go 86.3%、store.go 86.5%）、cmd/memobox 91.8%（门槛见 `specs/acceptance-gates.md`，达标） |
| 交付后修复 | `1d919d1..aa704c5`（本仓库真实提交，见第 4 节） |
| 门槛豁免 | 无 |

## 2. 架构决策

1. **零依赖手写子命令解析**：三个子命令用 switch 即可，引入 CLI 框架违反不可协商条款 C-1。落地与 design.md 决策 1 一致。
2. **原子写入**：`Save` 走同目录唯一临时文件 + fsync + rename（不可协商条款 C-3）。`TestSave_FailedCommitKeepsOldFile` 让 rename 失败，断言原文件不变且无临时文件残留——非原子实现会让它失败。交付时的守护测试只断言 `.tmp` 不存在，直接写目标文件也能通过，2026-12-08 已替换（见第 4 节）。
3. **时钟注入**：`Manager.now` 使 StartedAt/StoppedAt 可精确断言；CLI 层耗时计算仍用真实时钟。

## 3. 偏差记录（Drift）

> 本节是偏差账本的唯一落点。`design.md` 只保存修正后的正确设计，不设偏差小节。

| # | 偏差 | 级别 | 判定依据 | 处置结果 |
|---|------|------|----------|----------|
| D-1 | 空 `status` 的输出：`design.md` 第 4 节原写"`tabwriter` 表格 `NAME STATUS DURATION`；空列表输出引导语"，实现时发现该表述会打印孤立表头，而 ER 的 AC-006 要求"输出包含 inbox empty"的引导 | **SPEC-SPLIT** | 实现符合父 ER 的 AC-006，但与 `design.md` 第 4 节不一致 —— 这不是实现偏离规格，而是**两份规格之间的冲突**。按判定清单，它改变了用户可见输出，因此不可作为 LOCAL 处理 | 暂停实现，与用户确认**以 ER 为准**：修正 `design.md` 第 4 节（明确"提前返回引导语，不打印表头"）；同时回补 ER 的 AC-006 断言"输出中不包含表头 NAME"，消除歧义根因。两份文档均已更新，冲突闭环 |

| D-2 | `Store.Save` 的临时文件：由固定名 `<path>.tmp` 改为同目录 `os.CreateTemp` 唯一命名，写后 `Chmod 0644` + `Sync`，失败时删除临时文件（2026-12-08，`aa704c5`） | **LOCAL** | 不改变任何输出、退出码、接口或状态文件格式；只消除两个进程共用同一临时文件导致"交错内容"的路径，并补上断电后的持久性 | 已实施；`design.md` 决策 2 已改为当前设计 |

### 为什么它不是 LOCAL

`sdd-build` 的判定清单第一条是"改变用户可见输出（stdout/stderr 文案、格式、排序）"。空列表从"表头"变为"引导语"正是用户可见输出的变化，把它记成 LOCAL 会绕过"暂停 + 用户批准"这一步。这是本套件最容易被误用的地方，样例在此显式演示正确分级。

## 4. 收敛检查

| AC-ID | 对应测试 | 状态 |
|-------|----------|------|
| AC-001 | `TestStart_CreatesRunningMemo`、`TestRun_StartStopStatusFlow`；`TestStart_PersistsMemo`（补"状态文件中记录"断言） | ✅ 通过 |
| AC-002 | `TestStart_AlreadyRunning`、`TestRun_DuplicateStartFails`；`TestStart_AlreadyRunningKeepsStartedAt`（先推进时钟再断言 StartedAt 不变） | ✅ 通过 |
| AC-003 | `TestStop_Success`；`TestStop_PersistsStoppedAt`（补"状态文件中记录"断言） | ✅ 通过 |
| AC-004 | `TestStop_NotFound`；`TestRun_StopUnknownWithoutStateFile`（CLI 级，断言退出码 1） | ✅ 通过 |
| AC-005 | `TestList_SortedByName` | ✅ 通过 |
| AC-006 | `TestRun_StatusAllEmpty`（含"不含表头"负向断言） | ✅ 通过 |
| AC-007 | `TestLoad_UnreadableContentIsParseError`（原 `TestLoad_CorruptFile`，新增断言错误含路径） | ✅ 通过 |
| AC-007 | `TestLoad_UnreadableContentIsParseError/null`、`TestRun_UnreadableStateFile`（regression，fix `aa704c5`；unchanged: AC-001, AC-002, AC-003, AC-004, AC-005, AC-006）——内容为 `null` 时原实现不报错，`start`/`stop` 写 nil map 崩溃 | ✅ 通过 |
| ER 第 3 节错误契约 | `TestRun_UsageErrorsExit2`（regression，fix `aa704c5`；unchanged: AC-001 ~ AC-007）——子命令缺参/多参原先退出码 1，ER 规定用法错误为 2 且"适用于全部子命令" | ✅ 通过 |

- 收敛轮次：2（追加 `[+]` Task 数：1）
- 零缺口确认：是

> 2026-12-08 快速通道说明：
> - 上表两条 regression 行是交付后的 bug 修复。`TestRun_UsageErrorsExit2` 替换了原来的 `TestRun_MissingNameArg`，后者把与 ER 第 3 节相矛盾的退出码 1 固化成了期望。"改坏一个通过的测试"本应转 `sdd-revise`；这里不需要决定行为应该是什么（ER 明文写着 2），所以按 bug 修复处理，并在复评 r2 中列为 M-1 供评审确认。
> - AC-001/002/003/004 新增的测试只补断言，不改行为。

## 5. 踩坑与经验教训

- **坑**：初版 `List` 直接返回 map 遍历结果，测试间歇性失败（Go map 遍历无序）。
  - **解法**：排序后返回切片。
  - **经验**：面向用户的输出必须确定性排序；这类 bug 单测必须断言顺序，不能只看集合相等。
- **坑**：`status` 不带参数且列表为空时，`tabwriter` 会输出孤立表头。
  - **解法**：空列表提前返回引导语。
  - **经验**：表格输出永远先判空。**更重要的经验**：这个问题的根因不在代码，而在 ER 的 AC-006 只写了"输出引导提示"却没说"不要表头"，design.md 于是按自己的理解写了表格。规格的模糊会在下游变成规格之间的冲突——补一条负向断言比修十行代码更值。
- **坑**：收敛循环第 1 轮才发现 AC-006 的测试只做了正向断言。
  - **经验**：AC 有对应测试 ≠ AC 被充分验证；收敛检查要看断言是否覆盖 AC 的全部判定条件。

- **坑**（2026-12-08 复核）：C-3 的守护测试只断言"临时文件不存在"，把 `Save` 换成直接写目标文件照样通过。
  - **解法**：注入 `rename` 让提交失败，断言原文件不变。
  - **经验**：守护测试要先证明它能失败——拿一个违规实现跑一遍。
- **坑**（2026-12-08 复核）：JSON `null` 能被 `json.Unmarshal` 解成 nil map 且不报错，"损坏文件"测试只覆盖了语法错误。
  - **经验**：边界输入按"语法错误 / 合法但类型不对 / 空"三类各测一条。

## 6. 遗留事项

- [ ] 状态文件并发写保护（触发条件：出现真实损坏报告 → 新 ER）
- [ ] `memobox rm <name>` 删除 memo（候选 Story）
- [ ] L-1：跨天 memo 的 Duration 可读性（评审 Low 项，已接受，见 `audit-report.md`）
- [ ] spec gap: AC-007 未定义"损坏"的范围——`null`、0 字节、非对象 JSON 现在一律报 parse 错误并指明路径（fixed in `aa704c5`, test `TestLoad_UnreadableContentIsParseError`、`TestRun_UnreadableStateFile`）→ sdd-revise
- [ ] spec gap: C-3 / ENQ-004 只写了"tmp + rename"，没有要求临时文件唯一与 fsync（fixed in `aa704c5`, test `TestSave_FailedCommitKeepsOldFile`）→ sdd-revise
- [ ] 流程：ER 于 2026-11-04 在 `done` 状态下原地加入"`stop`/`status` 去除首尾空白"（违反 STANDING 硬规则 1）。已在 ER 修订记录补记，复评 r2 已核对代码与测试（`TestStop_TrimsWhitespace`、`TestStatus_TrimsWhitespace`）；后续行为变更一律走 `sdd-revise`

## 7. 文档同步

- [x] `project.md` 无需更新（范围未变）
- [x] `tech-stack.md` 无需更新（维持零依赖）
- [x] `non-negotiables.md` 无冲突（C-1/C-2/C-3/C-4 均满足）
