---
name: sdd-check
description: 对 specs/ 全量制品做跨文档一致性体检。当用户要求"Run sdd-check"、"check spec consistency"、"检查规格一致性"、"BR 改了下游有没有跟上"、或在发布前做规格审计时使用。只读操作，先跑确定性校验脚本，再生成 FR↔ENQ↔AC↔Task↔Test 覆盖矩阵，报告未兑现承诺、幽灵需求、断链、状态矛盾四类问题。
---

# Check spec consistency

Answer the question `sdd-audit` does not: do the specs still agree with each other?

`sdd-audit` reviews one story's code. This skill reviews the `specs/` tree. It is **read-only**. It writes nothing except the report the user asked for, and it produces a fix list.

## Preconditions

- `specs/` exists and contains `biz-req/`, `eng-req/`, and `stories/` (otherwise run `sdd-init`).

## Protocol

### Step 1: Deterministic check `[auto]`

```bash
# From the project root; <skills> is where the kit is installed (.cursor/skills, .claude/skills, ...)
python3 <skills>/sdd-check/scripts/validate-specs.py specs/
```

The script checks what a machine can decide: required frontmatter (a key left empty counts as missing), `status` / `artifact-kind` vocabularies, id shape, resolvable `sourced-from` / `owned-by` / delta `target` (one id each, not a list), existing `covers` / `verifies` targets, required sections, leftover placeholders, the `commit-range` shape on audit reports, and task dependencies in `build-plan.md`. A `depends-on` item must read `Task N.M` (or `none`) and name an existing task in the same or an earlier phase, with no cycles: `DEPENDS_UNPARSED` / `DEPENDS_BROKEN` / `DEPENDS_LATER_PHASE` / `DEPENDS_CYCLE`; duplicate or unreadable task headings are `TASK_DUPLICATE` / `TASK_HEAD_INVALID`. `--waves <build-plan.md>` prints the execution waves that `sdd-build` follows, and exits 1 with `NO_TASKS` when it finds no task.

Status conflicts (`STATUS_CONFLICT`, warning) cover both `sourced-from` children and the `owned-by` artifacts of a story: a child that is `ready` or `done` while its parent is not yet `ready`, and a live child under a `cancelled` parent. An AC that a story maps but its parent ER does not define yet is `AC_ORPHAN` (error), unless an open change delta whose `target` is that ER adds it: then it is `AC_PENDING_DELTA` (info) until `sdd-revise` archives the change.

Required section headings may be Chinese or English. One of the aliases is enough for each section:

| Kind | Accepted heading text |
|------|------------------------|
| business-requirement | 问题陈述 / Problem statement; 范围 / Scope; 功能需求 / Functional requirements; 非功能需求 / Non-functional requirements |
| engineering-requirement | 工程目标 / Engineering goal; 功能规格 / Functional specification; 验收标准 / Acceptance criteria; 覆盖自检 / Coverage check |
| story-design | 代码触点分析 / Code touchpoint analysis; 设计决策 / Design decisions; 验收标准 / Acceptance criteria |
| implementation-plan | 完成定义 / Definition of done |
| implementation-summary | 偏差记录 / Drift record; 收敛检查 / Convergence check |
| audit-report | 总体结论 / Overall verdict; 处理记录 / Resolution log |
| change-proposal | 变更理由 / Reason for change; 影响面 / Impact; Delta |

English aliases ignore case (`Acceptance Criteria` matches). Headings inside fenced code blocks do not count. A heading that only says "Out of Scope" does not count as Scope. Use one language inside a single document.

Frontmatter subset: `key: value` scalars (optional single or double quotes) and `key:` followed by `- item` lists. Inline lists, nested maps, and `|` / `>` blocks are `FM_UNSUPPORTED` (warning). That field is ignored and then reported as missing if it was required.

Fix script errors before the semantic pass. A semantic judgment on a broken parse is misleading.

### Step 2: Coverage matrix `[auto]`

```
FR-001 ─┬─ ENQ-001 ─┬─ AC-001 ─┬─ Story-A / Task 1.1 ─── TestStartCreatesMemo ✅
        │           │          └─ ...
        │           └─ AC-002 ──── Story-A / Task 1.2 ─── TestStartRejectsDup ✅
        └─ ENQ-002 ──── AC-003 ──── ❌ no story claims this
```

Sources: FR/NFR tables on the BR, ENQ/NFR tables and `[AC-NNN]` scenarios on the ER, the AC map in `design.md`, `verifies` on the plan, and the convergence table in `delivery-notes.md`.

### Step 3: Four problem classes `[auto]`

| Class | Meaning | Severity | Typical cause |
|-------|---------|----------|----------------|
| Unkept promise | an upstream item has no downstream (FR with no ENQ, ENQ with no AC, AC with no story, AC whose story names no passing test) | High | a scenario was dropped while slicing, or its test was never written |
| Ghost requirement | a downstream item has no upstream (`covers` points at a missing FR, an AC is not on the parent ER) | High | a requirement was added during implementation |
| Broken id | `sourced-from` / `owned-by` / `covers` / `verifies` points at nothing | Critical | an id changed or a file was deleted |
| Status conflict | a child is more mature than its parent, or the parent is `cancelled` and the child is not | Medium | the status table was not followed |

Also look for:

- Orphan files under `specs/` that no chain cites.
- Reused ids inside one BR, including reuse after deletion.
- An open `SPEC-SPLIT` in `delivery-notes.md` whose ER was neither updated nor given a change.
- Open spec-gap items (`- [ ] spec gap: …`) in §6 of any `delivery-notes.md`: behavior fixed through the fast lane that no AC states yet.

### Step 4: Report `[auto]`

Write `specs/integrity-report.md` from `templates/integrity-report-template.md`, or print it in the chat if the user asks for that only.

Include the matrix, the four problem lists (by severity, each with a concrete fix and the skill that owns it), and a health summary.

### Step 5: Route fixes `[gate]`

This skill does not edit the specs. It only routes:

| Problem | Route |
|---------|-------|
| ER missing items, ids, or trace | `sdd-heal` |
| an AC needs a new story | `sdd-slice` |
| upstream behavior must change | `sdd-revise` |
| an open spec-gap leftover | `sdd-revise` (add the AC), then tick the item |
| the wording is ambiguous | `sdd-clarify` |
| a status field is wrong | correct it from the table in `sdd-init` |

## When to run

| When | Why |
|------|-----|
| after each story | catch drift early |
| after `sdd-revise` archives | a delta merge is where links break |
| before release | the release check |
| when taking over a repo | the matrix is the map |

## Pitfalls

- Read-only is the point. If this skill starts editing, people will stop running it.
- Run the script before any semantic reading. An illegal tree makes the model's judgment confident and wrong.
- Zero Critical is not "healthy". The script cannot tell whether an AC is the right AC. This skill does not replace `sdd-score`.
- A huge matrix should be grouped by ER, with the broken branches first.
