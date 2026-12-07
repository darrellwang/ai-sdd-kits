---
name: sdd-derive
description: 从业务需求（BR）派生工程需求（ER）。当用户要求"Derive eng-req from biz-req"、"derive an engineering requirement"、将业务规格转化为可实现的技术规格时使用。支持 ASK（澄清提问）、PLAN（阶段计划）、WRITE（生成完整 ER）三种模式，产出带 ENQ/NFR 条目编号与 [AC-NNN] Gherkin 场景的 specs/eng-req/EN-<domain>-NNN/eng-spec.md，并强制 FR→ENQ→AC 覆盖自检。
---

# Derive an engineering requirement

Turn a BR into a structured, falsifiable, single-concern ER. The ER is the bridge: technical expression of the business intent above it, and the cut line for stories below it.

## Inputs

- One BR (Markdown + YAML frontmatter, `status` at least `in-review`).
- Project context from `sdd-init`: `specs/project.md`, `specs/tech-stack.md`, `specs/non-negotiables.md`.

## Modes

Pick from the user's intent. If the input is too thin, drop to ASK.

### Mode 1: ASK `[gate]`

Use when a gap would change the technical design.

1. Read the BR. List ambiguities that change the design (missing performance target, undefined edge, unknown integration).
2. Ask at most 7 questions. Each one says why the answer is needed.
3. Write no ER yet. After the answers, go to PLAN or WRITE.

This mode is technical ambiguity only. Business-language ambiguity belongs to `sdd-clarify`.

### Mode 2: PLAN `[gate]`

Use when the BR is clear but large.

1. Split the BR into 2–6 independently deliverable phases.
2. For each phase: goal, domain, dependencies, FR ids covered, estimated story count.
3. Confirm the split. Then write one ER per phase, or WRITE the first phase.

Every FR belongs to exactly one phase.

### Mode 3: WRITE `[auto]`, then `[gate]` to confirm

1. Id: `EN-<domain>-NNN`. Domain is an uppercase abbreviation (`CORE`, `API`, `LCM`). NNN is one past the highest existing number in that domain.
2. Write `specs/eng-req/EN-<domain>-NNN/eng-spec.md` from `templates/eng-spec-template.md`.
3. Item ids and trace:
   - Functional rows are `ENQ-001`, each with `covers: FR-00X`.
   - Non-functional rows are `NFR-001`, with `covers` when there is a parent item.
   - Every Gherkin scenario has an `[AC-NNN]` prefix and a `# covers: ENQ-00X` comment.
4. Acceptance scenarios are Gherkin (Given/When/Then) and each one is independently decidable. A complex item may also use an EARS sentence. See `references/ears-guide.md`.
5. Frontmatter: `sourced-from: <BZ-ID>`.
6. Fill the coverage-check section. Show the draft, then write `status: draft` after confirmation.
7. Next step: `sdd-score` on the ER. At ≥ 90% it moves the ER to `in-review`; this skill writes `draft` only.

The template uses English headings (Engineering goal, Functional specification, Acceptance criteria, Coverage check). The validator also accepts the Chinese aliases. Use one language in a document.

## Checks before write

- [ ] One concern. No "while we are here" work.
- [ ] Falsifiable. Every scenario has a clear pass and fail.
- [ ] No implementation lock-in. Say what the system must do, not which library it must use.
- [ ] Non-functional requirements are explicit and quantified, each with an id.
- [ ] `sourced-from` points at the upstream BR.
- [ ] Coverage: every upstream FR is `covers`'d by at least one ENQ, or the coverage-check section says why and where it went.
- [ ] Verification: every ENQ has at least one AC.
- [ ] Compatible with `specs/non-negotiables.md`.

## Output

```
specs/eng-req/
└── EN-<domain>-NNN/
    └── eng-spec.md
```

## Pitfalls

- Do not invent business rules. If the BR did not say it, go back to ASK.
- Vague Gherkin is invalid. `Then the system works` is not a scenario. Write an observable result, such as `Then the exit code is 0 and the output contains "started"`.
- Do not reuse an AC id. A removed scenario keeps its id and is marked removed.
- Keep a domain abbreviation stable. A new abbreviation needs the user's confirmation.
- After an ER is `ready`, behavior changes go through `sdd-revise`. Editing the body in place silently breaks the trace of finished stories.
