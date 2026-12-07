---
id: <story-id>-review<-rN on a re-review>
artifact-kind: audit-report
status: in-review
owned-by: <story-id>
commit-range: <start-sha>..<end-sha>
re-review-of: <previous report id, or none>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# Audit report: <story title>

## Overall verdict

**<APPROVE / APPROVE_WITH_COMMENTS / REQUEST_CHANGES>**

| Dimension | Result | Notes |
|-----------|--------|-------|
| 1. Plan compliance | pass / fail | <AC map checked line by line; drift ledger complete?> |
| 2. Style compliance | pass / fail | <notes> |
| 3. Correctness and safety | pass / fail | <notes> |
| 4. New tests | pass / fail | <notes> |
| 5. Test results | pass / fail | <N passed; coverage against acceptance-gates> |
| 6. Non-negotiables | pass / fail | <checked against `specs/non-negotiables.md`; a breach is Critical> |

## AC check

| AC-ID | Design says covered | Test observed | Result |
|-------|---------------------|---------------|--------|
| AC-001 | yes | `<TestXxx>` passed | pass |

## Spec drift

| Check | Result |
|-------|--------|
| Every AC in `design.md` has a source on the parent ER | <yes / no: AC-00X has none> |
| Every ER AC is claimed by this story or another | <yes / no: AC-00Y is unclaimed> |
| Every SPEC-SPLIT in the drift ledger is closed | <yes / no / n/a> |

## Findings

### Critical

#### C-1: <title>

- **Location**: `<file>:<line>`
- **Dimension**: <which dimension>
- **Description**: <the problem and its impact>
- **Fix**:

```diff
- <before>
+ <after>
```

### High

(same shape; write "none" if empty)

### Medium

(same shape)

### Low

(same shape)

## Discussion

- <something with no definite fix, for the team to decide>

## Resolution log

> Critical and High **cannot** be ignored. While one is open, the verdict is `REQUEST_CHANGES`. After the fix, open a re-review whose `re-review-of` points at this report.

| Finding | Severity | Handling | Verification |
|---------|----------|----------|--------------|
| C-1 | Critical | A auto-fix / B manual fix | <tests after the fix> |
| L-1 | Low | C ignore | <reason, recorded under leftovers in delivery-notes.md> |

## Re-review

- Is this a re-review: <no / yes, of `<previous report id>`>
- Previously open items: <list / n/a>
