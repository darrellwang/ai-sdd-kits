---
name: sdd-prio
description: 为业务规格评定战略优先级（SPS 6 级）。当用户要求"评定优先级"、"prioritize this BR"、"给这份 BR 打 SPS"、或需要在多个需求之间排期时使用。基于战略对齐、用户影响、业务价值、紧迫性、投入规模五个因子加权计算，输出 Band-A（最高）至 Band-F（最低）等级与评级理由。本 Skill 是可选流程，不评定不影响规格质量分。
---

# Prioritize a business requirement

Assign an SPS band (A through F) so a resource decision has a written basis. SPS answers whether this is worth doing now. It does not answer how to build it.

## Optional

SPS is useful when several candidates compete for the same people. It is not a quality gate.

| Situation | Score it? |
|-----------|-----------|
| several BRs waiting to be scheduled | yes |
| a periodic review of existing specs | yes |
| one requirement that is already approved | skip; the band would not change the decision |

After `sdd-biz`, ask whether to score. Do not chain it by default. On skip, set `prio-band: not-assessed`. `sdd-score` does not deduct for that.

## Bands

| Band | Meaning | Typical action |
|------|---------|----------------|
| Band-A | strategically required | start now |
| Band-B | high value, this cycle | put it in the current iteration |
| Band-C | valuable, when there is room | near the front of the backlog |
| Band-D | marginal, can wait | backlog, review later |
| Band-E | low value or the wrong time | hold until a trigger is true |
| Band-F | not worth doing | close it and record why |

## Factors (1–5 each)

| Factor | Weight | 5 means | 1 means |
|--------|--------|---------|---------|
| Strategic alignment | 30% | directly serves the top current theme | unrelated to strategy |
| User impact | 25% | a frequent scenario for every core user | a rare edge case |
| Business value | 20% | a measured baseline with a large gap to close | value cannot be measured |
| Urgency | 15% | a hard external date (regulation or a promise) | any time is fine |
| Effort (inverted) | 10% | a tiny effort can test the idea | a cross-team program |

`weighted = Σ(score × weight)`. Map: ≥4.2 Band-A, 3.4–4.1 Band-B, 2.6–3.3 Band-C, 1.8–2.5 Band-D, 1.0–1.7 Band-E, an explicit rejection is Band-F.

## Protocol

1. Read the spec. Score each factor. **Every score cites a sentence in the spec.**
2. If the spec has no basis (no quantified metric), ask. Do not guess.
3. Write a card: factor scores and citations → weighted score → band → one paragraph of rationale → the condition that should trigger a rescore.
4. Write `prio-band` into frontmatter. If it was not assessed, leave `not-assessed`. Do not leave the field empty.

## Pitfalls

- Urgency is not importance. An important item that is not urgent is a Band-C. Do not inflate urgency to make it look important.
- Effort is inverted: more effort, lower score. It is only 10%. A small effort does not rescue a low-value item.
- Band-D and Band-E must say what change would cause a rescore (a new regulation, a competitor shipping).
- Do not force a score when there is only one candidate. Skipping is more honest than a ceremony.
- A rescore trigger that lives only inside the spec and never reaches a backlog review list was not written.
