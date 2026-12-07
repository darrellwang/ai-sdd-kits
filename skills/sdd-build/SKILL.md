---
name: sdd-build
description: 按 TDD 方法论实现指定 Story。当用户要求"Run sdd-build for <story>"、"implement this story"、执行 build-plan.md 中的实现计划时使用。严格遵循 Red-Green-Refactor 循环、覆盖率门禁（读取 specs/acceptance-gates.md）、Phase 检查点、三态 Drift 偏差协议与实现收敛循环，完成后生成 delivery-notes.md 并同步项目文档。
---

# Implement a story

Follow `build-plan.md` with TDD. Specs flow into code. Do not silently change code against the spec. A conflict goes through the drift protocol.

## Preconditions (stop if missing)

- `specs/stories/<story-id>/design.md` and `build-plan.md` (otherwise run `sdd-slice`).
- `specs/acceptance-gates.md` (otherwise run `sdd-init`). Coverage thresholds come only from that file. This skill has no built-in numbers.

## Start of the build

Before the first task, set `status: in-review` in `design.md` and in the story's row of `specs/slice-registry.md`, and set `updated`. `[auto]` This skill owns that move and no other (see the status table in `sdd-init`).

## Loop for each task

1. Mark the task `[~]`. `[auto]`
2. **Red**: write a failing test and run it. It must actually fail. `[auto]`
3. **Green**: the smallest change that passes. Do not implement work that is not on the plan. `[auto]`
4. **Refactor**: clean up while tests stay green. Follow `specs/code-style-guide/`. `[auto]`
5. **Coverage**: read the threshold in `specs/acceptance-gates.md` for this kind of code. `[auto]`
   - If it misses, add tests. Do not lower the gate.
   - If the file declares an exemption for this kind of code, record the exemption in `delivery-notes.md`.
6. Commit. Mark the task `[x]` in `build-plan.md` and fill the commit SHA. `[auto]`

## Execution order: waves

Before a phase starts, get its waves from the plan. Do not work the order out by hand:

```bash
# From the project root; <skills> is where the kit is installed (.cursor/skills, .claude/skills, ...)
python3 <skills>/sdd-check/scripts/validate-specs.py --waves specs/stories/<story-id>/build-plan.md
```

A wave lists the tasks whose dependencies are done (from `[P]` marks and `depends-on` lines). Run the waves in order.

- Tasks in one wave may run concurrently. If the agent can start subagents, give each one a task; subagents edit code and tests only, and the main agent commits each task after the wave, one commit per task. Without subagents, run the wave's tasks one by one.
- After each wave, run the full test suite before the next wave.
- If the script reports any error (`DEPENDS_*`, `TASK_*`, `NO_TASKS`), stop and fix the plan with the user. Do not guess an order.

## When a phase finishes

1. Run the full test suite. Retry a fix at most twice. If it still fails, stop and report. `[auto]`
2. Apply the drift protocol below.
3. Checkpoint commit: `checkpoint: <story-id> phase-<N>`. `[auto]`

## Drift protocol

Anything that disagrees with the spec is classified before it is coded. Do not decide "my reading is the right one" and write the code.

### Any one of these is BEHAVIORAL

- User-visible output changes (stdout/stderr wording, format, or order).
- Exit code, error code, or error type changes.
- A public signature changes (CLI flags, API contract, event shape).
- Persistence format or storage location changes.
- The way any acceptance criterion is judged changes.

If none of those hit, and the change is internal only (split a function, swap a data structure, move a package), it is LOCAL.

### Three levels

| Level | Meaning | What to do |
|-------|---------|------------|
| `LOCAL` | internal change, same external behavior | do it; add one row to the drift record in `delivery-notes.md` |
| `BEHAVIORAL` | any item in the list above | **stop**, explain, get approval; update the relevant part of `design.md`, then continue |
| `SPEC-SPLIT` | the code matches the parent ER, but `design.md` and the ER disagree | **stop**. Decide whether the ER or the design wins. If the ER wins, fix `design.md`. If the design wins, the ER goes through `sdd-revise`. Record either outcome in the ledger and make it visible in `audit-report.md` |

### One ledger

The drift ledger lives only in **section 3 of `delivery-notes.md`** (heading `偏差记录` or `Drift record`).

`design.md` has no drift section. It stores the corrected design. The ledger stores the history.

## Bug fixes after delivery (fast lane)

A bug found after a story is `done` is a defect, not drift. Drift is a decision taken while building against `design.md`; a defect is code that fails a spec that is still right. So a bug fix gets no new BR, ER, or slice, and it does not go in the drift ledger.

| Situation | Route |
|-----------|-------|
| Code contradicts an AC; the owning story (its `design.md` AC map lists the AC) is still open | Fix inside that story with this skill |
| Same, but the owning story is `done` | 1. List the **must-stay-unchanged ACs**: the other ACs whose code the fix touches. 2. Red: a regression test that fails on the bug. 3. Green: the fix; the unchanged ACs' tests pass before and after. 4. Add a row to that story's `delivery-notes.md` §4: the AC, the regression test, the fix commit, and `unchanged: AC-…`. Cite the AC id in the commit message. The story stays `done` |
| No story owns the AC yet | Not a bug — unbuilt scope. Open a slice with `sdd-slice` |
| Obvious defect where the spec is silent (crash, hang, data loss, security hole) | Fix + regression test. Log the spec gap as an open item in §6 Leftovers of the closest story's `delivery-notes.md`: `- [ ] spec gap: <behavior> has no AC (fixed in <sha>, test <TestXxx>) → sdd-revise`. If no story exists yet, put it in the commit message |
| The fix needs a decision on what the behavior *should* be, breaks a passing test, or contradicts `ready` prose | Not a bug fix. Stop → `sdd-revise` |

## Convergence (after every task, before the summary)

1. Read the AC map in section 5 of `design.md`. `[auto]`
2. For each AC, find the test and confirm it exists and passes. `[auto]`
3. A gap (no test, test misses the branch, AC not implemented) adds a task marked `[+]` and returns to the TDD loop. `[auto]`
4. Repeat until there is no gap. Two rounds with no progress: stop and report. `[gate]`

Retries fix a red test. Convergence fixes a missing acceptance criterion.

## After implementation

1. Walk the user through the architecture and demo each acceptance criterion. `[gate]`
2. Write `delivery-notes.md` from `templates/delivery-notes-template.md` (`status: in-review`): what shipped, decisions, drift ledger, lessons, leftovers. `[auto]`
3. If `project.md`, `tech-stack.md`, or an architecture note is now stale, propose a diff and write it only after approval. `[gate]`
4. Hand off: tell the user the next step is `Run sdd-audit for <story-id>`. **Do not set the story to `done`.** The story stays `in-review` until `sdd-audit` approves it. `[auto]`
5. After the audit approves, ask whether to `Archive` (move under `specs/stories/_archive/`), `Delete`, or `Skip`. `[gate]`

The summary template's required headings are `偏差记录` / `Drift record` and `收敛检查` / `Convergence check`.

## Rules

- Follow Phase → Task order. The only exception is `[P]`.
- A wrong `design.md` is fixed through drift, not by coding the "correct" reading.
- A task with no Red step is not done.
- Every coverage number comes from `specs/acceptance-gates.md`.

## Pitfalls

- After Green, rerun the whole test file. A new test can pass while breaking an old one.
- Read coverage per package, not only the total.
- One task, one commit. A checkpoint commit does not replace a task commit.
- Writing `done` at the end of a build skips the audit gate. Leave it to `sdd-audit`.
- "I'll just follow the ER" is SPEC-SPLIT, not LOCAL. If `design.md` and the ER disagree and you code the ER, stop and record it. Logging that as LOCAL is the usual misuse of this protocol.
