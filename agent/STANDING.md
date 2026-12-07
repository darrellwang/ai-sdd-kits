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
| **Quick change:** small feature inside one `ready` ER (≤ 3 ACs added/modified, no BR change, no non-negotiable / stack / gate change, one story) | `sdd-revise` quick mode: proposal + delta + compact story in one pass, **one** approval → build → audit → ARCHIVE |
| Impl-only, no user-visible behavior change | `sdd-build` in current slice; LOCAL in `delivery-notes.md`; do not edit ready prose |
| **Fast lane — bug fix:** code contradicts an existing AC | No new slice. Owning story still open → fix inside it with `sdd-build`. Owning story `done` → list the ACs the fix must leave unchanged, then fix + regression test; add the test, the fix commit and the unchanged ACs to that story's `delivery-notes.md` convergence table (§4). No story owns the AC yet → unbuilt scope → `sdd-slice` |
| **Fast lane — obvious defect where the spec is silent** (crash, hang, data loss, security hole) | Fix + regression test; log the spec gap as an open item in §6 Leftovers of the closest story's `delivery-notes.md` (no story yet: in the commit message), so `sdd-check` routes it to `sdd-revise` |
| A fix that needs a decision on what the behavior *should* be, breaks a passing test, or contradicts ready prose | Not a bug fix — a behavior change → `sdd-revise` |
| **Fast lane — no behavior change:** typos, formatting, comments, tests only | Edit directly; no workflow |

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
| Recommended | `python3 <kit>/scripts/install.py . --ide <cursor\|codebuddy\|claude\|copilot>` — skills + a managed block in `AGENTS.md`; re-run to upgrade |
| Manual | Copy this file to the product repo root as `AGENTS.md`; Claude Code also needs `@AGENTS.md` in `CLAUDE.md` |
| Cursor without `AGENTS.md` (manual only) | `agent/cursor/sdd-agent-kit.mdc` into `.cursor/rules/` — **instead of** `AGENTS.md`, never both. `install.py` always writes `AGENTS.md`, so it removes this rule |

Keep the rules in one place: every supported tool reads `AGENTS.md`, so a second copy is loaded twice.
