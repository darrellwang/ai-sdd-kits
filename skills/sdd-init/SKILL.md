---
name: sdd-init
description: 初始化项目的规格驱动开发（SDD）环境。当用户要求"运行 sdd-init"、"Run sdd-init"、初始化新项目、"initialize a project"、或为现有项目建立 specs/ 规格目录体系（"set up the specs/ tree"）时使用。通过交互式问答依次生成 project.md、project-guidelines.md、non-negotiables.md、tech-stack.md、acceptance-gates.md、代码风格指南，并创建标准化 specs/ 目录树；支持 empty-repo/existing-codebase 双模式与断点续传。
---

# SDD Setup — initialize the specs tree

This skill is an operating protocol for project setup. The goal is a specs skeleton any project can verify, in about 15 minutes.

## Principles

- **Interactive**: every artifact is question → answer → draft → confirm → write. Do not write a file before confirmation.
- **One question at a time**. Never batch questions.
- **Label each question** `multi-select` (additive) or `single-choice` (exclusive).
- **Resume**: after each step, update `specs/setup_state.json`. A later run continues from the breakpoint.

## Protocol (in order)

### Step 0: Resume check `[auto]`

1. Look for `specs/setup_state.json`.
2. If it exists, read `completed_steps`, report progress, and ask whether to continue from Step N.
3. If it does not, treat this as a new project and create the state file.

```json
{
  "version": "2.0",
  "project_name": "<project-name>",
  "mode": "greenfield | brownfield",
  "completed_steps": ["inception"],
  "current_step": "project",
  "updated_at": "2026-01-01T00:00:00Z"
}
```

### Step 1: Project inception `[auto]`

1. Scan the working directory. Source files (`*.go` / `*.py` / `*.ts` / `package.json` / `go.mod`, and so on) mean **existing-codebase**. Otherwise **empty-repo**.
2. existing-codebase: ask for read-only scan permission, honor `.gitignore`, infer the stack, and confirm with the user. Do not modify existing files during the scan.
3. empty-repo: if the directory is not a git repo, ask, then run `git init`.
4. Ask for a one-sentence project goal (free text after the mode choice).

### Step 2: Product guide `[gate]`

Collect `specs/project.md` with **at most 5** questions:

1. What problem does this product solve? (free text)
2. Who is it for? (multi-select)
3. What are the core capabilities? (additive, 3–7 items)
4. What is explicitly out of scope? (multi-select)
5. How is success measured? (free text)

Use `templates/project-template.md`. Show the draft, wait for edits or confirmation, then write `specs/project.md`.

### Step 3: Product guidelines `[gate]`

Collect naming and voice for `specs/project-guidelines.md`:

1. Naming preference? (single-choice: kebab-case / snake_case / camelCase mix)
2. UI/CLI language and tone? (single-choice)
3. Is there a required glossary? (multi-select)

Use `templates/project-guidelines-template.md`.

### Step 4: Non-negotiables `[gate]`

Write `specs/non-negotiables.md`: principles the project will not trade away.

1. Offer a candidate list (additive; keep 3–7). More than that dilutes them:
   - zero external dependencies, or every dependency needs approval
   - coverage only goes up
   - no telemetry; data stays on the machine
   - public interface changes go through a spec change
   - user-visible copy follows the glossary
   - a principle the user adds
2. Each principle must be decidable in review. If it is not, quantify it or move it to `project-guidelines.md`.
3. State the revision rule: a version number, and an explicit user approval to change it. `sdd-audit` dimension 6 checks each item. A breach is Critical.

Use `templates/non-negotiables-template.md`.

### Step 5: Tech stack `[gate]`

1. Primary backend language? (single-choice: Java / Go / Python / C# / Rust / other / none)
2. Frontend? (single-choice: TypeScript + React / TypeScript + Vue / TypeScript + Angular / TypeScript only / none)
3. Key frameworks and libraries? (additive)
4. Test and coverage tools? (multi-select)
5. Build and package method? (single-choice)

In existing-codebase mode, the scan result is the default for each question. Write `specs/tech-stack.md` from `templates/tech-stack-template.md`.

Coverage numbers do not live here. Step 6's `acceptance-gates.md` is the only home for thresholds.

### Step 6: Quality gates `[gate]`

Write `specs/acceptance-gates.md`, the only source of coverage and quality thresholds. `sdd-build`, `sdd-audit`, and `build-plan.md` cite this file. They do not copy the numbers.

1. Confirm the defaults (single-choice: recommended / custom). Recommended: business logic ≥75%, helpers ≥85%, new code ≥85%.
2. Ask which code kinds are exempt (additive: UI components / integration layer / one-off scripts / generated code / none).
3. Every exemption needs a reason and a replacement check (for example, UI covered by an end-to-end test).

Use `templates/acceptance-gates-template.md`.

### Step 7: Code style guides `[auto]`

1. From the stack in Step 5, copy matching files from `templates/code-style-guide/`:

| Stack | Files to copy |
|-------|----------------|
| any project | `general.md` (always) |
| Java | `java.md` |
| Go | `go.md` |
| Python | `python.md` |
| C# | `csharp.md` |
| Rust | `rust.md` |
| TypeScript | `typescript.md` |
| React (including Next.js) | `typescript.md` + `react.md` |

2. Copy them to `specs/code-style-guide/` and ask whether to trim them.
3. A multi-language repo copies every match.
4. A stack with no guide here ("other") gets `general.md` only. Say so, and offer to draft a guide for it with the user: `sdd-audit` treats a style breach as High, so the guide must exist before it can be enforced.

### Step 8: Specs directory `[auto]`

```
specs/
├── project.md                  # Step 2
├── project-guidelines.md       # Step 3
├── non-negotiables.md          # Step 4; a breach is Critical
├── tech-stack.md               # Step 5
├── acceptance-gates.md         # Step 6; only home for thresholds
├── code-style-guide/           # Step 7
├── biz-req/                    # BR; sdd-biz
├── eng-req/                    # ER; sdd-derive
├── stories/                    # slices; sdd-slice
├── changes/                    # deltas; sdd-revise
│   └── _archive/
├── slice-registry.md           # from templates/slice-registry-template.md
└── setup_state.json
```

Write `specs/slice-registry.md` from `templates/slice-registry-template.md` with today's date. `sdd-slice` appends rows; `sdd-build` and `sdd-audit` update the Status column.

Ask whether to copy `sdd-check`'s validator to `specs/scripts/validate-specs.py` for CI.

### Step 9: Finish `[auto]`

1. Mark `current_step: "done"` in `specs/setup_state.json`.
2. Summarize created files, the stack, how many non-negotiables, the gates, and the next skills: `sdd-biz` → `sdd-derive` → `sdd-slice`.

## Status transitions (shared by the kit)

`status` is only `draft` / `in-review` / `ready` / `done` / `cancelled`. Each move has one owner. Other skills must not write it.

| Doc | draft → in-review | in-review → ready | ready → done | → cancelled |
|-----|-------------------|-------------------|--------------|-------------|
| setup docs (`project.md` and the rest) | user confirms the draft | user accepts | project archived | explicit user instruction |
| BR | `sdd-score` ≥ 90% | user confirms | every child ER is done | explicit user instruction |
| ER | `sdd-score` ≥ 90% | user confirms | every child story is done | explicit user instruction |
| story (`design.md` and its `slice-registry.md` row) | `sdd-build` starts the first task | — | `sdd-audit` APPROVE / APPROVE_WITH_COMMENTS with no open Critical/High | explicit user instruction |
| plan / summary / audit-report / runtime-env | written as `draft` (plan) or `in-review` (summary, report) | — | `sdd-audit`, together with the story | follows the owning story |
| change proposal | `sdd-revise` asks for approval | user approves | `sdd-revise` archive merge finished | user rejects |

- `sdd-biz` and `sdd-derive` write `draft` only. `sdd-heal` repairs text and does not write `status`; the `sdd-score` run that follows it moves the status.
- `sdd-build` never writes `done`. Only `sdd-audit` does, so a story cannot be done without a passing audit.
- `cancelled` has one writer: an explicit user instruction. No skill cancels a document on its own.
- `sdd-check` reports a child that is `ready` or `done` while its parent is not yet `ready`, and a live child under a `cancelled` parent (`STATUS_CONFLICT`).

## Pitfalls

- Do not decide for the user. If they say "you pick", offer 2–3 candidates and make them choose.
- existing-codebase stays read-only until the user confirms a write.
- Product guide is at most 5 questions. More than that drops completion.
- Keep non-negotiables at or under 7. Past that, people start carving out exceptions.
- Thresholds have one home. Do not copy coverage numbers into the stack file or another template.
- Write `setup_state.json` at the end of each step. Do not batch it until the end.
