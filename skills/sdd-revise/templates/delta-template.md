---
id: <CH-NNN>-delta-<upstream id>
artifact-kind: change-delta
status: draft
owned-by-change: <CH-NNN-desc>
target: <upstream id, for example EN-CORE-001>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# Delta: <upstream id>

> This file describes the **difference only**. It does not copy the upstream document. Archive merges it back with the deterministic rules.

## ADDED

### ENQ-<NNN> (covers: FR-<NNN>)

| Trigger / input | Handling | Output | Error path |
|-----------------|----------|--------|------------|
| <input> | <rule> | <output> | <error> |

### [AC-<NNN>] <scenario> (covers: ENQ-<NNN>)

```gherkin
Scenario: [AC-<NNN>] <scenario>
  Given <precondition>
  When <action>
  Then <observable result>
```

If nothing was added, write "none".

## MODIFIED

### ENQ-<NNN>

- **Was**: <the upstream text, unchanged>
- **Now**: <the full replacement>
- **Kind**: behavior / how it is judged / a tighter constraint
- **ACs affected**: <AC-NNN list>
- **Tests affected**: <test names and what must change>

If nothing was modified, write "none".

## REMOVED

### ENQ-<NNN>

- **Why**: <reason>
- **Id**: kept. The merge writes a tombstone "removed (<CH-NNN>)". **Do not reuse the id.**
- **Stories**: <list. Historical stories stay; their AC links resolve to the tombstone>

If nothing was removed, write "none".

## Dry-run checks

| Check | Result |
|-------|--------|
| Every ADDED id is absent upstream | <yes / no: collisions> |
| Every MODIFIED id exists upstream | <yes / no: missing> |
| Every REMOVED id exists upstream | <yes / no: missing> |
| Every new AC has `covers` | <yes / no> |
| The merge reuses no id | <yes / no> |

Any "no" **blocks the merge**. Fix the proposal first.
