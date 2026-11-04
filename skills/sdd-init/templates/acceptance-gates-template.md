---
id: acceptance-gates
artifact-kind: acceptance-gates
status: draft
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# <product name> — acceptance gates

> **This file is the only source of quality thresholds.**
> `sdd-build`, `sdd-audit`, and `build-plan.md` cite it. Do not copy the numbers anywhere else.
> Changing a threshold means editing this file and nothing else.

## 1. Coverage

| Code kind | Where | Threshold | Notes |
|-----------|-------|-----------|-------|
| Business logic | <e.g. `internal/**`, `src/domain/**`> | ≥ 70% | lifecycle, state, calculation |
| Helpers | <e.g. `pkg/util/**`> | ≥ 80% | stateless and easy to test, so the bar is higher |
| New code | this story's diff | ≥ 80% | new code must not lower the waterline |

## 2. Exemptions

> Every exemption names a replacement check. An exemption with no replacement is a dropped gate. Do not accept it.

| Code kind | Exemption | Why | Replacement check |
|-----------|-----------|-----|-------------------|
| <UI components> | <no unit-coverage requirement> | <render branches explode> | <end-to-end tests on the critical path> |
| <generated code> | <fully exempt> | <a tool writes it> | <check the generator version and the artifact diff> |

If there are none, write "none".

## 3. Static checks

| Check | Command | Pass |
|-------|---------|------|
| Format | `<gofmt -l . / prettier --check>` | no output |
| Static analysis | `<go vet ./... / eslint>` | zero warnings |
| Types | `<tsc --noEmit>` | zero errors |

## 4. Tests

| Item | Requirement |
|------|-------------|
| Full suite | all green; an unexplained skip fails the gate |
| Red step | each task's test must have failed for real before the implementation |
| False greens | no assertion that cannot fail |

## 5. Specs

| Item | Requirement |
|------|-------------|
| BR/ER quality score | ≥ 90% (`sdd-score`) |
| AC convergence | the AC map in `design.md` has no gaps |
| Consistency | `sdd-check` reports zero Critical |

## 6. Change log

| Date | Change | Why | Approved by |
|------|--------|-----|-------------|
| <YYYY-MM-DD> | initial | project setup | <user> |
