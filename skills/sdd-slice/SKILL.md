---
name: sdd-slice
description: 创建 SDD Story（设计规格 design.md + TDD 实现计划 build-plan.md）。当用户要求"Run sdd-slice"、"open a work slice"、为某个功能/缺陷/重构创建实现单元时使用。自动完成代码库触点分析、交互式生成设计规格（含 AC 映射表）、按用户故事切片并带 [P] 并行标记的 TDD 计划，并登记到 Story Registry。
---

# Open a work slice

A story is the smallest implementation unit: `design.md` plus a TDD `build-plan.md`. It traces up to an ER and down to `sdd-build`.

## Preconditions (stop if missing)

- `specs/project.md` and `specs/tech-stack.md` (otherwise run `sdd-init`).
- `specs/acceptance-gates.md` and `specs/non-negotiables.md` (same).

## Seven steps

### Step 1: Description and kind `[gate]`

1. Take the user's description.
2. Infer `slice-kind` and confirm: `feature` / `bug` / `chore` / `refactor`.

### Step 2: Parent ER and id `[gate]`

1. List `specs/eng-req/` and ask which ER is the parent.
2. Build the story id:

| Case | Id | Frontmatter |
|------|----|-------------|
| has a parent ER | `<EN-ID>-<kebab-case-desc>` (example: `EN-CORE-001-add-retry-logic`) | `sourced-from: <EN-ID>` |
| no fitting ER (tech debt) | `TD-<NNN>-<kebab-case-desc>` (NNN is one past the highest TechDebt number) | `sourced-from: TechDebt` |

A tech-debt story must say in `design.md` section 6 why it fits no ER, and it must be listed in the TechDebt section of the slice registry. If a third TechDebt story appears in a row, tell the user: that usually means an ER is missing.

### Step 3: Code touchpoints `[auto]`

Scan the repo and report:

- **Reuse**: modules or functions to call as they are.
- **Modify**: files to change, and why.
- **Add**: files or packages to create.
- **Patterns**: existing error handling, logging, and test layout this change must follow.

### Step 4: `design.md` `[gate]`

Write `design.md` from `templates/design-template.md`. Frontmatter:

```yaml
---
id: <story-id>
artifact-kind: story-design
slice-kind: feature | bug | chore | refactor
status: draft
sourced-from: <EN-ID or TechDebt>
projected-date: <YYYY-MM-DD>
linked-code:
  - <glob, such as src/path/to/code/**/*>
created: <YYYY-MM-DD>
updated: <YYYY-MM-DD>
---
```

Body:

- Section 5 is an AC map. List each parent `[AC-NNN]`, whether this story covers it, and which test. Do not write "covers every parent scenario". That sentence gives `sdd-build` and `sdd-audit` nothing to check.
- Scenarios this story adds start at `AC-901`. More than two is a signal to push them back to the parent ER.
- Check each design decision against `specs/non-negotiables.md`. A conflict revises the non-negotiable first. A story does not grant itself an exception.
- Section 6 records the difference from the parent ER (scope cut, new scenario, or no ER).

The template uses English headings (Code touchpoint analysis, Design decisions, Acceptance criteria). The validator also accepts the Chinese aliases.

### Step 5: `build-plan.md` `[auto]`

Write the TDD plan from `templates/build-plan-template.md`:

- Shape: **Phase → Task → Sub-task**.
- Each phase is a demoable slice, with priority Pri-1 / Pri-2 / Pri-3. L-01 is the MVP and must be deliverable on its own.
- Each task is `Red (failing test first) → Green (smallest implementation) → Refactor`.
- Each task has **`verifies: AC-NNN`**, matching the AC map in `design.md`.
- Tasks in the same phase that do not touch the same files are marked **`[P]`**.
- A task that needs only some earlier tasks says so: `- **depends-on**: Task 1.1` (or `none`). Without it, a task waits for every earlier task in its phase, and a run of `[P]` tasks waits for what came before the run. `depends-on` changes the wait for that one task only and may name tasks in the same or an earlier phase. Check the result from the project root with `python3 <skills>/sdd-check/scripts/validate-specs.py --waves specs/stories/<story-id>/build-plan.md` (`<skills>` is where the kit is installed, such as `.cursor/skills`).
- Each task's definition of done is: tests pass, and coverage meets `specs/acceptance-gates.md`. Do not copy threshold numbers into the plan.
- End each phase with a checkpoint commit.

The required heading is `完成定义` or `Definition of done`.

### Step 6: Runtime environment (optional) `[auto]`

If the story adds a dependency, an environment variable, or an external service, write `runtime-env.md` from `templates/runtime-env-template.md`: prerequisites, variables, install, and how to verify.

A new dependency must be checked against the non-negotiables (for example "zero external dependencies").

### Step 7: Write and register `[gate]` before the files land

1. Create `specs/stories/<story-id>/` and write `design.md`, `build-plan.md`, and optional `runtime-env.md`.
2. Append a row to `specs/slice-registry.md`: `| <story-id> | <slice-kind> | <sourced-from> | draft | <date> |`.
3. Summarize and point at the next step: `Run sdd-build for <story-id>`.

## Compact form (`sdd-revise` quick mode)

When `sdd-revise` runs in quick mode, the kind, parent ER, and scope come from the quick proposal, and its single approval covers steps 1, 2, 4, and 7. Do not ask them again.

- Step 3 (touchpoints) still runs.
- `design.md` keeps the required sections (code touchpoints, design decisions, acceptance criteria) and the AC map, each a few lines.
- `build-plan.md` has one phase.

## Pitfalls

- Do not skip step 3. A design with no touchpoint scan drifts off the repo. An empty repo still has a directory skeleton to describe.
- The AC map is mandatory. An acceptance line that maps to no parent AC is either a ghost (delete it) or a parent-ER change (`sdd-revise`).
- One task is one TDD loop, usually an hour or less. Split anything larger.
- Mark `[P]` or add `depends-on` only when tasks that end up in the same wave do not edit the same file. A wrong mark overwrites work.
- Do not copy coverage numbers into the plan. The only home is `specs/acceptance-gates.md`.
