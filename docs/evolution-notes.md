# Evolution notes

> Capability surface of SDD Agent Kit 1.0 and rename map for migrants.
> 中文：[中文](./evolution-notes_cn.md)

## 1.0 surface

Twelve skills, baseline docs (`project`, `non-negotiables`, `acceptance-gates`, …), work-slice artifacts (`design` / `build-plan` / `delivery-notes` / `audit-report`), sample `memo-box`, and `validate-specs.py`.

## Rename map (common older names → this kit)

| Older | This kit |
|-------|----------|
| `sdd-*` skills | `sdd-init`, `sdd-slice`, `sdd-derive`, … |
| `sdd-ledger.mdc` | `sdd-agent-kit.mdc` (`agent/cursor/`) |
| `product.md` / `constitution.md` / `quality-gates.md` | `project.md` / `non-negotiables.md` / `acceptance-gates.md` |
| `vision.md` / `voice-and-naming.md` / `stack.md` / `style-guides/` | `project.md` / `project-guidelines.md` / `tech-stack.md` / `code-style-guide/` |
| `dd.md` / `plan.md` / `summary.md` | `design.md` / `build-plan.md` / `delivery-notes.md` |
| `br/` / `biz/` / `eng/` / `eng-reqs/` | `biz-req/` / `eng-req/` |
| `derives-from` / `doc-type` | `sourced-from` / `artifact-kind` |
| Backflow MINOR/MAJOR | Drift LOCAL/BEHAVIORAL (+ SPEC-SPLIT) |
| Covenants `C1`…`C9` | `CV1`…`CV7`: C1+C5→CV1, C2→CV2, C3→CV3 (+ proven by tests), C4+C6→CV4, C7→CV5 (+ delta-only changes), C8+C9→CV6, new CV7 (process scales with risk) |

Always re-run the validator after migrating.
