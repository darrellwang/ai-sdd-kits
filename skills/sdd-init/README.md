# sdd-init

初始化项目的规格驱动开发（SDD）环境：通过交互式问答生成产品愿景、产品规范、不可协商条款、技术栈、质量门槛与代码风格指南，并创建标准化 `specs/` 目录骨架。

## 触发方式

在 AI IDE 中输入：

```
Run sdd-init
```

## 产出物

| 文件 | 说明 |
|------|------|
| `specs/project.md` | 产品愿景（最多 5 个交互问题生成） |
| `specs/project-guidelines.md` | 命名/文案/风格规范 |
| `specs/non-negotiables.md` | **不可协商条款**：不可协商原则（违反即 Critical） |
| `specs/tech-stack.md` | 技术选型清单 |
| `specs/acceptance-gates.md` | **质量门槛唯一事实源**（覆盖率/静态检查/豁免） |
| `specs/code-style-guide/*.md` | 按技术栈匹配的编码规范 |
| `specs/setup_state.json` | 断点续传状态文件 |

目录骨架同时创建 `biz-req/`（BR 的家）、`eng-req/`、`stories/`、`changes/_archive/`、`slice-registry.md`。

## 文档状态转移表

本 Skill 的 SKILL.md 定义了全套件共用的状态转移表：`draft` / `in-review` / `ready` / `done` / `cancelled` 五态，每个转移都有唯一执行者。其他 Skill 不得越权改写状态——例如 `sdd-biz` 只写 `draft`，不会直接把 BR 置为 `ready`。

## 特性

- **empty-repo / existing-codebase 双模式**：自动检测；existing-codebase 先只读扫描推断技术栈，用户确认后才落盘。
- **断点续传**：中断后重跑自动从上次步骤继续。
- **严格交互纪律**：一次一问；每个问题标注 multi-select（多选）或 single-choice（单选）；确认后才写文件。

## 内置技术栈风格指南

| 技术栈 | 风格指南 | 依据 |
|--------|----------|------|
| 通用 | `general.md` | 语言无关原则 |
| Java | `java.md` | Google Java Style Guide + Spring 企业实践 |
| Go | `go.md` | Effective Go / gofmt 惯例 |
| Python | `python.md` | Google Python Style Guide + pylint |
| C# | `csharp.md` | Microsoft .NET Coding Conventions + ASP.NET Core |
| Rust | `rust.md` | Rust API Guidelines + rustfmt / clippy |
| TypeScript | `typescript.md` | strict 模式 + ESLint/Prettier 主流实践 |
| React | `react.md` | react.dev 官方 Rules of React + Hooks 规则 |

多语言项目（如 Java 后端 + React 前端）按技术栈组合复制多份。选“其他”的技术栈只复制 `general.md`，并询问是否起草一份对应指南。

## 使用示例

```
用户: Run sdd-init
Agent: [Step 1] 检测到空目录，判定为 empty-repo 项目。项目的一句话目标是什么？
用户: 一个本地任务计时 CLI
Agent: [Step 2-1/5] 这个产品解决什么问题？...
...
Agent: ✅ 初始化完成（不可协商条款 4 条、门槛已设定）。建议下一步：sdd-biz → sdd-derive。
```

## 依赖

- 模板文件位于 `templates/`，Agent 执行时按需读取。
