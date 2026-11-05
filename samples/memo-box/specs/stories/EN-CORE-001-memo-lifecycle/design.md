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
updated: 2026-07-25
---

# 任务生命周期核心命令实现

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

- **选择**：写 `<path>.tmp` 后 `os.Rename`
- **备选**：直接写目标文件 —— 否决，BR 风险表明确"写入中途崩溃"为中/高风险
- **不可协商条款核对**：C-3「状态写入必须原子」——本决策即该条款的落地方式
- **影响**：Save 多一次系统调用，性能影响可忽略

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

### 输出格式

- `start`：`started "<name>" at <RFC3339>`
- `stop`：`stopped "<name>" after <duration>`
- `status`（有任务）：`text/tabwriter` 表格 `NAME STATUS DURATION`
- `status`（空列表）：**提前返回引导语 `inbox empty`，不打印表头**（对齐 ER 的 AC-006）

## 5. 验收标准（AC 映射表）

| AC-ID | 来源 | 场景摘要 | 本 Story 是否覆盖 | 对应测试 |
|-------|------|----------|-------------------|----------|
| AC-001 | EN-CORE-001 | 首次开始任务 | 是 | `TestStart_CreatesRunningMemo`、`TestRun_StartStopStatusFlow` |
| AC-002 | EN-CORE-001 | 重复开始被拒绝 | 是 | `TestStart_AlreadyRunning`、`TestRun_DuplicateStartFails` |
| AC-003 | EN-CORE-001 | 停止运行中的任务 | 是 | `TestStop_Success` |
| AC-004 | EN-CORE-001 | 停止不存在的任务 | 是 | `TestStop_NotFound` |
| AC-005 | EN-CORE-001 | 查看全部任务（排序） | 是 | `TestList_SortedByName` |
| AC-006 | EN-CORE-001 | 空状态给出引导语 | 是 | `TestRun_StatusAllEmpty` |
| AC-007 | EN-CORE-001 | 状态文件损坏可读错误 | 是 | `TestLoad_CorruptFile` |

### 本 Story 新增的验收场景

无。本 Story 覆盖父 ER 全部 7 条 AC，未引入新场景。

## 6. 与父 ER 的差异说明

无差异。

> 历史记录：本 Story 实现期间曾出现一处 design.md 与 ER 的冲突（第 4 节输出格式），已按 SPEC-SPLIT 协议处置并修正本文件，过程见 `delivery-notes.md` 第 3 节 D-1。

## 7. 非目标

- 文件锁、报表、任务删除（对应 ER Out of Scope）
