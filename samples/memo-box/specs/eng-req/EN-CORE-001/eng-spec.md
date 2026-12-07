---
id: EN-CORE-001
artifact-kind: engineering-requirement
status: done
sourced-from: BZ-00001
created: 2026-07-20
updated: 2026-12-08
---

# EN-CORE-001: memo 生命周期核心命令

## 1. 工程目标

实现 BZ-00001 的 FR-001 ~ FR-004：提供 `start` / `stop` / `status` 三个子命令，完成 memo 的创建、状态流转与查询，并以本地 JSON 文件作为唯一持久化存储。

## 2. 范围

### In Scope

- `internal/memo` 领域包：Memo 模型、Store 持久层、Manager 生命周期逻辑
- `cmd/memobox` CLI 层：子命令解析与人类可读输出
- 单元测试与 CLI 级测试

### Out of Scope

- 文件锁与多进程并发写（对应 BR 的 Out of Scope，触发后另立 ER）
- 耗时报表与导出

## 3. 技术约束

| 约束 | 说明 |
|------|------|
| 技术栈 | 遵循 `specs/tech-stack.md`（Go ≥1.22，仅标准库） |
| 不可协商条款 | 遵循 `specs/non-negotiables.md`：C-1 零依赖、C-2 数据不出本机、C-3 原子写入 |
| 持久化 | 单 JSON 文件，原子写入（tmp + rename）。不支持多进程并发写（见 Out of Scope） |
| 输出 | `text/tabwriter` 对齐表格；错误输出到 stderr，退出码非零 |
| 错误契约 | 哨兵错误（`ErrEmptyName`/`ErrMemoNotFound`/`ErrAlreadyRunning`/`ErrNotRunning`）以 `%w` 包装；CLI 层输出 `error: <msg>` 并以退出码 1 结束；用法错误退出码 2。**适用于全部子命令。** |

## 4. 功能规格

| ENQ-ID | covers | 触发/输入 | 处理 | 输出 | 异常路径 |
|--------|--------|-----------|------|------|----------|
| ENQ-001 | FR-001 | `start <name>`，备忘名去除首尾空白 | 不存在则创建为 running 并记录 StartedAt；已 stopped 则重启（重置 StartedAt、清空 StoppedAt） | `started "<name>" at <RFC3339>` | 已 running → `memo already running`；空名字 → `memo name cannot be empty` |
| ENQ-002 | FR-002 | `stop <name>`，备忘名去除首尾空白 | 置 stopped，记录 StoppedAt，计算本次耗时 | `stopped "<name>" after <duration>` | 不存在 → `memo not found`；非 running → `memo not running`；空名字 → `memo name cannot be empty` |
| ENQ-003 | FR-003 | `status [name]`，指定名称时去除首尾空白 | 带名字输出单行；不带名字输出全部，**按名称字典序** | 表格 `NAME/STATUS/DURATION`；空列表输出引导语 | 空名字 → `memo name cannot be empty`；指定备忘不存在 → `memo not found` |
| ENQ-004 | FR-004 | 任意命令的状态读写 | JSON 单文件；写入走 tmp + `os.Rename`；目录不存在时创建 | 状态文件 `$MEMOBOX_HOME/memos.json` | 文件损坏 → parse 错误并指明文件路径 |

### 需求陈述（EARS）

- 当对已处于 running 的备忘执行 start 时，系统必须拒绝并返回 `memo already running`，且不修改其 StartedAt。（ENQ-001）
- 如果状态文件内容无法解析为 JSON，则系统必须以退出码 1 结束，并在错误信息中输出状态文件路径。（ENQ-004）
- 在写入状态文件期间，系统必须先写临时文件再 rename，不得就地覆盖目标文件。（ENQ-004，不可协商条款 C-3）

## 5. 非功能规格

| NFR-ID | covers | 类别 | 要求 |
|--------|--------|------|------|
| NFR-001 | NFR-001 | 性能 | 常规命令 p95 < 100ms |
| NFR-002 | NFR-002 | 安全 | 不联网、不采集遥测；状态文件权限 0644 |
| NFR-003 | — | 可观测性 | 错误信息含上下文；状态文件损坏时报 parse 错误并指明文件路径 |

## 6. 验收标准（Gherkin）

```gherkin
Feature: memo 生命周期核心命令

  # covers: ENQ-001
  Scenario: [AC-001] 首次开始 memo
    Given 状态文件不存在
    When 执行 "memobox start buy-milk"
    Then 退出码为 0，输出包含 "started \"buy-milk\""
    And 状态文件中该 memo 为 running 且记录 StartedAt

  # covers: ENQ-001
  Scenario: [AC-002] 重复开始同名 memo 被拒绝
    Given memo "buy-milk" 处于 running
    When 执行 "memobox start buy-milk"
    Then 退出码为 1，错误输出包含 "already running"
    And 状态文件中该 memo 的 StartedAt 不变

  # covers: ENQ-002
  Scenario: [AC-003] 停止运行中的 memo
    Given memo "buy-milk" 处于 running
    When 执行 "memobox stop buy-milk"
    Then 退出码为 0，输出包含 "stopped"
    And 状态文件中该 memo 为 stopped 且记录 StoppedAt

  # covers: ENQ-002
  Scenario: [AC-004] 停止不存在的 memo
    Given 状态文件不存在（尚无任何 memo）
    When 执行 "memobox stop ghost"
    Then 退出码为 1，错误输出包含 "memo not found"

  # covers: ENQ-003
  Scenario: [AC-005] 查看全部 memo
    Given 存在 memo "charlie"、"alpha"、"bravo"
    When 执行 "memobox status"
    Then 输出按 alpha、bravo、charlie 顺序排列的表格

  # covers: ENQ-003
  Scenario: [AC-006] 空状态查看给出引导
    Given 状态文件不存在
    When 执行 "memobox status"
    Then 退出码为 0，输出包含 "inbox empty"
    And 输出中不包含表头 "NAME"

  # covers: ENQ-004
  Scenario: [AC-007] 状态文件损坏给出可读错误
    Given 状态文件内容为损坏的 JSON
    When 执行任意命令
    Then 退出码为 1，错误输出包含状态文件路径
```

## 7. 依赖与接口

- 上游依赖：无
- 对外接口：CLI 子命令 start/stop/status；环境变量 `MEMOBOX_HOME`

## 8. 开放问题

- [x] 状态文件默认路径 → 决策：`./.memobox`（本地优先），可被 `MEMOBOX_HOME` 覆盖

## 9. 覆盖自检

| 检查项 | 结果 |
|--------|------|
| 上游 BR 的每个 FR 至少被一个 ENQ covers | 是（FR-001→ENQ-001，FR-002→ENQ-002，FR-003→ENQ-003，FR-004→ENQ-004） |
| 每个 ENQ 至少被一个 AC 验证 | 是（ENQ-001→AC-001/002，ENQ-002→AC-003/004，ENQ-003→AC-005/006，ENQ-004→AC-007） |
| 每个 AC 可独立执行判定 | 是（均给出退出码与输出断言） |

## 修订记录

| 日期 | 变更 | 来源 |
|------|------|------|
| 2026-07-25 | 功能规格由散文改为 ENQ 条目表并标注 `covers`；Gherkin 场景加 `[AC-NNN]` 编号与 `# covers`；新增第 9 节覆盖自检；错误模型移入技术约束（跨切关注点不宜绑定单一 FR） | 方法论优化 B1-1 |
| 2026-07-25 | AC-006 补充断言"输出中不包含表头 NAME"——原文只说"输出引导提示"，正是这处不够具体导致了下游 design.md 的 SPEC-SPLIT | 偏差闭环 |
| 2026-07-25 | 全部下游 Story 已 done，按状态转移表推进为 `done` | 状态机对齐 |
| 2026-11-04 | 领域词统一为 memo：包路径 `internal/memo`、哨兵错误 `ErrMemoNotFound`、拒绝文案 `memo already running`；`stop`/`status` 与 `start` 一样去除首尾空白；写明不支持多进程并发写 | 样例与代码对齐 |
| 2026-12-08 | 补记：上一行 2026-11-04 的变更是在本 ER 已 `done` 时原地完成的，其中"`stop`/`status` 去除首尾空白"属于行为变更，违反 STANDING 硬规则 1（应走 `sdd-revise`）。不改写历史；缺失的审计由 Story 复评 `EN-CORE-001-memo-lifecycle-review-r2` 补上 | 2026-12 复核 N-4 |
| 2026-12-08 | 措辞澄清，不改行为：AC-004 前置"状态文件为空"改为"状态文件不存在（尚无任何 memo）"，与实现和测试一致（0 字节文件现按损坏处理；"损坏"的范围本 ER 未定义，已作为规格缺口记入 Story `delivery-notes.md` 第 6 节）；标题与场景中的"任务"按 `project-guidelines.md` 统一为 memo | 2026-12 复核 K-5、E4 |
