# SDD Agent Kit — Overview

> SDD Agent Kit (repository and plugin name `ai-sdd-kits`) is a spec-driven development kit for AI IDEs: specs live in git, trace links are computable, delivery happens in work-slices, published changes go through deltas.
>
> Kit version **2.1** (2026-12-08; source of truth: `.claude-plugin/plugin.json`, history: [CHANGELOG](../CHANGELOG.md)) · 中文：[中文](./sdd-kit-overview_cn.md)

## Problem focus

When humans and agents share a codebase, three failure modes dominate:

1. Behavior changes land in code first; specs lag or never appear.
2. The same gate numbers are copied into many files and drift.
3. Reviews rely on taste instead of acceptance-item evidence.

SDD Agent Kit keeps the editable truth in-repo (Markdown/YAML) and watches structure/links with a zero-dependency validator.

## Working covenants

Labeled `CV1`…`CV7` (CV = covenant; this kit’s own IDs; the `C1`… headings in the `sdd-score` rubric are scoring dimensions, not covenants). Treat breaches as merge blockers.

| ID | Covenant | How it shows up |
|----|----------|-----------------|
| CV1 | Specs are plain text in the repo | Markdown + YAML frontmatter under `specs/`; no external wiki or tracker as the master copy |
| CV2 | One authoritative home | Gates only in `acceptance-gates.md`; drift ledger only in `delivery-notes.md` |
| CV3 | Items are decidable and proven by tests | Falsifiable requirement sentences; Gherkin + `[AC-NNN]`; every AC is `verifies`-linked to a test |
| CV4 | Trace is computable; formats are locked | `sourced-from` / `owned-by` + `covers` / `verifies`; locked templates and checkbox tokens; checked by `validate-specs.py` |
| CV5 | Published specs change only by delta | Status is only `draft` / `in-review` / `ready` / `done` / `cancelled`; from `ready` on, behavior changes go through `sdd-revise` (ADDED / MODIFIED / REMOVED, merged on archive) |
| CV6 | Humans decide at marked gates | Steps tagged `[auto]` or `[gate]`; confirm before write; approve behavioral drift and published-spec revisions |
| CV7 | Process scales with risk | Fast lanes for bug fixes and no-behavior changes; the full chain only when behavior is being decided or changed |

## Asset model

| Asset | Role | Notes |
|-------|------|-------|
| Skill | One procedure for the agent | `skills/<name>/` |
| Workflow | Ordered skills | See full lifecycle below (path of 1 / N) |
| Agent | Skills + workflow + standing instructions | `agent/STANDING.md` (+ IDE adapters) |

Skill load order: **Index** → **Load** → **Run**.

### Agent standing instructions

Standing rules choose Workflows and hard stops every session; they do **not** replace Skill bodies.

| File | Role |
|------|------|
| `agent/STANDING.md` | Canonical English text; copy to product-repo `AGENTS.md` |
| `agent/cursor/sdd-agent-kit.mdc` | Cursor `alwaysApply` rule — alternative to `AGENTS.md`, not in addition |
| `agent/STANDING_cn.md` | Chinese text |

```bash
python3 scripts/install.py /path/to/app --ide cursor   # cursor | codebuddy | claude | copilot
```

It writes the standing instructions into one managed block in `AGENTS.md` (the single source every supported tool reads). The Cursor rule is an alternative for repos without `AGENTS.md` — use one or the other, never both.

## Twelve skills

### Engineering workflow

`sdd-init`, `sdd-derive`, `sdd-slice`, `sdd-build`, `sdd-audit`, `sdd-revise`, `sdd-check`.

### Product specs

`sdd-biz`, `sdd-score`, `sdd-heal`, `sdd-clarify`, `sdd-prio` (optional).

## Full lifecycle

One chain: **write decidable specs into the repo, deliver in work-slices against those specs; change published behavior only through deltas.**

### First project (path of 1)

Product side brings “what we want” to `ready`; engineering derives ER from the skeleton + BR, then slices, builds, and audits.

```
sdd-init
  (skeleton / non-negotiables / gates)
      │
      ▼
┌────────── Product ──────────┐
│                             │
│  sdd-biz (draft-first)     │
│      │                      │
│      ▼                      │
│  sdd-score                 │
│      │pass         │fail    │
│      │             ▼        │
│      │        sdd-heal /   │
│      │        sdd-clarify ─┘ (may loop)
│      ▼
│  human → BR ready
│  (optional: sdd-prio)
└──────────┬──────────────────┘
           ▼
┌────────── Engineering ──────┐
│  sdd-derive (BR→ER)        │
│      │                      │
│      ▼                      │
│  sdd-slice (design+plan)   │
│      │                      │
│      ▼                      │
│  sdd-build (TDD)           │
│      │                      │
│      ▼                      │
│  sdd-audit (6-dim)         │
│      │                      │
│      ▼                      │
│  sdd-check                 │
└─────────────────────────────┘
```

Existing codebase: still `sdd-init` first (read-only) → backfill BR/ER → risk-ordered slices → same build/audit/check. See [usage guide](./sdd-kit-usage-guide.md).

### Iteration (path of N)

After specs are `ready` / `done`, behavior changes go through deltas — never edit published prose in place.

```
sdd-check
  (drift / broken links / gaps)
      │
      ▼
sdd-revise  PROPOSE
  (proposal + deltas)
      │
      │ ──approve──→
      ▼
sdd-slice (design + plan)
      │
      ▼
sdd-build (TDD)
      │
      ▼
sdd-audit (6-dim)
      │
      ▼
sdd-revise  ARCHIVE
  (dry-run → deterministic merge → archive)
      │
      ▼
sdd-check
  (recheck: zero Critical)
```

### Cross-cutting (anytime)

| Skill | Role |
|-------|------|
| `sdd-check` | Full `specs/` structure and trace check |
| `sdd-clarify` | Deep ambiguity scan before finalize |
| `sdd-prio` | Investment band A…F (optional) |
| `sdd-heal` | Repair BR/ER from score gaps |

### Stage index

| Area | Skill | Role |
|------|-------|------|
| Product | `sdd-biz` | Draft a BR (FR / NFR / success criteria) |
| Product | `sdd-score` | Quality gate |
| Product | `sdd-heal` / `sdd-clarify` | Close gaps or remove ambiguity |
| Engineering | `sdd-init` | Spec skeleton (empty-repo / existing-codebase) |
| Engineering | `sdd-derive` | BR → ER (`EN-*` + `[AC-NNN]`) |
| Engineering | `sdd-slice` | `design.md` + `build-plan.md` |
| Engineering | `sdd-build` | TDD plus `delivery-notes.md` |
| Engineering | `sdd-audit` | Six-dimension audit, including non-negotiables |
| Evolution | `sdd-revise` | Delta proposal and archive merge for published specs |
| Cross-cutting | `sdd-check` | Consistency check |

### Trace model

Docs: `BZ-*` —sourced-from→ `EN-*` —sourced-from→ slice `design.md` (`owned-by` for slice artifacts).

Items: `FR-*` —covers→ `ENQ-*` —covers→ `[AC-NNN]` —verifies→ plan task → test.

## Validation

```bash
python3 skills/sdd-check/scripts/validate-specs.py specs/
```

## Install

One command, in the [quickstart](./quickstart.md). IDE paths, manual copy, and what to commit: [usage guide](./sdd-kit-usage-guide.md) §2. The worked example is the [sample walkthrough](./sample-walkthrough.md).

## Repository layout

```
ai-sdd-kits/
├── skills/                 # 12 skills
├── agent/                  # standing instructions (STANDING + Cursor rule)
├── samples/memo-box/       # local memo-inbox CLI sample
└── docs/                   # English, with *_cn.md Chinese copies
```

## Design choices

### We keep

- Specs and code in one repo
- Item-level IDs + machine validation
- Deltas for published behavior changes
- Single drift ledger (`delivery-notes.md`)
- Human gates on irreversible decisions

### We refuse

- Vendor/IDE lock-in as a hard dependency
- Priority banding as a quality hard gate
- Duplicated coverage numbers
- In-place edits of `ready` behavior text

### Relative stance

Compared with checklist-style spec kits, this kit emphasizes a zero-dependency validator, an explicit post-publish revise protocol, and a three-way drift classification (LOCAL / BEHAVIORAL / SPEC-SPLIT). The sample domain is a local memo inbox CLI rather than a generic todo demo. A point-in-time comparison is in [sdd-frameworks-comparison.md](./sdd-frameworks-comparison.md) (Chinese; background, not part of the reading order).
