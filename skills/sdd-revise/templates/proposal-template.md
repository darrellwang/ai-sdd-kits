---
id: CH-<NNN>-<kebab-case-desc>
artifact-kind: change-proposal
status: draft
affects:
  - <EN-ID or BZ-ID>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# CH-<NNN>: <title>

## 1. Reason for change

<Why this has to change now. Trigger: a production issue / a new business need / a SPEC-SPLIT pushed upstream / a gap found by sdd-check.>

## 2. Impact

> Do not write "small impact". Enumerate items.

### Upstream items

| Upstream doc | Item | Op |
|--------------|------|----|
| EN-<DOMAIN>-NNN | ENQ-003 | MODIFIED |
| EN-<DOMAIN>-NNN | AC-005 | MODIFIED |

### Finished stories and tests

| Story | Impact | Handling |
|-------|--------|----------|
| <story-id> | `TestXxx` assertions need an update | the new story for this change updates them |

### Non-negotiables

| Item | Conflict | Notes |
|------|----------|-------|
| C-1 <principle> | no / yes | <if yes, revise the non-negotiable first> |

## 3. Delta

| File | ADDED | MODIFIED | REMOVED |
|------|-------|----------|---------|
| `deltas/EN-<DOMAIN>-NNN.md` | <N> | <N> | <N> |

The full difference is under `deltas/`.

## 4. Implementation plan

| Story | Delta items | Status |
|-------|-------------|--------|
| <story-id> (not opened yet) | ENQ-003, AC-005 | not started |

## 5. Acceptance and rollback

- **Done when**: <how this change is judged complete>
- **Rollback**: <how to undo it. A merged delta is undone by a reverse change, not by editing the published prose>

## 6. Approval

| Phase | Date | Result | Approved by |
|-------|------|--------|-------------|
| Proposal | <YYYY-MM-DD> | <pending / approved / rejected> | <user> |
| Archive merge | <YYYY-MM-DD> | <pending / done> | <user> |
