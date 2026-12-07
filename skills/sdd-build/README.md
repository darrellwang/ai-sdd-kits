# sdd-build

按 TDD 方法论实现指定 Story，执行 `build-plan.md` 中的实现计划。

## 触发方式

```
Run sdd-build for <story-id>
```

## 核心循环（每个 Task）

```
标记 [~] → Red（失败测试）→ Green（最小实现）→ Refactor → 覆盖率验证 → commit + 回填 SHA → 标记 [x]
```

开工时把 `design.md` 与 `slice-registry.md` 中该 Story 的状态置为 `in-review`。

执行顺序按波次：开工前在项目根目录运行 `python3 <skills>/sdd-check/scripts/validate-specs.py --waves specs/stories/<story-id>/build-plan.md`（`<skills>` 为技能安装目录，如 `.cursor/skills`），算出每个 Phase 的波次（依据 `[P]` 与 `depends-on`）。同一波内的 Task 可并行，每波结束跑全量测试；脚本报任何 error（`DEPENDS_*` / `TASK_*` / `NO_TASKS`）时先修计划，不要自行猜顺序。

## 关键机制

| 机制 | 说明 |
|------|------|
| 覆盖率门禁 | 读取 `specs/acceptance-gates.md`（唯一事实源，本 Skill 不内置数字） |
| Phase 检查点 | 全量测试 + checkpoint commit |
| Drift Protocol | 三态：LOCAL / BEHAVIORAL / SPEC-SPLIT，见下 |
| 收敛循环 | 全部 Task 完成后逐条核对 AC 映射表，有缺口则追加 `[+]` Task |
| 测试重试 | Phase 测试失败最多自动修复重试 2 次 |

## Drift 三态

| 级别 | 判定 | 处置 |
|------|------|------|
| `LOCAL` | 不改变外部行为的内部调整 | 直接实施，账本登记 |
| `BEHAVIORAL` | 改变输出/退出码/接口/持久化格式/AC 判定 | 暂停，用户批准，先改 `design.md` |
| `SPEC-SPLIT` | 实现符合 ER 但 `design.md` 与 ER 不一致 | 暂停，判定以谁为准；以 `design.md` 为准则该 ER 走 `sdd-revise` |

**偏差账本只有一个家**：`delivery-notes.md` 第 3 节。`design.md` 始终只保存修正后的正确设计，不设偏差小节。

## 完成后动作

1. 收敛循环：AC 映射表零缺口
2. Story 对齐评审（架构解说 + 交互式 Demo）
3. 生成 `delivery-notes.md`（`status: in-review`；交付内容、决策、偏差账本、收敛检查、踩坑）
4. 项目文档同步（`project.md` / `tech-stack.md`，需用户批准）
5. 交给 `sdd-audit`。**本 Skill 不把 Story 置为 `done`**，只有审计通过才会
6. 审计通过后做 Story 清理（Archive / Delete / Skip）

## 前置条件

- `specs/stories/<story-id>/design.md` 与 `build-plan.md` 存在（先运行 `sdd-slice`）
- `specs/acceptance-gates.md` 存在（先运行 `sdd-init`）
