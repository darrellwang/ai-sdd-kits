# sdd-audit

以资深实现评审员视角对 Story 实现进行六维度代码评审。

## 触发方式

```
Run sdd-audit for <story-id>
```

## 六维度评审

| 维度 | 检查内容 |
|------|----------|
| Plan Compliance | `build-plan.md` Task 是否全部实现？**`design.md` 的 AC 映射表逐条核对**？有无幽灵变更？偏差级别判定是否正确？ |
| Style Compliance | 是否遵循 `specs/code-style-guide/`？（违反 = high 严重度） |
| Correctness & Safety | Bug、竞态、硬编码密钥、PII 泄露？ |
| New Tests | 新行为是否有新测试？测试是否针对行为？ |
| Test Results | 实际运行测试与覆盖率，对照 `specs/acceptance-gates.md` |
| **Constitution Compliance** | 逐条核对 `specs/non-negotiables.md`（**违反即 Critical，不可忽略**） |

附加只读检查：规格漂移（`design.md` 的 AC 有无 ER 来源、ER 的 AC 有无 Story 认领、SPEC-SPLIT 是否闭环）。

## 产出物

`specs/stories/<story-id>/audit-report.md`

- 发现按 Critical → High → Medium → Low 排序
- 每条发现附修复建议 diff
- 总体结论：`APPROVE` / `APPROVE_WITH_COMMENTS` / `REQUEST_CHANGES`

## 严重度门禁

| 严重度 | 允许的处理 |
|--------|------------|
| Critical / High | 仅 A（自动修复）或 B（手动修复）。**禁止忽略。** |
| Medium / Low | A / B / C（忽略需写理由并记入 `delivery-notes.md` 遗留事项） |

存在未修复的 Critical/High 时，结论必须为 `REQUEST_CHANGES`，Story **不得**置为 `done`；修复后发起复评，新报告的 `re-review-of` 指向上一轮。

本 Skill 是 Story `done` 的**唯一写入者**：结论为 `APPROVE` / `APPROVE_WITH_COMMENTS` 且无未关闭的 Critical/High 时，把 `design.md`、`build-plan.md`、`delivery-notes.md`、`audit-report.md`（及 `runtime-env.md`）与 `slice-registry.md` 中该行一起置为 `done`；其他结论一律不动状态。

## 前置条件

- `design.md` 第 5 节存在可逐条核对的 AC 映射表（缺失则中止）
- `build-plan.md` 中有已回填的 commit SHA
- `specs/acceptance-gates.md` 与 `specs/non-negotiables.md` 存在
