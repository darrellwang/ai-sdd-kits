---
name: sdd-score
description: 对业务规格（BR）或工程规格（ER）进行 20 维度质量评分。当用户要求"评估规格质量"、"score this spec"、"给这份 spec 打分"、或作为 sdd-biz / sdd-derive 完成后的质量门禁时使用。按 5 大类 20 个维度逐项打分，≥90% 判定 Pass，70-89% 判定 Revise，<70% 判定 Rewrite，并输出按修复收益排序的改进清单。
---

# Score a spec

Score a spec so the output is a fix list ordered by payoff, not a number for its own sake.

## Inputs

- One spec (BR or ER, Markdown + YAML frontmatter).
- The rubric: `references/scoring-rubric.md` (20 dimensions and how to score them).

## Protocol

1. Identify the kind. Score a BR from the business view and an ER from the engineering view. The rubric says which. `[auto]`
2. Score all 20 dimensions from 0 to 5. **Every deduction cites a location** (section name or line). No impressionistic deductions. `[auto]`
3. Total: `(sum of dimension scores / 100) × 100%`. `[auto]`
4. Grade:
   - `Pass` (≥ 90%): move a `draft` BR or ER to `in-review`. This skill is the only writer of that move, including after an `sdd-heal` round. The user confirms before `ready`. This skill **does not write `ready`**.
   - `Revise` (70–89%): list what must be fixed and suggest `sdd-heal`.
   - `Rewrite` (< 70%): structural. Suggest re-interviewing the weak phases.
5. Write the report. `[auto]`
   - Summary: five category scores, total, grade.
   - Detail: all 20 scores and the cited reason for each deduction.
   - Fix list: ordered by points recovered, each row pointing at a dimension and a section.
6. Write `quality-score` back into frontmatter, and append the report or write a separate file if the user prefers that. Confirm before writing. `[gate]`

## Categories (see the rubric)

| Category | Dimensions | Focus |
|----------|------------|-------|
| A. Completeness | 4 | required sections, legal frontmatter |
| B. Clarity | 4 | unambiguous, consistent terms, falsifiable |
| C. Measurability | 4 | baseline, target, method, time window |
| D. Consistency | 4 | no self-contradiction, item-level trace, non-negotiables |
| E. Executability | 4 | bounded scope, explicit priority, decidable acceptance |

## Do not penalize optional work

| Situation | Deduct? |
|-----------|---------|
| `prio-band: not-assessed` | **no** (SPS is optional) |
| `quality-score: not-assessed` before this skill fills it | **no** |
| `[NEEDS CLARIFICATION]` ≤ 3 and summarized | **no** (an honest mark beats an invention) |
| `[NEEDS CLARIFICATION]` > 3 | 0.5 points per extra mark |

## Pitfalls

- A deduction without a quotation is not a deduction.
- Do not deduct for writing taste. Use the rubric only.
- Order the fix list by payoff, not by document order.
- Do not invent a second ambiguity word list. Dimension B1 cites the ten patterns in `sdd-clarify`.
