---
id: EN-<DOMAIN>-NNN
artifact-kind: engineering-requirement
status: draft
sourced-from: <BZ-ID>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# EN-<DOMAIN>-NNN: <title>

## 1. Engineering goal

<One paragraph: which part of the upstream BR this serves, and what engineering capability the system must have.>

## 2. Scope

### In Scope

- <engineering work this ER covers>

### Out of Scope

- <explicit exclusions, and whether they belong to another ER or a later iteration>

## 3. Technical constraints

| Constraint | Detail |
|------------|--------|
| Stack | Follow `specs/tech-stack.md` |
| Non-negotiables | Follow `specs/non-negotiables.md` (a conflict revises the non-negotiable first) |
| <constraint> | <for example "zero external dependencies" or "single binary"> |

## 4. Functional specification

> Each row has an `ENQ-NNN` and `covers` an upstream `FR-NNN`. A row that maps to no FR is a ghost: delete it or push it back to the BR.

| ENQ-ID | covers | Trigger / input | Handling | Output | Error path |
|--------|--------|-----------------|----------|--------|------------|
| ENQ-001 | FR-001 | <input> | <rule> | <output> | <errors> |
| ENQ-002 | FR-002 | <input> | <rule> | <output> | <errors> |

### Requirement statements (EARS, optional)

<Complex items may add an EARS sentence. See `references/ears-guide.md`.>

## 5. Non-functional specification

> Number each row `NFR-NNN`. `covers` the upstream NFR when one exists.

| NFR-ID | covers | Category | Requirement (must be quantified) |
|--------|--------|----------|----------------------------------|
| NFR-001 | NFR-001 | Performance | <e.g. "p95 latency < 100ms"> |
| NFR-002 | NFR-002 | Security | <e.g. "logs contain no secrets"> |
| NFR-003 | — | Observability | <e.g. "the critical path has structured logs and an error counter"> |

## 6. Acceptance criteria (Gherkin)

> Every scenario has an `[AC-NNN]` id and a `covers:` comment pointing at an ENQ or NFR. A story's `design.md` cites these ids.

```gherkin
Feature: <feature name>

  # covers: ENQ-001
  Scenario: [AC-001] <happy path>
    Given <precondition>
    When <action>
    Then <observable result>

  # covers: ENQ-001
  Scenario: [AC-002] <error path>
    Given <precondition>
    When <action>
    Then <error behavior: exit code, message, or unchanged state>
```

## 7. Dependencies and interfaces

- Upstream: <other ER / external system>
- Public interface: <CLI command, API, event>

## 8. Open questions

- [ ] `[NEEDS CLARIFICATION: <question>]` <still undecided; at most 3, otherwise run sdd-clarify>

## 9. Coverage check

| Check | Result |
|-------|--------|
| Every upstream FR is covered by at least one ENQ | <yes / no: FR-00X uncovered, and why> |
| Every ENQ has at least one AC | <yes / no: ENQ-00X has no AC> |
| Every AC can be judged on its own | <yes / no> |
