---
name: sdd-audit
description: 对 Story 实现进行六维度代码评审。当用户要求"Run sdd-audit"、"audit this story"、评审某个 Story 的代码变更时使用。以资深实现评审员视角检查计划符合性、风格符合性、正确性与安全性、新增测试、测试结果与不可协商条款符合性，产出按 Critical/High/Medium/Low 排序的 audit-report.md；Critical/High 禁止忽略，必须走复评闭环。
---

# Audit a story

Review the story as a senior implementer. The review target is the commit range recorded in `build-plan.md`.

## Preconditions

- `design.md` and `build-plan.md` exist, and `build-plan.md` has commit SHAs filled in.
- Section 5 of `design.md` is an AC map that can be checked line by line. If it is missing, stop and say so. Plan compliance has nothing to judge without it.
- `specs/acceptance-gates.md` and `specs/non-negotiables.md` exist (otherwise run `sdd-init`).

## Six dimensions (all of them)

### 1. Plan compliance

- Every task in `build-plan.md` is implemented.
- Every row of the AC map in section 5 of `design.md` has a real test that passes. Record that in the report's AC table.
- Look for ghost changes: commits that are not part of this story. A bug-fix commit added after `done` through the `sdd-build` fast lane is not a ghost when §4 of `delivery-notes.md` lists it with its regression test.
- Read section 3 of `delivery-notes.md`. A row marked LOCAL that changes user-visible behavior is a High finding.
- A fast-lane bug fix whose regression test asserts behavior that no AC states, and that is not logged as a spec gap in §6, changed behavior instead of restoring it. That is a High finding: it belonged in `sdd-revise`.
- A fast-lane row in §4 must name the ACs it left unchanged. If one of their tests now fails, that is High; if the `unchanged:` list is missing, that is Medium.

### 2. Style compliance

- Check `specs/code-style-guide/` item by item.
- A style breach is **high**. The style guide is a contract, not a suggestion.

### 3. Correctness and safety

- Logic: edges, empty values, races, leaks.
- Security: hardcoded secrets, PII in logs, injection, unsafe file permissions.
- Errors: swallowed errors, messages with no context.

### 4. New tests

- Every new behavior has a test. A pure refactor is protected by tests that already existed.
- Assertions check behavior, not implementation details. A test that cannot fail is a finding.

### 5. Test results

- Run the suite and the coverage command. Record the real output.
- Compare coverage with `specs/acceptance-gates.md`. Do not use a number hardcoded in this skill. If an exemption applies, confirm `delivery-notes.md` records it.

### 6. Non-negotiables

- Check each principle in `specs/non-negotiables.md`.
- A breach is **Critical**. It cannot be closed by "ignore". Fix it, or the user explicitly revises the non-negotiable and the revision is versioned.

## Drift check (read-only, extra)

- Can each AC in `design.md` be found on the parent ER? A downstream item with no upstream is a ghost.
- Is each parent AC claimed by this story or another? An upstream item with no downstream is an unkept promise.
- Is every `SPEC-SPLIT` in the drift ledger closed?

If the drift looks systemic, tell the user to run `sdd-check`.

## Output: `audit-report.md`

Write `specs/stories/<story-id>/audit-report.md` from `templates/audit-report-template.md`.

- Order findings Critical → High → Medium → Low.
- Each finding has a location (`file:line`), a dimension, a description, and a **fix diff**.
- End with `APPROVE`, `APPROVE_WITH_COMMENTS`, or `REQUEST_CHANGES`.

Required headings: `总体结论` or `Overall verdict`, and `处理记录` or `Resolution log`.

## After the review

| Severity | Allowed handling |
|----------|------------------|
| Critical | A (auto-fix) or B (user fixes). **Do not ignore.** |
| High | A or B. **Do not ignore.** |
| Medium | A / B / C (ignore only with a reason recorded under leftovers in `delivery-notes.md`) |
| Low | A / B / C (same) |

- **A** Apply the diff, rerun tests, update the report.
- **B** Leave it for the user.
- **C** Ignore. Medium and Low only, with a reason and a destination.

## Re-review

While a Critical or High is open:

1. The verdict is `REQUEST_CHANGES`. Do not set the story to `done`. The report stays `in-review`.
2. After the fix, review again. Set `re-review-of` to the previous report id.
3. The new report lists each previously open item and how it closed.

## Closing the story

This skill is the only writer of a story's `done` (see the status table in `sdd-init`). On `APPROVE` or `APPROVE_WITH_COMMENTS` with no open Critical or High: `[auto]`

1. Set `status: done` and today's `updated` on `design.md`, `build-plan.md`, `delivery-notes.md`, `audit-report.md`, and `runtime-env.md` if it exists.
2. Set the story's row in `specs/slice-registry.md` to `done`.
3. If every story of the parent ER is now `done`, say that the ER can move to `done` (`sdd-check` reports it as `STATUS_PROMOTABLE`). Do not move the ER yourself.

On any other verdict, leave every status as it is.

## Severity

| Level | Meaning | Examples |
|-------|---------|----------|
| Critical | wrong behavior, data loss, a security hole, or a broken non-negotiable | hardcoded secret, a race that corrupts state, a new dependency under "zero dependencies" |
| High | broken spec contract, missing AC, mis-classified drift | style breach, AC not implemented, BEHAVIORAL recorded as LOCAL, a behavior change passed off as a fast-lane bug fix |
| Medium | maintainability, missing tests | no test for an edge, error text with no context |
| Low | polish | a clearer name, a redundant comment |

## Pitfalls

- Run the tests first. If they do not pass, the verdict is `REQUEST_CHANGES`. Do not finish all six dimensions.
- Do not review personal taste. Cite a requirement that is written down.
- Every finding needs a concrete fix. If you cannot write the diff, downgrade it to a discussion item.
- Do not invent an AC map from memory. If the map is missing, stop.
