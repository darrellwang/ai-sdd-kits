---
id: <story-id>
artifact-kind: story-design
slice-kind: feature
status: draft
sourced-from: <EN-ID>
projected-date: <YYYY-MM-DD>
linked-code:
  - <path/to/code/**/*>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# <story title>

## 1. Requirement

<What this story does and why. Link the relevant sections of the parent ER.>

## 2. Code touchpoint analysis

| Kind | Location | Notes |
|------|----------|-------|
| Reuse | <file or function> | <how> |
| Modify | <file> | <what changes> |
| Add | <file> | <what is new> |

## 3. Design decisions

### Decision 1: <title>

- **Choice**: <the option taken>
- **Rejected**: <the alternative and why>
- **Non-negotiables**: <does not breach `specs/non-negotiables.md` item N / the non-negotiable must be revised first>
- **Impact**: <on later stories or the architecture>

## 4. Detailed design

<Signatures, data structures, state transitions, error model.>

> This section always describes the **current correct design**. If implementation drifts, update this section to the corrected design. The history goes in section 3 of `delivery-notes.md`.

## 5. Acceptance criteria

> This table is what `sdd-build` converges against and what `sdd-audit` uses for plan compliance. Do not write "covers every parent scenario".

| AC-ID | Source | Scenario | Covered by this story | Test |
|-------|--------|----------|-----------------------|------|
| AC-001 | EN-<DOMAIN>-NNN | <one sentence> | yes | `<TestXxx>` (planned) |
| AC-002 | EN-<DOMAIN>-NNN | <one sentence> | no (<why, and where it goes>) | — |

### Scenarios this story adds

<Scenarios the parent ER does not have. Gherkin, ids from AC-9xx. More than two means say whether they should go back to the parent ER.>

```gherkin
Scenario: [AC-901] <name>
  Given <precondition>
  When <action>
  Then <observable result>
```

## 6. Difference from the parent ER

| Difference | Kind | Basis |
|------------|------|-------|
| <where this story and the ER disagree> | scope cut / new scenario / no ER (TechDebt) | <reason; required for TechDebt> |

If there is no difference, write "none".

## 7. Non-goals

- <what this story will not do>
