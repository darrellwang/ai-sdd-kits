# sdd-slice

创建 SDD Story：设计规格 `design.md` + TDD 实现计划 `build-plan.md`，并登记到 Story Registry。

## 触发方式

```
Run sdd-slice
> 功能描述：为 CLI 增加 start/stop/status 三个子命令
```

## 执行流程

| 步骤 | 动作 | 产出 |
|------|------|------|
| 1 | 确认描述与类型（feature/bug/chore/refactor） | `slice-kind` |
| 2 | 关联父 ER，生成 Story ID | `<EN-ID>-<kebab-desc>` 或 `TD-<NNN>-<desc>` |
| 3 | 代码触点分析（复用点/修改点/新增点/模式对齐） | 分析报告 |
| 4 | 交互式生成设计规格（含 **AC 映射表**） | `design.md` |
| 5 | 生成 TDD 实现计划（Phase→Task→Sub-task，带 `verifies`、`[P]` 与可选的 `depends-on`） | `build-plan.md` |
| 6 | 可选生成环境配置 | `runtime_env.md` |
| 7 | 写入 `specs/stories/<story-id>/` 并更新 Registry | 登记完成 |

## Story ID 规则

| 情况 | ID | frontmatter |
|------|----|-------------|
| 有父 ER | `<EN-ID>-<kebab-desc>` | `sourced-from: <EN-ID>` |
| 技术债（无 ER） | `TD-<NNN>-<kebab-desc>` | `sourced-from: TechDebt` |

连续出现 3 个以上 TechDebt Story，通常意味着缺少一个 ER。

## AC 映射表（第 5 节，硬要求）

`design.md` 第 5 节必须逐条列出父 ER 的 `[AC-NNN]`，标明本 Story 是否覆盖、对应哪个测试。禁止写成"覆盖父 ER 全部场景"——那样会让 `sdd-build` 的收敛循环与 `sdd-audit` 的计划符合性维度失去判据。

本 Story 新增场景从 `AC-901` 起编号。

## 产出物结构

```
specs/stories/<story-id>/
├── design.md          # 设计规格（AC 映射表 + 设计决策 + 不可协商条款核对 + 与 ER 差异）
├── build-plan.md        # TDD 计划（Red→Green→Refactor + verifies + [P] + 检查点）
└── runtime_env.md     # 可选：环境配置
```

## 前置条件

- 已完成 `sdd-init`（`project.md`、`tech-stack.md`、`acceptance-gates.md`、`non-negotiables.md` 存在）
- 建议已有父 ER（否则走 TechDebt 规则）
