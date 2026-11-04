---
id: analysis-<YYYY-MM-DD>
artifact-kind: integrity-report
status: done
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# Spec consistency report

## Health

| Item | Value |
|------|-------|
| Documents scanned | <N> |
| Structure check | <N error / N warning> (`validate-specs.py`) |
| Critical | <N> |
| High | <N> |
| Trace coverage | <upstream items claimed downstream / upstream items> |
| Verdict | <healthy / needs repair / blocks release> |

## 1. Structure check

```
<raw error and warning lines from validate-specs.py>
```

## 2. Coverage matrix

> Group by ER. If only broken branches are shown, say "folded N healthy branches".

| FR | ENQ | AC | Story | Task | Test | Status |
|----|-----|----|-------|------|------|--------|
| FR-001 | ENQ-001 | AC-001 | <story-id> | Task 1.1 | `TestXxx` | ok |
| FR-002 | ENQ-002 | AC-003 | — | — | — | no story claims this |

## 3. Problems

### Critical — broken ids

| # | Location | Problem | Fix | Skill |
|---|----------|---------|-----|-------|
| CR-1 | `<file>` | `sourced-from` points at a missing `<id>` | <action> | `sdd-heal` |

### High — unkept promises

| # | Upstream item | Problem | Fix | Skill |
|---|---------------|---------|-----|-------|
| H-1 | AC-003 | no story claims it | open a story, or claim it on an existing AC map | `sdd-slice` |

### High — ghost requirements

| # | Downstream item | Problem | Fix | Skill |
|---|-----------------|---------|-----|-------|
| H-2 | AC-905 on the design | not on the parent ER | push it to the ER, or delete it | `sdd-revise` |

### Medium — status conflicts

| # | Document | Problem | Fix |
|---|----------|---------|-----|
| M-1 | `<file>` | a child is done while the parent is still draft | correct it from the status table |

## 4. Other findings

- **Orphans**: <list / none>
- **Reused ids**: <list / none>
- **Open SPEC-SPLIT**: <list / none>

## 5. Suggested order

1. <fix Critical broken links first; they make every later reading wrong>
2. <then High>
3. <then Medium and info>
