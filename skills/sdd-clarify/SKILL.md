---
name: sdd-clarify
description: 对规格文档进行深度歧义扫描并生成针对性澄清问题。当用户要求"澄清这份规格"、"clarify this spec"、"检查 spec 有没有歧义"、"find ambiguities"、或在 BR/ER 定稿前做最终检查时使用。按 10 类歧义模式扫描全文，提炼最多 5 个高影响澄清问题，获得回答后回写规格。本 Skill 维护全套件唯一的歧义分类法。
---

# Clarify a spec

Scan a spec for ambiguous wording. Ask a few high-value questions and replace the fuzzy text with a decidable statement.

## Where this sits

The kit has three clarification paths. This skill is the heaviest one. It is a pre-finalize pass, not the everyday path.

| Path | Owner | When | Cap |
|------|-------|------|-----|
| `[NEEDS CLARIFICATION]` marks | `sdd-biz` | while drafting | 3 marks |
| **This skill** | `sdd-clarify` | before a BR or ER is finalized | 5 questions |
| Technical ambiguity | `sdd-derive` ASK | before BR → ER | 7 questions |

Do not ask a question that is already marked `[NEEDS CLARIFICATION]` or already answered in a clarification log.

## Ten ambiguity patterns

This table is the kit's only ambiguity taxonomy. `sdd-score` dimension B1 cites it and does not keep a second word list. Editing this table changes the score.

| # | Class | Typical words | Why it is dangerous |
|---|-------|----------------|---------------------|
| 1 | Degree adverbs | 适当, 尽量, 合理, 充分; appropriately, reasonably, sufficiently | no completion test |
| 2 | Vague quantities | 若干, 一些, 大量; some, many, a number of | the set cannot be enumerated |
| 3 | Uncertainty | 可能, 大概, 也许; maybe, probably | the requirement may not be real |
| 4 | Unquantified performance | 快速, 高效, 低延迟; fast, efficient, low latency | cannot be accepted |
| 5 | Subjective experience | 友好, 易用, 流畅; friendly, easy, smooth | cannot be falsified |
| 6 | Open lists | 等等, 诸如此类; and so on, etc. | scope leak |
| 7 | Unanchored reference | 它, 该, 上述; it, this, the above, with no anchor | two readings |
| 8 | Hidden premise | 显然, 众所周知; obviously, as everyone knows | an unrecorded assumption |
| 9 | Undefined role | 用户, 管理员; user, admin, with no definition | the permission model is unclear |
| 10 | Tense drift | 将会 mixed with 目前支持; "will" mixed with "currently supports" | current state and target state are confused |

## Protocol

0. **Deduplicate.** Read existing `[NEEDS CLARIFICATION]` marks and the clarification log. Drop anything already settled.
1. **Scan** the whole document against the ten patterns. Record the location and the original sentence.
2. **Rank** by whether the ambiguity changes implementation or acceptance. Drop harmless hits (for example "friendly" in a marketing intro).
3. **Ask at most 5 questions.** Each one quotes the original, names the pattern, and offers 2–3 candidate answers.
4. **One question at a time.**
5. **Write back.** Replace the ambiguous sentence. Show the diff and wait for confirmation.
6. Record question → answer → where it landed.

## Pitfalls

- More than 5 questions means the spec should be rebuilt, not clarified. Suggest `sdd-heal`.
- Candidate answers must be selectable. Do not ask an open question with no options.
- Replace the ambiguous sentence. A note at the bottom does not remove the ambiguity.
- Changing this table changes the score. `sdd-score` B1 cites it.
- Do not ask again what the draft already asked. A second asking of the same question costs more trust than it saves.
