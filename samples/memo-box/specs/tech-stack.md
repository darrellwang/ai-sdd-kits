---
id: tech-stack
artifact-kind: tech-stack
status: ready
created: 2026-07-20
updated: 2026-07-20
---

# memo-box — 技术栈

## 1. 语言与运行时

| 项 | 选型 | 版本约束 | 理由 |
|----|------|----------|------|
| 主语言 | Go | >= 1.22 | 单二进制分发、跨平台、启动快 |

## 2. 框架与关键依赖

| 依赖 | 用途 | 备注 |
|------|------|------|
| 仅标准库 | 全部功能 | 零外部依赖，保证离线可构建 |

## 3. 测试

| 项 | 选型 |
|----|------|
| 测试框架 | `go test` + 表驱动测试 |
| 覆盖率工具 | `go test -cover` |
| 覆盖率门槛 | 见 `specs/acceptance-gates.md`（唯一事实源，此处不复制数字） |

## 4. 构建与分发

- 构建命令：`go build ./cmd/memobox`
- 测试命令：`go test ./... -cover`
- 产物：单二进制 `memobox`
- 状态文件：`$MEMOBOX_HOME/memos.json`（默认 `.memobox/`）
