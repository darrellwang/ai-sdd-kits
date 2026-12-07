---
id: EN-CORE-001-memo-lifecycle
artifact-kind: story-design
slice-kind: feature
status: done
sourced-from: EN-CORE-001
projected-date: 2026-07-22
linked-code:
  - cmd/memobox/**/*
  - internal/memo/**/*
created: 2026-07-22
updated: 2026-12-08
---

# memo 生命周期核心命令实现

## 1. 需求描述

实现 EN-CORE-001 的全部范围：三个子命令 + JSON 持久化（ENQ-001 ~ ENQ-004）。这是项目首个 Story，同时承担目录骨架搭建。

## 2. 代码触点分析

| 类别 | 位置 | 说明 |
|------|------|------|
| 复用 | 无 | empty-repo 首 Story |
| 修改 | 无 | — |
| 新增 | `internal/memo/{memo,store,manager}.go` | 领域包三层：模型 / 持久 / 逻辑 |
| 新增 | `cmd/memobox/main.go` | CLI 薄壳层，只做参数解析与输出 |

## 3. 设计决策

### 决策 1：零依赖，仅标准库

- **选择**：子命令解析手写 switch，不引入 CLI 框架
- **备选**：Cobra 等框架 —— 否决，三个子命令用框架是过度设计
- **不可协商条款核对**：C-1「零外部依赖」——引入框架将直接违反，无例外空间
- **影响**：后续命令增多（>5 个）时重评；重评若结论为需要框架，必须先走不可协商条款修订

### 决策 2：Store 原子写入

- **选择**：在目标文件同目录用 `os.CreateTemp` 建唯一命名的临时文件，写入、`Chmod 0644`、`Sync` 后 `os.Rename` 覆盖目标；任一步失败都删除临时文件，目标文件保持原样
- **备选**：直接写目标文件 —— 否决，BR 风险表明确"写入中途崩溃"为中/高风险
- **备选**：固定临时名 `<path>.tmp` —— 否决，两个进程会写同一个临时文件，rename 出交错内容；多进程写仍不在范围内，但最坏结果必须只是"后写覆盖先写"，不能是损坏
- **不可协商条款核对**：C-3「状态写入必须原子」——本决策即该条款的落地方式
- **影响**：Save 多一次 fsync，性能影响可忽略；`Store.rename` 可在包内测试中替换，用来证明提交失败时原文件不变

### 决策 3：Manager 注入时钟

- **选择**：`Manager.now func() time.Time`，测试替换为固定时钟
- **备选**：直接调 `time.Now` —— 否决，时间断言不可复现
- **不可协商条款核对**：无冲突
- **影响**：白盒测试可精确断言 StartedAt/StoppedAt

### 决策 4：哨兵错误 + %w 包装

- **选择**：导出 `ErrEmptyName` 等哨兵错误，调用方 `errors.Is` 判定
- **不可协商条款核对**：无冲突
- **影响**：CLI 层与未来的 API 层可稳定分支错误类型

## 4. 详细设计

> 本节始终描述**当前正确的设计**。实现期间的偏差过程记录在 `delivery-notes.md` 第 3 节。

### 分层

```
cmd/memobox/main.go      # 参数解析、输出格式化、退出码
internal/memo/manager.go # 生命周期规则（唯一的状态流转入口）
internal/memo/store.go   # JSON 原子持久化
internal/memo/memo.go    # Memo / Status 模型
```

### 状态流转

```
(不存在) --start--> running --stop--> stopped --start--> running（重启，重置时间戳）
```

- `start` / `stop` / `status` 的名称参数都先去除首尾空白，空名返回 `ErrEmptyName`
- 读取：状态文件不存在 → 空集合；内容不是 JSON 对象（损坏、`null`、0 字节）→ parse 错误，信息中含文件路径

### 参数与退出码

- 子命令参数个数不对（`start` / `stop` 不是 1 个，`status` 多于 1 个）→ stderr 输出 `usage: memobox <cmd> ...`，退出码 2，不读写状态文件
- 无参数或未知子命令 → 打印用法，退出码 2
- 其余错误 → stderr 输出 `error: <msg>`，退出码 1

### 输出格式

- `start`：`started "<name>" at <RFC3339>`
- `stop`：`stopped "<name>" after <duration>`
- `status`（有 memo）：`text/tabwriter` 表格 `NAME STATUS DURATION`
- `status`（空列表）：**提前返回引导语 `inbox empty`，不打印表头**（对齐 ER 的 AC-006）

## 5. 验收标准（AC 映射表）

| AC-ID | 来源 | 场景摘要 | 本 Story 是否覆盖 | 对应测试 |
|-------|------|----------|-------------------|----------|
| AC-001 | EN-CORE-001 | 首次开始 memo | 是 | `TestStart_CreatesRunningMemo`、`TestStart_PersistsMemo`、`TestRun_StartStopStatusFlow` |
| AC-002 | EN-CORE-001 | 重复开始被拒绝 | 是 | `TestStart_AlreadyRunning`、`TestStart_AlreadyRunningKeepsStartedAt`、`TestRun_DuplicateStartFails` |
| AC-003 | EN-CORE-001 | 停止运行中的 memo | 是 | `TestStop_Success`、`TestStop_PersistsStoppedAt`、`TestRun_StartStopStatusFlow` |
| AC-004 | EN-CORE-001 | 停止不存在的 memo | 是 | `TestStop_NotFound`、`TestRun_StopUnknownWithoutStateFile` |
| AC-005 | EN-CORE-001 | 查看全部 memo（排序） | 是 | `TestList_SortedByName` |
| AC-006 | EN-CORE-001 | 空状态给出引导语 | 是 | `TestRun_StatusAllEmpty` |
| AC-007 | EN-CORE-001 | 状态文件损坏可读错误 | 是 | `TestLoad_UnreadableContentIsParseError`、`TestRun_UnreadableStateFile` |

### 本 Story 新增的验收场景

无。本 Story 覆盖父 ER 全部 7 条 AC，未引入新场景。

## 6. 与父 ER 的差异说明

无差异。

> 历史记录：本 Story 实现期间曾出现一处 design.md 与 ER 的冲突（第 4 节输出格式），已按 SPEC-SPLIT 协议处置并修正本文件，过程见 `delivery-notes.md` 第 3 节 D-1。
>
> 2026-12-08：ER 在 2026-11-04 原地加入的"`stop`/`status` 去除首尾空白"此前未同步到本文件，现补入第 4 节；交付后的修复与复评见 `delivery-notes.md` 第 3、4 节与 `audit-report.md`（复评 r2）。

## 7. 非目标

- 文件锁、报表、memo 删除（对应 ER Out of Scope）
