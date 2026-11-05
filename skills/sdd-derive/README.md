# sdd-derive

从业务需求（BR）派生工程需求（ER），生成含条目编号与 Gherkin 验收场景的技术规格。

## 触发方式

```
Derive eng-req from biz-req <path-to-br-spec>
```

## 三种模式

| 模式 | 适用场景 | 产出 |
|------|----------|------|
| ASK | BR 存在影响**技术设计**的空白 | 最多 7 个澄清问题 |
| PLAN | BR 范围较大需切分 | 阶段计划（2-6 个 Phase，FR 无遗漏无重叠） |
| WRITE | 输入充分 | 完整 `eng-spec.md` |

ASK 只处理技术歧义；业务语义歧义属于 `sdd-clarify`，不重复提问。

## 条目级追溯

| 层 | 编号 | 追溯字段 |
|----|------|----------|
| 功能规格 | `ENQ-001` | `covers: FR-00X`（指向 BR 条目） |
| 非功能规格 | `NFR-001` | `covers`（可选） |
| Gherkin 场景 | `[AC-001]` | `# covers: ENQ-00X` |

下游 Story 的 `design.md` 通过 **AC-ID** 引用本 ER，这是 `sdd-check` 覆盖矩阵的基础。

## 产出物

```
specs/eng-req/EN-<domain>-NNN/eng-spec.md
```

- ER ID 格式：`EN-<domain>-NNN`（如 `EN-CORE-001`）
- 验收标准强制使用 Gherkin（Given/When/Then）；复杂条目可用 EARS 句式补充陈述（见 `references/ears-guide.md`）
- frontmatter 通过 `sourced-from` 建立 BR → ER 追溯
- 第 9 节「覆盖自检」必须填写：FR 是否全覆盖、ENQ 是否都有 AC 验证

## 前置条件

- 已完成 `sdd-init`（`project.md`、`tech-stack.md`、`non-negotiables.md` 存在）
- BR 文档状态为 `in-review` 或 `ready`

## 边界

ER 进入 `ready` 后，**行为变更走 `sdd-revise`**，不要直接编辑正文——直接编辑会让已完成 Story 的追溯链静默失真。质量修复（补齐、编号、澄清）走 `sdd-heal`。
