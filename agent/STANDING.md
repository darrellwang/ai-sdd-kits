# SDD Agent Kit — Agent standing instructions

> The kit’s **Agent** asset: standing constraints beyond Skills (procedures) and Workflows (sequences).  
> Install into the product repo so every session inherits them. **Does not replace** each Skill’s `SKILL.md`.

## How to work

1. This repo uses SDD Agent Kit: editable truth lives only in-git under `specs/` (Markdown + YAML).
2. Spec procedures must follow installed Skills (read full `SKILL.md` first). Do not freestyle behavior or spec edits.
3. Pick a Workflow from the table below unless the user names a Skill.

## Hard rules (stop and explain on breach)

| # | Rule |
|---|------|
| 1 | Specs in `ready` (or published): **no in-place behavior edits** → use `sdd-revise` |
| 2 | Gate numbers (e.g. coverage): **only** in `specs/acceptance-gates.md` |
| 3 | Implementation drift: **only** in the slice’s `delivery-notes.md` (LOCAL / BEHAVIORAL / SPEC-SPLIT) |
| 4 | Behavioral drift, published-spec revisions, non-negotiable changes: **human approval** before write |
| 5 | Before writing specs or behavior code: list paths / summary; ask on `[gate]` steps |

## Scenario → default Workflow

| Scenario | Sequence |
|----------|----------|
| First project (path of 1) | `sdd-init` → `sdd-biz` → `sdd-score` → (`sdd-heal` / `sdd-clarify`) → human BR ready → `sdd-derive` → `sdd-slice` → `sdd-build` → `sdd-audit` → `sdd-check` |
| Existing codebase first adopt | `sdd-init` (read-only infer) → backfill BR/ER for key capabilities → risk-ordered slices → build / audit / check |
| Iteration (path of N) | `sdd-check` → `sdd-revise` PROPOSE (approve) → slice → build → audit → `sdd-revise` ARCHIVE → `sdd-check` |
| Impl-only, no user-visible behavior change | `sdd-build` in current slice; LOCAL in `delivery-notes.md`; do not edit ready prose |

`sdd-prio` is optional; skipping it does not fail quality gates.

## Trace & format

- Docs: `BZ-*` → `EN-*` → slice `design.md` (`sourced-from` / `owned-by`)
- Items: `FR-*` → `ENQ-*` → `[AC-NNN]` → plan tasks → tests (`covers` / `verifies`)
- Status only: `draft` / `in-review` / `ready` / `done` / `cancelled`
- Acceptance must be decidable (Gherkin + `[AC-NNN]`); requirements falsifiable

## Session opener

```
Follow SDD Agent Kit standing instructions.
Stage: <skill name or workflow scenario>
Paths: <specs/... or story id>
Read the Skill SKILL.md first; ask on [gate] steps.
```

## Install

| Target | Example |
|--------|---------|
| Portable | `cp agent/STANDING.md AGENTS.md` at product repo root |
| Cursor | `cp agent/cursor/sdd-agent-kit.mdc .cursor/rules/` |
| CodeBuddy | Project rules / memory, or root `AGENTS.md` |

Skills still install under `.cursor/skills/` or `.codebuddy/skills/`.
