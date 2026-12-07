---
id: <story-id>-summary
artifact-kind: implementation-summary
status: in-review
owned-by: <story-id>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# Delivery notes: <story title>

## 1. What shipped

| Item | Detail |
|------|--------|
| Files | <main files> |
| Commit range | `<start-sha>..<end-sha>` |
| Tests | <N passed, 0 failed> |
| Coverage | <overall %, key packages %> (thresholds in `specs/acceptance-gates.md`) |
| Exemptions | <none / item + basis> |

## 2. Architecture decisions

1. **<title>**: <what was decided and why. How it landed relative to the design decisions in `design.md`.>

## 3. Drift record

> This section is the only drift ledger. `design.md` stores the corrected design and has no drift section.

| # | Drift | Level | Basis | Outcome |
|---|-------|-------|-------|---------|
| D-1 | <description> | LOCAL / BEHAVIORAL / SPEC-SPLIT | <which rule it hit; for SPEC-SPLIT, which AC or ENQ the design disagreed with> | <done as-is / user approved and `design.md` updated / `design.md` corrected to the ER / `sdd-revise` opened> |

If there is no drift, write "none".

## 4. Convergence check

| AC-ID | Test | Status |
|-------|------|--------|
| AC-001 | `<TestXxx>` | passed |

> A fast-lane bug fix after `done` (see `sdd-build`) adds a row here: the AC, the regression test, the fix commit, and the ACs it must leave unchanged, e.g. `` `TestXxx` (regression, fix `<sha>`; unchanged: AC-002, AC-004) ``.

- Rounds: <N> (tasks added with `[+]`: <N>)
- Zero gaps: <yes / no, and why>

## 5. Lessons

- **Trap**: <what went wrong and the root cause>
  - **Fix**: <how it was resolved>
  - **Next time**: <how to avoid it>

## 6. Leftovers

- [ ] <not finished here; link the follow-up story or ER>
- [ ] spec gap: <behavior> has no AC (fixed in `<sha>`, test `<TestXxx>`) → `sdd-revise`  ← fast lane only; delete if none

## 7. Doc sync

- [ ] `project.md` <updated / no change>
- [ ] `tech-stack.md` <updated / no change>
- [ ] `non-negotiables.md` <no conflict / a revision was proposed>
