# Quickstart (5 minutes)

> The shortest path through SDD Agent Kit. Full detail: [usage guide](./sdd-kit-usage-guide.md).
>
> 中文：[中文](./quickstart_cn.md)

## 1. Ten terms

| Term | Plain meaning | Where it lives |
|------|---------------|----------------|
| BR (business requirement) | What we want and why, in business words. Items: `FR-*` functional, `NFR-*` non-functional, `SC-*` success criteria | `specs/biz-req/BZ-*/` |
| ER (engineering requirement) | What the system must do, derived from a BR. Items: `ENQ-*`, each `covers` an FR | `specs/eng-req/EN-*/eng-spec.md` |
| AC `[AC-NNN]` | One Gherkin scenario that decides pass/fail for an ENQ | inside the ER |
| Slice (story) | One implementation unit: `design.md` + `build-plan.md`; each task `verifies` an AC | `specs/stories/<id>/` |
| Gate | Coverage and other thresholds. One home only | `specs/acceptance-gates.md` |
| Non-negotiables | Project rules every change must respect | `specs/non-negotiables.md` |
| Drift | Code diverged from the design during build: LOCAL (internal only), BEHAVIORAL (needs approval), SPEC-SPLIT (design and ER disagree) | the slice's `delivery-notes.md` |
| Delta | How a `ready` spec changes: ADDED / MODIFIED / REMOVED items, merged back on archive | `specs/changes/CH-*/` |
| Score / heal / clarify | Grade a spec / fix the gaps the grade found / ask at most 5 questions about ambiguity | — |
| Status | `draft` → `in-review` → `ready` → `done` (or `cancelled`) | YAML frontmatter |

## 2. Install (1 minute)

```bash
# In your product repo (on Windows: python)
python3 /path/to/ai-sdd-kits/scripts/install.py . --ide cursor   # or codebuddy / claude / copilot
```

Re-run the same command to upgrade. Then say `Run sdd-init` in the agent chat.

## 3. Pick your lane

| You want to… | Say in the agent chat | What runs |
|--------------|-----------------------|-----------|
| Start SDD in a repo | `Run sdd-init` | `sdd-init` |
| Build a new feature | `Write a business requirement: <one line>` | `sdd-biz` → `sdd-score` → `sdd-derive` → `sdd-slice` → `sdd-build` → `sdd-audit` |
| Change behavior that is already `ready` | `Propose a change: <one line>` | `sdd-revise` → slice → build → audit → `sdd-revise` archive |
| Add a small feature to a `ready` ER (≤ 3 ACs, no BR change) | `Quick change: <one line>` | `sdd-revise` quick mode: one approval → build → audit → archive |
| Fix a bug | Fast lane: fix + regression test; no new slice | `sdd-build` rules, no new spec |
| Typos, formatting, tests only | Edit directly | no skill |
| Check consistency (anytime, CI) | `Run sdd-check` | `sdd-check` |

One question picks the lane: **does this change need a decision on what the behavior should be, or make an already-passing test fail?** Yes → `sdd-revise`. No → fast lane.

## 4. Try it on the sample (3 minutes)

```bash
python3 skills/sdd-check/scripts/validate-specs.py samples/memo-box/specs
```

Then follow one trace link by hand in `samples/memo-box/specs/`:

1. `biz-req/BZ-00001/…-spec.md` — `FR-001`: `start <name>`
2. `eng-req/EN-CORE-001/eng-spec.md` — `ENQ-001` covers `FR-001`; its Gherkin scenarios carry `[AC-001]` …
3. `stories/EN-CORE-001-memo-lifecycle/build-plan.md` — Task 1.1 `verifies: AC-001` and names its test

Break one link (say, change `verifies: AC-001` to `AC-999` in a copy) and re-run the validator: it reports `VERIFIES_BROKEN` and exits 1.

## 5. Where next

- [Usage guide](./sdd-kit-usage-guide.md) — every scenario, every IDE
- [Kit overview](./sdd-kit-overview.md) — covenants and full lifecycle
- [Sample walkthrough](./sample-walkthrough.md) — the memo-box sample end to end
