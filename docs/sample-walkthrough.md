# Sample Project Walkthrough: memo-box

`samples/memo-box` is a **buildable, runnable** SDD sample with a full **item-level** traceability chain from business requirement to code review.

Use this guide in two ways:

1. **Read the finished sample** under `samples/memo-box`.
2. **Replay the empty-repo path** on a new project using the prompts and skills in §4.

> 中文：[中文](./sample-walkthrough_cn.md)  
> Skill / standing-order install: [usage guide](./sdd-kit-usage-guide.md) §2.

## 1. What It Is

A local memo-inbox CLI (Go ≥ 1.22, standard library only):

```bash
memobox start buy-milk    # Start a memo
memobox status            # List all memos
memobox stop buy-milk     # Stop and print elapsed time
```

State defaults to `.memobox/memos.json`; override the directory with `MEMOBOX_HOME`.

## 2. Prerequisites

| Dependency | Purpose | Minimum |
|------------|---------|---------|
| Go | Build / test / install | 1.22+ |
| Python 3 | `validate-specs.py` | 3.8+ (stdlib only) |
| Cursor or CodeBuddy | Run SDD skills | 12 skills + `AGENTS.md` installed |

Sanity-check skills in the Agent chat:

```
List the available SDD skills and say which files sdd-init produces
```

## 3. Build, Install, Run, Verify

All commands below are from `samples/memo-box` (use your repo root for a new project).

### 3.1 Build

```bash
cd samples/memo-box

go build -o memobox ./cmd/memobox

# Optional cross-compile
GOOS=linux   GOARCH=amd64 go build -o memobox-linux-amd64   ./cmd/memobox
GOOS=darwin  GOARCH=arm64 go build -o memobox-darwin-arm64  ./cmd/memobox
GOOS=windows GOARCH=amd64 go build -o memobox.exe           ./cmd/memobox
```

This sample is a single binary CLI — **no server, no containers, no cloud deploy**. “Deploy” means putting the binary on `PATH` (or running it by absolute path).

### 3.2 Install to PATH

```bash
go install ./cmd/memobox

# Or
go build -o memobox ./cmd/memobox
sudo mv memobox /usr/local/bin/   # Linux / macOS example
```

### 3.3 Run without installing

```bash
go run ./cmd/memobox start buy-milk
go run ./cmd/memobox status
go run ./cmd/memobox stop buy-milk
```

### 3.4 Tests and static checks

```bash
go test ./... -v -count=1
go test ./... -cover
gofmt -l .
go vet ./...
```

### 3.5 Spec structure validation (CI-ready)

```bash
python3 ../../skills/sdd-check/scripts/validate-specs.py specs/
# → expect 0 error / 0 warning
```

### 3.6 Manual smoke (mirrors ER Gherkin)

```bash
export MEMOBOX_HOME=/tmp/memobox-demo
rm -rf "$MEMOBOX_HOME"

go run ./cmd/memobox start buy-milk
go run ./cmd/memobox start buy-milk   # → error: memo already running
go run ./cmd/memobox status
go run ./cmd/memobox stop buy-milk
go run ./cmd/memobox stop ghost       # → error: memo not found
cat "$MEMOBOX_HOME/memos.json"
```

### 3.7 Release checklist (sample-scale)

| Step | Action | Pass criteria |
|------|--------|---------------|
| Tests | `go test ./... -count=1` | All green |
| Coverage | `go test ./... -cover` | Meets `acceptance-gates.md` |
| Format / vet | `gofmt -l .` / `go vet ./...` | No output |
| Spec health | `validate-specs.py` or `Run sdd-check` | 0 Critical |
| Artifact | `go build -o memobox ./cmd/memobox` | Single binary |
| Distribution | Copy binary / `go install` | Runnable; no runtime service |

## 4. Replay from Scratch: Prompts and Skills

This is the **empty-repo main path** memo-box followed.  
**New project:** paste each prompt into Agent.  
**Compare sample:** open the files listed under “Compare to”.

### Overview

```
sdd-init
  → sdd-biz → (optional sdd-prio) → sdd-score → (optional sdd-heal / sdd-clarify) → you mark BR ready
  → sdd-derive (ASK → WRITE) → sdd-score → you mark ER ready
  → sdd-slice → sdd-build → sdd-audit → sdd-check
```

---

### Step 0 — Create repo and install the kit

```bash
mkdir my-memo-box && cd my-memo-box
git init   # optional

KIT_ROOT=/path/to/ai-sdd-kits
mkdir -p .cursor/skills .cursor/rules
for s in sdd-clarify sdd-biz sdd-heal sdd-check sdd-revise sdd-derive \
         sdd-build sdd-slice sdd-audit sdd-init sdd-score sdd-prio; do
  cp -a "$KIT_ROOT/skills/$s" ".cursor/skills/$s"
done
cp "$KIT_ROOT/agent/STANDING.md" ./AGENTS.md
cp "$KIT_ROOT/agent/cursor/sdd-agent-kit.mdc" .cursor/rules/sdd-agent-kit.mdc
```

Open `my-memo-box` as the workspace root.

---

### Step 1 — Spec skeleton · Skill: `sdd-init`

**Prompt:**

```
Run sdd-init
```

**Answer in the memo-box spirit:** empty-repo; local memo CLI with start/stop/status; personal developers offline; no cloud/GUI/reports; constitution = zero third-party deps, data stays local, atomic writes, coverage never regresses; Go ≥ 1.22 stdlib only; gates live only in `acceptance-gates.md`.

**Done when:** `specs/project.md`, `project-guidelines.md`, `non-negotiables.md`, `tech-stack.md`, `acceptance-gates.md`, `code-style-guide/`, `slice-registry.md`, plus empty `biz-req/` / `eng-req/` / `stories/`.

**Compare to:** `samples/memo-box/specs/project.md` and siblings.

---

### Step 2 — Business requirement · Skill: `sdd-biz`

**Prompt:**

```
Generate a business requirement: local memo-inbox CLI. Developers start/stop/status tasks with one command;
state in local JSON only; reject duplicate start while running; empty status shows a hint; no cloud/GUI/reports.
Success: install to first start < 60s, p95 command < 100ms, corrupt state file yields a readable error not a panic.
```

Or thorough mode: `生成业务规格 --thorough` / the thorough trigger your locale uses.

Keep status `draft` until you promote it.

**Compare to:** `specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md`

---

### Step 3 (optional) — Priority · Skill: `sdd-prio`

```
评定优先级 specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md
```

Sample result: `Band-B`. Skipping is fine (`not-assessed` does not cost quality points).

---

### Step 4 — Quality gate · Skill: `sdd-score` (+ `sdd-heal` / `sdd-clarify` if needed)

```
评估规格质量 specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md
```

| Score | Verdict | Next prompt |
|-------|---------|-------------|
| ≥90% | Pass | You mark BR `ready` |
| 70–89% | Revise | `改进规格 <path>` |
| <70% | Rewrite | `改进规格` then maybe `澄清规格` |

Sample BR scored **92%**. Mark at least `ready` before derive.

---

### Step 5 — BR → ER · Skill: `sdd-derive`

```
Derive eng-req from biz-req — ASK mode，针对 specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md
```

```
Derive eng-req from biz-req — WRITE mode，针对 specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md
```

Optional between ASK and WRITE: PLAN / SPLIT mode.

Checklist: every FR has an ENQ with `covers`; Gherkin has `[AC-NNN]` and `# covers: ENQ-...`; coverage self-check has no blanks. Then score the ER and mark `ready`.

**Compare to:** `specs/eng-req/EN-CORE-001/eng-spec.md`

---

### Step 6 — Open a story · Skill: `sdd-slice`

```
Run sdd-slice for EN-CORE-001
```

Confirm `design.md` (touchpoints, constitution check, AC map), `build-plan.md` (`verifies`, `[P]`), and registry entry.

**Compare to:** `specs/stories/EN-CORE-001-memo-lifecycle/design.md`, `build-plan.md`

---

### Step 7 — TDD implementation · Skill: `sdd-build`

```
Run sdd-build for EN-CORE-001-memo-lifecycle
```

Red → Green → Refactor; coverage from `acceptance-gates.md` only; drift ledger only in `delivery-notes.md`; LOCAL / BEHAVIORAL / SPEC-SPLIT rules apply. Agent should run `go test`; you can also use §3.

**Compare to:** `cmd/`, `internal/`, `delivery-notes.md` (D-1 SPEC-SPLIT).

---

### Step 8 — Review · Skill: `sdd-audit`

```
Run sdd-audit for EN-CORE-001-memo-lifecycle
```

Critical/High cannot be ignored. Sample outcome: APPROVE.

**Compare to:** `audit-report.md`

---

### Step 9 — Pre-release health · Skill: `sdd-check`

```
Run sdd-check
```

Or the script in §3.5. Expect 0 Critical.

**Compare to:** `integrity-report.md`

---

### Step 10 — Build, install, smoke

Follow §3. If your new project needs containers or package registries, document them in your own `tech-stack.md` “Build & distribution” section — memo-box only ships a binary copy.

## 5. Structure and Traceability

```
samples/memo-box/
├── go.mod / cmd/ / internal/
└── specs/
    ├── project.md                     # ① sdd-init
    ├── project-guidelines.md
    ├── non-negotiables.md             # C-1 ~ C-4
    ├── tech-stack.md                  # includes build commands
    ├── acceptance-gates.md
    ├── code-style-guide/
    ├── slice-registry.md
    ├── biz-req/BZ-00001/              # ② sdd-biz
    ├── eng-req/EN-CORE-001/           # ③ sdd-derive
    ├── stories/EN-CORE-001-memo-lifecycle/
    │   ├── design.md                  # ④ sdd-slice
    │   ├── build-plan.md
    │   ├── delivery-notes.md          # ⑤ sdd-build
    │   └── audit-report.md            # ⑥ sdd-audit
    └── integrity-report.md            # ⑦ sdd-check
```

**Document level:** `BZ-00001 ──sourced-from── EN-CORE-001 ──sourced-from── design.md` (`owned-by` for story-internal artifacts).

**Item level:** `FR-001 ──covers── ENQ-001 ──covers── [AC-001] ──verifies── Task ── Test…`

## 6. Read-Only Skill Tour

| Skill | Open |
|-------|------|
| `sdd-init` | `project.md`, `non-negotiables.md`, `acceptance-gates.md` |
| `sdd-biz` | `biz-req/BZ-00001/` |
| `sdd-score` | Re-score BZ-00001 |
| `sdd-derive` | BR ↔ ER + coverage self-check |
| `sdd-slice` | constitution checks + AC map |
| `sdd-build` | plan ↔ tests; D-1 SPEC-SPLIT |
| `sdd-audit` | six-dimension report |
| `sdd-check` | script + coverage matrix |
| `sdd-revise` | see Exercise A |

## 7. Key Takeaways

1. **Spec first** — zero-deps decision killed CLI frameworks; C-1 makes violations Critical.
2. **Visible TDD** — every Red phase maps to a real test and `verifies` an AC.
3. **SPEC-SPLIT** — empty `status` header changes user-visible output → not LOCAL.
4. **Convergence** — AC-006 needed a negative assertion before the header-order bug showed up.
5. **One home per fact** — List sorting appears in design / code / test / audit.

## 8. Exercises

### Exercise A: Add `rm <name>`

| Step | Prompt | Skill |
|------|--------|-------|
| 1 | `Run sdd-revise` (add `rm <name>` on done EN-CORE-001) | `sdd-revise` |
| 2 | `Run sdd-slice` (map new AC ids from delta) | `sdd-slice` |
| 3 | `Run sdd-build for <story-id>` | `sdd-build` |
| 4 | `Run sdd-audit for <story-id>` (watch C-4) | `sdd-audit` |
| 5 | Archive then `Run sdd-check` | `sdd-check` |
| 6 | `go test ./...` and `go build -o memobox ./cmd/memobox` | — |

### Exercise B: Break a link

Change an AC id in `design.md` to a nonexistent number, run `validate-specs.py`, observe `AC_ORPHAN`, then revert.
