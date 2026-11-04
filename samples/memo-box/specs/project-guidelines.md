---
id: project-guidelines
artifact-kind: project-guidelines
status: ready
created: 2026-07-20
updated: 2026-11-04
---

# memo-box — 产品规范

## 1. 命名规范

| 对象 | 约定 | 示例 |
|------|------|------|
| 文件/目录 | kebab-case 或 Go 惯例小写 | `manager.go` |
| 命令/子命令 | 小写动词 | `memobox start` |
| 备忘名 | kebab-case | `buy-milk` |

## 2. 输出语言与语气

- 面向用户的输出：英文，简洁技术导向
- 错误信息必须包含"发生了什么 + 用户可以怎么做"
- 成功输出单行，包含关键事实（备忘名、时间）

## 3. 术语表

| 术语 | 定义 |
|------|------|
| memo | 被追踪的命名备忘。状态只有 running / stopped。业务叙述里的「任务」在代码、错误文案和工程规格里一律称 memo |
| tracking period | 从 start 到 stop 的时间段 |
