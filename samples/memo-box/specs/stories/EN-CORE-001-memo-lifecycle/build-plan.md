---
id: EN-CORE-001-memo-lifecycle-plan
artifact-kind: implementation-plan
status: done
owned-by: EN-CORE-001-memo-lifecycle
created: 2026-07-22
updated: 2026-12-08
---

# 实现计划：memo 生命周期核心命令

> 方法论：TDD（Red → Green → Refactor）。
> Task 状态标记：`[ ]` 未开始 / `[~]` 进行中 / `[x]` 完成 / `[+]` 收敛循环追加。
> 并行标记：`[P]` 表示与同 Phase 内其他 `[P]` Task 无文件冲突。
> `depends-on`（可选，逐 Task）：`Task 1.1, Task 1.3` 或 `none`。不写时，Task 等本 Phase 内排在它前面的所有 Task。用 `validate-specs.py --waves build-plan.md` 查看执行波次。本样例所有 Task 都有文件或数据依赖，按默认顺序执行，因此没有写 `depends-on`。
> 覆盖率门槛：见 `specs/acceptance-gates.md`。
> 本文的 commit SHA 是示意值：样例没有保留独立的 git 历史。它们都是合法、互不重复的十六进制，可以照这个形状回填真实 SHA。
> 交付后的修复不追加到本计划，按快速通道记在 `delivery-notes.md` 第 4 节。

## Phase 1: 领域模型与持久层

- **交付切片**：领域模型可被单测驱动，状态可落盘并跨进程读回
- **优先级**：L-01（MVP 基础，后续 Phase 均依赖）
- **覆盖 AC**：AC-007

### Task 1.1: Memo 模型与 Duration

- [x] **Red**：`manager_test.go:TestDuration_RunningVsStopped`（先失败：Duration 未实现）
- [x] **Green**：实现 `Memo`/`Status`/`Duration`
- [x] **Refactor**：补充文档注释
- **verifies**：AC-001
- **DoD**：`go test ./internal/memo -run TestDuration` 通过；覆盖率符合 `specs/acceptance-gates.md`
- **Commit**：`feat: add memo domain model`（SHA `a1b2c3d`）

### Task 1.2: Store 加载与原子保存

- [x] **Red**：`store_test.go` 5 个测试（缺失文件/往返/建目录/无临时文件残留/损坏文件）
- [x] **Green**：实现 `Store.Load/Save`（tmp + rename）
- [x] **Refactor**：错误信息补上下文
- **verifies**：AC-007
- **DoD**：`go test ./internal/memo -run 'TestLoad|TestSave'` 通过
- **Commit**：`feat: add atomic JSON store`（SHA `b4e5f60`）

**Phase 1 检查点**：`go test ./...` 全绿 → `checkpoint: EN-CORE-001-memo-lifecycle phase-1`（SHA `9c7d8e1`）

## Phase 2: Manager 生命周期逻辑

- **交付切片**：三种生命周期操作在库层面完整可用
- **优先级**：L-01
- **覆盖 AC**：AC-001, AC-002, AC-003, AC-004, AC-005

### Task 2.1: Start 规则

- [x] **Red**：`manager_test.go` Start 相关 5 个测试（创建/去空白/空名/重复/重启）
- [x] **Green**：实现 `Manager.Start` + 注入时钟
- [x] **Refactor**：提取 `strings.TrimSpace` 校验
- **verifies**：AC-001, AC-002
- **DoD**：测试通过，覆盖率符合门槛
- **Commit**：`feat: add manager start with clock injection`（SHA `d0e1f23`）

### Task 2.2: Stop / Status / List 规则

- [x] **Red**：Stop 4 个测试 + Status 4 个 + List 1 个
- [x] **Green**：实现三个方法
- [x] **Refactor**：统一哨兵错误包装格式
- **verifies**：AC-003, AC-004, AC-005
- **DoD**：`go test ./internal/memo` 全部通过
- **Commit**：`feat: add stop/status/list lifecycle rules`（SHA `3a4b5c6`）

**Phase 2 检查点**：全量测试 + 覆盖率（internal/memo 82.9%）→ `checkpoint: ... phase-2`（SHA `6d7e8f9`）

## Phase 3: CLI 薄壳层

- **交付切片**：端到端可演示的三个子命令
- **优先级**：L-01
- **覆盖 AC**：AC-006（其余 AC 在此层做端到端复验）

### Task 3.1: 子命令与输出

- [x] **Red**：`main_test.go` 6 个 CLI 级测试（流程/重复/空列表/未知命令/无参/缺参）
- [x] **Green**：实现 `run` + 三个 `cmd*` 函数（`io.Writer` 注入便于测试）
- [x] **Refactor**：`statePath` 提取，usage 常量
- **verifies**：AC-006
- **DoD**：`go test ./...` 全绿；手动 `go run ./cmd/memobox start demo` 验证
- **Commit**：`feat: add cli start/stop/status commands`（SHA `f1a2b3c`）

**Phase 3 检查点**：`go vet` 无告警、`gofmt -l` 为空 → `checkpoint: ... phase-3`（SHA `0b1c2d3`）

## 收敛循环记录

| 轮次 | 发现的缺口 | 追加 Task | 结果 |
|------|-----------|-----------|------|
| 1 | AC-006 的断言只覆盖"输出含引导语"，未断言"不含表头"，无法证明表头问题已修复 | `[+]` Task 3.2 | 已补齐断言 |
| 2 | 无缺口 | — | 收敛 |

### Task 3.2 `[+]`: 补齐 AC-006 的负向断言

- [x] **Red**：在 `TestRun_StatusAllEmpty` 中追加"输出不含 `NAME`"断言（先失败）
- [x] **Green**：确认空列表提前返回，不进入 tabwriter 分支
- **verifies**：AC-006
- **Commit**：`test: assert empty status prints no header`（SHA `c2d3e4f`）

## 完成定义（Story Level DoD）

- [x] 全部 Task 完成，26 个测试全绿
- [x] 覆盖率符合 `specs/acceptance-gates.md`（internal/memo 82.9%，cmd/memobox 83.3%）
- [x] AC 映射表逐条收敛，零缺口
- [x] `delivery-notes.md` 已生成
- [x] 通过 `sdd-audit`（结论 APPROVE）
