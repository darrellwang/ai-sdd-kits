---
name: sdd-biz
description: 生成业务需求规格（BR）。当用户要求"生成业务规格"、"write a business requirement"、"写一份 BR"、"draft a BR"、或启动新业务需求梳理时使用。默认草稿优先模式：先据初始描述生成完整草稿并标注 [NEEDS CLARIFICATION]，再仅就标记处访谈；可选 --thorough 走 7 阶段深度访谈。产出带 YAML frontmatter、FR/NFR/SC 条目级编号的 BR 文档，并串联质量门禁。
---

# Generate a business requirement

A BR answers why, for whom, and what. It does not answer how to build it.

## Modes

| Mode | Trigger | When | Cost |
|------|---------|------|------|
| **Draft-first** (default) | `生成业务规格：<description>` or "draft a BR: …" | the user already has a clear idea | low, usually ≤3 rounds |
| **Thorough** | `生成业务规格 --thorough` | the need is vague | high, 7 phases |

Draft generation is `[auto]`. Clarification and confirmation are `[gate]`. The default mode asks only where the input is actually uncertain.

## Mode A: Draft-first (default)

1. Take the initial description. Do not interview yet. `[gate]`
2. Write a full BR draft from `templates/biz-spec-template.md`, all sections. `[auto]`
   - Write what the description reasonably supports.
   - Where it does not, mark `[NEEDS CLARIFICATION: <the question>]` in place. Do not invent the answer.
   - At most 3 marks, summarized in the open-questions section. More than 3 means the input is too thin: switch to mode B.
3. Ask about the marks one at a time. `[gate]`
4. Fill the answers, show the diff, and write the file at `status: draft` after confirmation. `[gate]`

These fields must be asked, never inferred: metric baselines, target values, scope tradeoffs, and priority.

## Mode B: Thorough (`--thorough`)

One question at a time. End each phase with a summary and wait for confirmation. Append each phase to the draft so the user can say "revise phase N".

| Phase | Collect | Output |
|-------|---------|--------|
| 1 Problem and vision | the business problem and a one-line target state | sections 1–2 |
| 2 Users and scenarios | persona and key scenarios | section 3 |
| 3 Goals and measures | baseline → target → how measured → time window | section 4 (`SC-NNN`) |
| 4 Scope | in/out, with a reason and a destination for each out item | section 5 |
| 5 Functional requirements | priority, value, rules, edges | section 6 (`FR-NNN`) |
| 6 Non-functional requirements | performance, availability, compliance, retention | section 7 (`NFR-NNN`) |
| 7 Risks and milestones | business risks, external dependencies, milestones | section 8 |

Close scope (phase 4) before functional requirements (phase 5). Otherwise the feature list grows without a bound.

## Item ids (both modes)

| Section | Id | Use |
|---------|----|-----|
| Success measures | `SC-001` | did the business goal happen |
| Functional requirements | `FR-001` | a downstream ER uses `covers: FR-001` |
| Non-functional requirements | `NFR-001` | NFR mapping on the ER |

Ids are never reused. A removed item keeps its id and is marked removed.

## After the draft

1. `sdd-score` (required). `[auto]`
   - ≥ 90%: `sdd-score` moves the BR to `in-review`. This skill writes `draft` only. The user confirms before `ready`.
   - < 90%: suggest `sdd-heal` (at most 5 rounds).
2. `sdd-prio` (optional). `[gate]`
   - Ask. It matters when several BRs compete. A single BR can skip it.
   - On skip, set `prio-band: not-assessed`. That does not change the quality score.
3. `sdd-clarify` (optional): a full ambiguity pass before finalize. See the split below.

## Who asks what

| Situation | Skill | Cap |
|-----------|-------|-----|
| uncertainty while drafting | `[NEEDS CLARIFICATION]` | 3 marks |
| full ambiguity scan before finalize | `sdd-clarify` | 5 questions |
| ambiguity that changes the technical design | `sdd-derive` ASK | 7 questions |

This skill owns only the first row.

## Output

```
specs/biz-req/<BZ-ID>/<BZ-ID>-<name>-spec.md
```

- `sdd-init` creates the directory. A BR lives in `specs/biz-req/` and nowhere else.
- Id: `BZ-<5 digits>` (for example `BZ-00042`).
- Required frontmatter: `id`, `artifact-kind: business-requirement`, `status`, `created`, `updated`. Optional: `prio-band`, `quality-score`.
- A BR is the root of the trace. It has no `sourced-from`. Section 1 cites `specs/project.md`.

The template uses English headings (Problem statement, Scope, Functional requirements, Non-functional requirements). The validator also accepts the Chinese aliases. Use one language in a document.

## Pitfalls

- A BR does not pick a framework or a database. Move that into a constraints note marked "pending engineering confirmation". The real choice belongs on the ER or the stack file.
- Ask for the baseline. A target with no baseline cannot be checked. In draft-first mode the baseline is a `[NEEDS CLARIFICATION]`, not "N/A".
- This skill writes `draft` only. Status moves are in the table in `sdd-init`.
- More than 3 clarification marks means switch modes. A draft-first pass is slower when the input is thin.
