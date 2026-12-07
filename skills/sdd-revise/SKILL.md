---
name: sdd-revise
description: 管理已发布规格的迭代变更。当用户要求"Run sdd-revise"、"revise a published spec"、需要修改已 ready/done 的 BR/ER 行为、提出新的变更提案、或"Quick change" / "快速变更"（在已发布 ER 内加小功能的快速模式）时使用。以 delta（ADDED/MODIFIED/REMOVED 条目）描述差异而非重写全文，经批准后驱动 Story 实现，完成后确定性合并回上游规格并归档。
---

# Revise a published spec

This skill answers "how do we change it the 2nd through Nth time". The first build is `sdd-derive` → `sdd-slice`. **Once a spec is `ready`, a behavior change goes through this skill.** Do not edit the published prose in place.

In-place edits make finished stories' `sourced-from` and AC links look intact while they point at different text.

## Does this change belong here?

| Change | This skill? |
|--------|-------------|
| behavior, interface, or acceptance criteria of a published ER | yes |
| add or remove an FR, ENQ, or AC | yes |
| BR scope or success metrics | yes |
| typos, formatting, comments, extra tests | no, edit directly |
| bug fix: code contradicts an existing AC, or an obvious defect (crash, data loss) where the spec is silent | no, fast lane — see "Bug fixes after delivery" in `sdd-build` |
| a "fix" that needs a decision on what the behavior should be | yes |
| quality repair that does not change behavior (missing section, id, clarification) | no, `sdd-heal` |
| a draft that is not yet `ready` | no, edit directly |

If it is unclear, ask two questions: does the change need a decision on what the behavior *should* be, and would it make a test that already passed fail? A yes to either makes it a change.

## Quick mode (small feature)

For a small addition inside one published ER, proposing and slicing happen in one pass with **one** approval. Trigger: `Quick change: <one line>`.

**Eligible only if all of these hold.** Otherwise use the three phases below.

- It stays inside one existing ER and touches no BR (no FR added or removed).
- It adds or modifies at most 3 ACs and removes none.
- It does not touch `non-negotiables.md`, `tech-stack.md`, or `acceptance-gates.md`.
- It fits in one story with one phase.

**Steps**

1. `[auto]` Write `proposal.md` (title starts with `Quick:`) and the delta, then a compact story with `sdd-slice` (see "Compact form" there).
2. `[gate]` One approval covers the proposal, the delta, and the story.
3. `sdd-build` → `sdd-audit` as usual.
4. ARCHIVE as usual: dry-run, merge, `sdd-check`.

If a condition stops holding part-way (a fourth AC, a BR change, a non-negotiable conflict), stop and continue as a full change. Nothing written so far is wasted.

Quick mode skips the separate slice approvals. It never skips the delta, the human approval, TDD, the audit, or the archive merge.

## Three phases

### Phase 1: PROPOSE `[gate]`

1. Id: `CH-<NNN>-<kebab-case-desc>`.
2. Create the proposal from `templates/proposal-template.md`:

```
specs/changes/CH-<NNN>-<desc>/
├── proposal.md
└── deltas/
    └── EN-CORE-001.md
```

Required proposal headings: `变更理由` or `Reason for change`, `影响面` or `Impact`, and `Delta`.

3. Impact, listed item by item. "Small impact" is not an analysis.
   - Upstream ids (FR / ENQ / AC).
   - Finished stories and tests.
   - Any conflict with `specs/non-negotiables.md`.
4. Write delta files from `templates/delta-template.md`.
5. Set the proposal to `in-review` and ask for approval. On approval, the user's decision moves the proposal to `ready`. Each delta's frontmatter names its upstream in `target:`.

### Phase 2: IMPLEMENT

1. Open a story with `sdd-slice`. `design.md` still `sourced-from`s the original ER. The AC map cites the **new AC ids** in the delta.
2. Run `sdd-build` → `sdd-audit`. This skill does not redefine TDD or review.

Until the archive merge, the parent ER does not define the new ACs yet. `sdd-check` reads open deltas (`status` not `done` / `cancelled`, `target:` naming the ER) and reports those ACs as `AC_PENDING_DELTA` (info), not `AC_ORPHAN`. That info is expected during this phase and disappears after ARCHIVE. An AC that is in neither the ER nor an open delta is still an error.

### Phase 3: ARCHIVE `[gate]`

Archive only after every related story is `done` and the audit passed.

1. Dry-run the merge. Show the full diff that would land on the upstream spec.
2. After confirmation, merge by the rules below.
3. Append a row to the upstream spec's revision log, citing the change id, and set `updated`.
4. Move the change directory to `specs/changes/_archive/<YYYY-MM-DD>-CH-<NNN>-<desc>/` and set `status: done`.
5. Run `sdd-check` and require zero Critical. A delta merge is where links break.

## Delta syntax

~~~markdown
## ADDED

### ENQ-007 (covers: FR-003)

| Trigger / input | Handling | Output | Error path |
|-----------------|----------|--------|------------|
| ... | ... | ... | ... |

### [AC-012] scenario name (covers: ENQ-007)

    Scenario: [AC-012] ...
      Given ...

## MODIFIED

### ENQ-003

- **Was**: quoted original
- **Now**: new text
- **ACs affected**: AC-005 (how it is judged changed)
- **Tests affected**: `TestXxx` (assertions need an update)

## REMOVED

### ENQ-004

- **Why**: reason
- **Id**: kept and marked "removed (CH-007)". Do not reuse it.
- **Stories affected**: list and what happens to each
~~~

## Merge rules

The merge is reproducible. The agent does not "integrate by judgment".

| Op | Rule |
|----|------|
| `ADDED` | append to the end of the matching upstream section. An id collision **stops** the merge. Do not renumber. |
| `MODIFIED` | replace the item with that id. A missing id **stops** the merge. |
| `REMOVED` | replace the body with a tombstone "removed (CH-<NNN>)". **Keep the id.** |
| Conflict | if any op cannot be applied exactly, roll the whole merge back and hand it to a person |

The tombstone lets an old story's AC still resolve to "removed" instead of a broken link.

## Pitfalls

- A delta is the difference, not a full rewrite. Pasting the upstream section hides the change.
- Do not archive early. Merging a delta before the story exists describes a system that is not there yet.
- Ids are never reused. A new item after `REMOVED` gets a new id.
- Do not open a change for a typo. If trivia goes through the gate, people route around the gate.
- One change, one theme. Unrelated edits in one proposal make the impact list meaningless.
