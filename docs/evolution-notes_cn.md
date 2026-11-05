# 演进笔记

> SDD Agent Kit 1.0 的能力清单与破坏性契约，便于从旧目录命名迁入。
> English：[English](./evolution-notes.md)

## 1.0 能力面

- 12 个 Skill：初始化、业务/工程规格、切片打开/实现/审计、差分修订、追溯体检、评分/修复/澄清/优先级
- 契约字段：`artifact-kind`、`sourced-from`、`owned-by`、`slice-kind`、`prio-band`
- 基线文件：`project.md`、`project-guidelines.md`、`non-negotiables.md`、`tech-stack.md`、`acceptance-gates.md`、`code-style-guide/`
- 切片制品：`design.md`、`build-plan.md`、`delivery-notes.md`、`audit-report.md`
- 样例：`samples/memo-box`
- 校验：`skills/sdd-check/scripts/validate-specs.py`

## 若你从旧命名迁入

| 旧常见名 | 本模板 |
|----------|--------|
| `sdd-setup` 等 | `sdd-init` / `sdd-slice` / `sdd-derive` / … |
| `sdd-ledger.mdc` | `sdd-agent-kit.mdc`（`agent/cursor/`） |
| `product.md` / `constitution.md` / `quality-gates.md` | `project.md` / `non-negotiables.md` / `acceptance-gates.md` |
| `vision.md` / `voice-and-naming.md` / `stack.md` / `style-guides/` | `project.md` / `project-guidelines.md` / `tech-stack.md` / `code-style-guide/` |
| `dd.md` / `plan.md` / `summary.md` | `design.md` / `build-plan.md` / `delivery-notes.md` |
| `br/` / `biz/` / `eng/` / `eng-reqs/` | `biz-req/` / `eng-req/` |
| `derives-from` / `doc-type` | `sourced-from` / `artifact-kind` |
| Backflow MINOR/MAJOR | Drift LOCAL/BEHAVIORAL（另有 SPEC-SPLIT） |
| 契约 `C1`…`C9` | `CV1`…`CV7`：C1+C5→CV1，C2→CV2，C3→CV3（新增「由测试证明」），C4+C6→CV4，C7→CV5（新增「只能增量修改」），C8+C9→CV6，新增 CV7（流程与风险成正比） |

迁移后务必：

```bash
python3 skills/sdd-check/scripts/validate-specs.py specs/
```
