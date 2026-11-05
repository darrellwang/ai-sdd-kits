---
id: <story-id>-plan
artifact-kind: implementation-plan
status: draft
owned-by: <story-id>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---

# Implementation plan: <story title>

> Method: TDD (Red → Green → Refactor).
> Task marks: `[ ]` not started / `[~]` in progress / `[x]` done / `[+]` added by the convergence loop.
> `[P]` means this task does not touch the same files as other `[P]` tasks in the same phase, so they may run in parallel.
> `depends-on` (optional, per task): `Task 1.1, Task 1.3` or `none`. Without it, a task waits for every earlier task in its phase. See the waves with `validate-specs.py --waves build-plan.md`.
> Coverage thresholds: `specs/acceptance-gates.md`. Do not copy the numbers into this file.

## Phase 1: <phase name>

- **Slice**: <user-visible value that can be demoed when this phase ends>
- **Priority**: L-01 (MVP, must stand alone) / L-02 / L-03
- **ACs**: AC-001, AC-002

### Task 1.1: <task name>

- [ ] **Red**: write the failing test `<test-file>:<test-name>`
- [ ] **Green**: the smallest change that passes
- [ ] **Refactor**: clean up while tests stay green
- **verifies**: AC-001
- **DoD**: `<test-command>` passes; coverage meets the threshold in `specs/acceptance-gates.md` for this kind of code
- **Commit**: `<type>: <summary>` (fill the SHA when done)

#### Sub-tasks

- [ ] <sub-task 1>
- [ ] <sub-task 2>

### Task 1.2 `[P]`: <task name>

- [ ] **Red** / **Green** / **Refactor**
- **verifies**: AC-002
- **DoD**: <how done is judged>
- **Commit**: (fill the SHA)

**Phase 1 checkpoint**: full suite green → checkpoint commit → drift check (the three levels are in `sdd-build`)

## Phase 2: <phase name>

...

## Convergence log

> Filled by `sdd-build` after every task is done. If there is no gap, write "no gap on the first pass".

| Round | Gap | Added task | Result |
|-------|-----|------------|--------|
| 1 | <AC-00X has no test> | `[+]` Task N.M | filled |

## Definition of done

- [ ] Every task is done and the full suite passes
- [ ] Coverage meets `specs/acceptance-gates.md` (or an exemption is recorded)
- [ ] The AC map has no gaps
- [ ] `delivery-notes.md` exists
- [ ] `sdd-audit` passed
