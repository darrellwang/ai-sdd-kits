# SDD Agent Kit usage guide

> For practitioners using this kit in **Cursor** and **CodeBuddy**: how to install the 12 skills, bootstrap a new project, and continue Spec-Driven Development on an existing codebase.
>
> Related: [Kit overview](./sdd-kit-overview.md) · [Sample walkthrough](./sample-walkthrough.md)
>
> 中文：[中文](./sdd-kit-usage-guide_cn.md)

## 1. Concepts to know first

| Concept | Meaning |
|---------|---------|
| Skill | An instruction pack that teaches the agent one job (directory + `SKILL.md`) |
| Workflow | Ordered skills for a delivery path (see overview full lifecycle: path of 1 / N) |
| Agent standing instructions | Per-session defaults; `agent/STANDING.md` → install as `AGENTS.md` / Cursor rule |
| Trigger phrase | Short chat text that activates a skill (e.g. `Run sdd-init`) |
| `specs/` | The single home for project specifications; behavior changes start in specs (or via `sdd-revise`) |
| empty-repo | Empty / nearly empty repo → start from vision and BR |
| existing-codebase | Existing codebase → build the specs skeleton first, then fill BR/ER/Story gaps |

**Two hard rules:**

1. **After a spec is `ready`, do not edit behavior in place** — use `sdd-revise`.
2. **Coverage thresholds live only in `specs/acceptance-gates.md`**; the deviation ledger lives only in the story `delivery-notes.md`.

## 2. Installing skills (Cursor / CodeBuddy)

This kit is brand-agnostic: copy each `skills/<name>/` directory into the IDE’s expected path. Both IDEs support project-level and user-level installs.

### 2.1 Path map

| Scope | Cursor | CodeBuddy |
|-------|--------|-----------|
| Project (recommended, shared via git) | `<repo>/.cursor/skills/<name>/` | `<repo>/.codebuddy/skills/<name>/` |
| User (all local projects) | `~/.cursor/skills/<name>/` | `~/.codebuddy/skills/<name>/` |
| **Do not write** | `~/.cursor/skills-cursor/` (Cursor built-ins) | — |

On name collision, **project-level overrides user-level**.

### 2.2 Install all 12 skills

From this repository root (pick one IDE, or install both):

```bash
# repo root = ai-sdd-kits/
KIT_ROOT="$(pwd)"

# ---- Cursor (project) ----
mkdir -p .cursor/skills
for s in sdd-clarify sdd-biz sdd-heal \
         sdd-check sdd-revise sdd-derive sdd-build \
         sdd-slice sdd-audit sdd-init sdd-score sdd-prio; do
  rm -rf ".cursor/skills/$s"
  cp -a "$KIT_ROOT/skills/$s" ".cursor/skills/$s"
done

# ---- CodeBuddy (project) ----
mkdir -p .codebuddy/skills
for s in sdd-clarify sdd-biz sdd-heal \
         sdd-check sdd-revise sdd-derive sdd-build \
         sdd-slice sdd-audit sdd-init sdd-score sdd-prio; do
  rm -rf ".codebuddy/skills/$s"
  cp -a "$KIT_ROOT/skills/$s" ".codebuddy/skills/$s"
done
```

For user-level install, change the target to `~/.cursor/skills` or `~/.codebuddy/skills`.

### 2.2.1 Install Agent standing instructions

Skills teach single steps; standing instructions choose default Workflows and hard stops. Install both.

```bash
# In the product repo root; KIT_ROOT points at ai-sdd-kits
cp "$KIT_ROOT/agent/STANDING.md" ./AGENTS.md   # Chinese: agent/STANDING_cn.md

mkdir -p .cursor/rules
cp "$KIT_ROOT/agent/cursor/sdd-agent-kit.mdc" .cursor/rules/sdd-agent-kit.mdc
```

CodeBuddy: paste standing points into project rules/memory, or keep root `AGENTS.md`.

> **Using the kit in another product repo:** copy `skills/` into `.cursor/skills/` / `.codebuddy/skills/`, install `agent/` as above, or `cp -a` from an absolute path. Ship `validate-specs.py` with `sdd-check`, or point CI at the kit path.

### 2.3 CodeBuddy extras

- Command palette: `CodeBuddy: Install Skill`
- Terminal: `/skills` or `/skills list` to confirm discovery

### 2.4 Post-install check

In Cursor / CodeBuddy agent chat:

```
List the available SDD skills and what files sdd-init produces
```

Expect named skills (`sdd-init`, `sdd-biz`, `sdd-derive`, …) and mentions of `non-negotiables.md` / `acceptance-gates.md`.

If missing:

1. Confirm path is `.cursor/skills/<name>/SKILL.md` (or `.codebuddy/...`), not a nested mistake.
2. Restart the agent session or window.
3. Ensure you did not install into `~/.cursor/skills-cursor/`.

### 2.5 What to commit

| Commit | Usually skip |
|--------|----------------|
| `.cursor/skills/`, `.codebuddy/skills/` (shared method) | `specs/setup_state.json` (local resume; team choice) |
| `AGENTS.md`, `.cursor/rules/sdd-agent-kit.mdc` | User-level `~/.cursor/skills`, `~/.codebuddy/skills` |
| Entire `specs/` (specs as code) | |

## 3. Scenario A: New project (empty-repo)

For empty repos, new services, idea → product. This is the “path of 1” in the overview.

### 3.0 Prep

```bash
mkdir my-app && cd my-app
git init   # optional; sdd-init may ask in empty-repo
# Install skills into this app repo (§2)
```

Open Cursor or CodeBuddy with workspace root = `my-app`.

### 3.1 Bootstrap — `sdd-init`

**Trigger:**

```
Run sdd-init
```

**Your job:**

1. Confirm **empty-repo**.
2. Answer one question at a time: problem, users, features, out of scope, success; naming/copy; constitution (prefer 3–7 clauses); stack; quality gates.
3. **Confirm before each write** (C9).
4. Resume anytime with `Run sdd-init` via `setup_state.json`.

**Done when** this skeleton exists:

```
specs/
├── project.md              # product vision & goals
├── project-guidelines.md   # naming / voice / terminology
├── non-negotiables.md      # non-negotiable rules (breach = Critical)
├── tech-stack.md           # tech choices
├── acceptance-gates.md     # single home for quality gates (coverage, …)
├── code-style-guide/       # per-stack coding guides
├── slice-registry.md       # work-slice registry
├── biz-req/                # business specs (BR; written by sdd-biz)
├── eng-req/                # engineering specs (ER; written by sdd-derive)
├── stories/                # work slices (design / plan / notes…)
└── changes/_archive/       # archived spec deltas
```

### 3.2 Business requirements — `sdd-biz`

**Default (draft-first):**

```
生成业务规格：<one or two paragraphs: what, for whom, what success looks like>
```

(You may also phrase in English; the skill matches intent.) Or:

```
Generate a business spec for: <description>
```

Vague needs:

```
生成业务规格 --thorough
```

**Flow:**

1. Full BR draft with `[NEEDS CLARIFICATION]` markers.
2. Clarify only those markers (often ≤3 rounds); thorough mode uses 7 stages.
3. Output: `specs/biz-req/BZ-NNNNN/...` with `FR-NNN` / `NFR-NNN` / `SC-NNN`.
4. Status stays `draft` until you promote it.

**Optional:**

```
评定优先级 specs/biz-req/BZ-00001/...
```

Skip freely: `prio-band: not-assessed` does not hurt quality score.

### 3.3 Quality gate — `sdd-score` → optional `sdd-heal` / `sdd-clarify`

```
评估规格质量 specs/biz-req/BZ-00001/<file>.md
```

| Score | Verdict | Next |
|-------|---------|------|
| ≥90% | Pass | Move to `in-review`, then **you** set `ready` |
| 70–89% | Revise | `改进规格 <path>` |
| <70% | Rewrite | `改进规格`, then maybe `澄清规格 <path>` |

**Human gate:** only you confirm `in-review` → `ready`. Do not WRITE a full ER and implement stories against a non-ready BR.

### 3.4 BR → ER — `sdd-derive`

```
Derive eng-req from biz-req — ASK mode for specs/biz-req/BZ-00001/...
```

Then optionally PLAN, then:

```
Derive eng-req from biz-req — WRITE mode
```

**Checklist:**

- [ ] Every `FR-NNN` has ≥1 `ENQ-NNN` with `covers: FR-NNN`
- [ ] Gherkin scenarios have `[AC-NNN]` and `# covers: ENQ-...`
- [ ] Coverage self-check section has no blanks
- [ ] Re-run `评估规格质量` on the ER; ≥90% before `ready`

### 3.5 Story — `sdd-slice`

```
Run sdd-slice for EN-CORE-001
```

Confirm `design.md` (touchpoints, constitution check, AC map), `build-plan.md` (`verifies`, `[P]`), and registry entry.

### 3.6 Implement — `sdd-build`

```
Run sdd-build for <story-id>
```

- Red → Green → Refactor; thresholds from `acceptance-gates.md`.
- Deviations: `LOCAL` / `BEHAVIORAL` (needs approval) / `SPEC-SPLIT`.
- Ledger only in `delivery-notes.md`.
- Convergence loop when AC lacks tests or negative assertions.

### 3.7 Review — `sdd-audit`

```
Run sdd-audit for <story-id>
```

Six dimensions including constitution. Critical/High cannot be waived; fix and re-review. Output: `audit-report.md`.

### 3.8 Pre-release audit — `sdd-check`

```
Run sdd-check
```

```bash
python3 <path>/skills/sdd-check/scripts/validate-specs.py specs/
```

Expect 0 errors and 0 Critical broken links. Report: `specs/integrity-report.md`.

### 3.9 empty-repo checklist

```
sdd-init
  → generate BR → sdd-score → (improve/clarify) → you mark BR ready
  → Generate ER (ASK → PLAN? → WRITE) → score ER → ER ready
  → sdd-slice → sdd-build → sdd-audit
  → sdd-check
```

## 4. Scenario B: Existing project (existing-codebase)

### 4.1 Principle: specs catch up to code — do not rewrite first

Establish a traceable specs layer, then open stories for gaps. Do not mass-rewrite to an “ideal” ER on day one.

### 4.2 Still start with `sdd-init` (existing-codebase mode)

```
Run sdd-init
```

The agent should:

1. Detect sources → **existing-codebase**.
2. **Read-only scan** (honor `.gitignore`), infer stack, ask confirmation.
3. **Not mutate application code**; only create/fill `specs/` baselines.
4. Set constitution and gates to something enforceable (document exemptions / catch-up plans if current coverage is below recommended).

Fold existing README/design notes into `project.md` answers so you do not keep two sources of truth.

### 4.3 Inventory (human + agent)

```
Read-only scan: list main modules, public interfaces, existing tests and coverage tooling.
Against upcoming specs, mark: implemented behavior, untested behavior, doc/code mismatches.
Do not modify code.
```

### 4.4 Backfill BR/ER for capabilities that already exist

```
Generate a business spec describing the <capability> the system already has;
align success criteria with observable behavior; mark unknowns [NEEDS CLARIFICATION];
do not invent unimplemented features.
```

Then score and:

```
Derive eng-req from biz-req — ASK then WRITE;
Gherkin must be falsifiable by existing or soon-added tests.
```

| Situation | Approach |
|-----------|----------|
| Code correct, specs missing | Document as-is → story focused on tests + traceability |
| Spec/product intent ≠ code | Do not silently change code; use `sdd-revise` or an explicit story with BEHAVIORAL/SPEC-SPLIT protocol |
| Large untested legacy | Exemptions + alternate verification in `acceptance-gates.md`; new code still meets new gates |

### 4.5 First story = highest-risk gap

Prefer: public API/CLI contracts → money/auth/consistency paths → hot modules.

```
Run sdd-slice: align <module> with EN-XXX acceptance tests and necessary fixes
```

Then same as empty-repo: implement → review → analyze.

### 4.6 Partial `specs/` already present (v1 or hand-written → v2)

1. Read [Optimization record · breaking changes](./evolution-notes.md).
2. Normalize frontmatter and item IDs; extract thresholds to `acceptance-gates.md`; add `non-negotiables.md`.
3. Run `validate-specs.py`.
4. Behavior changes go through `sdd-revise`.

### 4.7 existing-codebase checklist

```
Install skills → sdd-init (existing-codebase, read-only infer)
  → inventory modules/tests/doc conflicts
  → BR for critical capabilities → quality gate → ER (as-is)
  → risk-ordered stories (tests + contracts first) → implement → review → analyze
  → thereafter: behavior changes via sdd-revise only
```

## 5. Scenario C: Ongoing iteration (path of N)

```
Run sdd-check
Run sdd-revise
# or: Propose a change: <one sentence>
```

Phases: **PROPOSE** (approve) → **IMPLEMENT** (story/TDD/review) → **ARCHIVE** (deterministic merge + re-analyze).

| Change type | Route |
|-------------|-------|
| Behavior / add-remove FR·ERQ·AC | `sdd-revise` |
| Typos, format, add tests (same behavior) | Edit directly |
| Structure, IDs, clarification (same behavior) | `sdd-heal` |

## 6. Twelve-skill cheat sheet

| Skill | Example trigger | Main output | When |
|-------|-----------------|-------------|------|
| `sdd-init` | `Run sdd-init` | `specs/` baseline | New or first SDD adoption |
| `sdd-biz` | `生成业务规格：...` / generate BR | `specs/biz-req/BZ-*/` | New business need |
| `sdd-score` | `评估规格质量 <path>` | Score + fixes | BR/ER gate |
| `sdd-heal` | `改进规格 <path>` | Revised BR/ER | Score <90% |
| `sdd-clarify` | `澄清规格 <path>` | ≤5 questions | Pre-finalize disambiguation |
| `sdd-prio` | `评定优先级 <path>` | `prio-band` | Optional prioritization |
| `sdd-derive` | `Derive eng-req from biz-req` | `eng-spec.md` | BR → buildable specs |
| `sdd-slice` | `Run sdd-slice` | `design.md` + `build-plan.md` | Open implementation unit |
| `sdd-build` | `Run sdd-build for <id>` | Code + `delivery-notes.md` | TDD delivery |
| `sdd-audit` | `Run sdd-audit` | `audit-report.md` | Pre-merge review |
| `sdd-check` | `Run sdd-check` | `integrity-report.md` | Consistency / CI |
| `sdd-revise` | `Run sdd-revise` | `changes/CH-*/` | Published-spec evolution |

## 7. Cursor vs CodeBuddy (practical)

| Topic | Cursor | CodeBuddy |
|-------|--------|-----------|
| Skill dir | `.cursor/skills/` | `.codebuddy/skills/` |
| Discovery | Description match; name the skill in chat | Same; plus `/skills`, install command |
| Workflow | Agent chat; paste trigger + paths at session start | Same; project skills win on collision |
| Agent standing instructions | Install `agent/cursor/sdd-agent-kit.mdc` or root `AGENTS.md` | Project rules/memory or root `AGENTS.md` (`agent/STANDING.md`) |
| Scripts | Run `validate-specs.py` in terminal or via agent | Same; skill `scripts/` are relative to the skill dir |

**Session opener template (both):**

```
Follow the sdd-build skill strictly.
Story: specs/stories/<id>/
Read build-plan.md and design.md first, then acceptance-gates.md and non-negotiables.md.
List paths you will change and wait for my confirmation before writing.
```

Swap the skill name for the current phase.

## 8. FAQ

**Agent ignores skills and codes immediately?**  
Lead with `Run ...` / generate-BR phrasing; verify install; ask it to read `SKILL.md` first.

**Skip BR and jump to ER in empty-repo?**  
Not recommended — item-level coverage and `sdd-check` break down. Spikes OK locally; backfill BR→ER before mainline.

**existing-codebase already has many tests?**  
Map them to `[AC-NNN]` in the AC table; add only gaps. Do not delete good tests just to force a theatrical Red.

**`sdd-heal` missing?**  
Renamed to `sdd-heal` in v2 — reinstall.

**Install only a subset?**  
Minimum loop: setup + sdd-biz + sdd-score + er-generate + new-story + implement + review. Strongly add `sdd-check`; add `sdd-revise` for iteration.

## 9. Practice on the sample

Walk `samples/memo-box` with the [sample guide](./sample-walkthrough.md). Try:

```
Run sdd-check
Propose a change: add rm <name> to delete a memo in memo-box
```

---

**Doc version:** Aligned with kit v2 (2026-07-26). Skill semantics are authoritative in each `SKILL.md` / `skill.yaml`.
