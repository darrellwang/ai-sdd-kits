---
name: sdd-heal
description: 基于 sdd-score 评分报告针对性修复规格文档（BR 或 ER）。当规格评分低于 90%、用户要求"改进这份 BR/ER/spec"、"improve this spec"、"heal this BR" 时使用。按修复收益降序逐项修复缺口，修改涉及事实性内容时必须向用户确认，修复后重新评分，最多循环 5 轮直至达标。
---

# Heal a spec

Use an `sdd-score` report to fix spec defects, highest payoff first, until the score is ≥ 90% or 5 rounds are used.

This skill repairs both BRs and ERs, the same set `sdd-score` can score.

## Preconditions

- The target spec exists, and so does its `sdd-score` report. If there is no report, run `sdd-score` first.

## Each round

1. Read the report. Take the lost points in payoff order (low score × high weight first). `[auto]`
2. Classify:
   - **Structure** (missing section, inconsistent terms, contradiction, leftover placeholder, missing item id) → fix it and show the diff. `[auto]`
   - **Fact** (baseline, target, scope decision, priority) → **ask the user**. Do not invent a number. `[gate]`
   - **Trace** (broken `covers`, dangling AC, broken `sourced-from`) → point it at the real upstream item. If there is no upstream, it is a ghost: ask whether to delete it or push it upstream. `[gate]`
3. Show the round's diff. Write the file after confirmation and set `updated`. `[gate]`
4. Run `sdd-score` again. `[auto]`
5. Decide:
   - ≥ 90%: the `sdd-score` run in step 4 has moved the spec to `in-review`. This skill **does not write `status`**. Summarize and stop.
   - < 90% and rounds used < 5: next round.
   - 5 rounds: stop. List the remaining gaps and what a person should do.

## Where each kind usually fails

| Kind | Usual weak dimensions | Typical fix |
|------|----------------------|-------------|
| BR | metric baseline, bounded scope, priority | ask for the baseline; add a reason and a destination for each out-of-scope item; mark FRs P0 / Pri-1 / Pri-2 |
| ER | scenario coverage, item trace, decidable acceptance | add an error-path AC; add `covers: FR-00X`; rewrite a vague Then into an observable result |

## Output

- The spec, edited in place, with a revision log kept.
- A summary: the score curve (for example 62% → 78% → 91%), what each round changed, and the remaining risk.

## Pitfalls

- Do not invent facts. Baselines and business rules that only the user knows must be asked.
- One round fixes the top 3–5 items. A wide rewrite creates new contradictions.
- Keep a revision log at the end of the document: round, date, summary.
- Do not change the behavior of an ER that is already `ready`. That is `sdd-revise`. This skill fills gaps, clarifies, numbers, and repairs trace. It does not change behavior.
