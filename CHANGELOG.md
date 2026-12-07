# Changelog

The kit version has one source: `version` in `.claude-plugin/plugin.json`. The overview and usage guides cite it. Each skill's `skill.yaml` carries that skill's own version, which moves independently.

## 2.1.0 — 2026-12-08

Fixes from the 2026-12 review. Details and evidence: [docs/maintenance/2026-12-review-fix-plan.md](docs/maintenance/2026-12-review-fix-plan.md).

### Installer (`scripts/install.py`)

- Plans every change before writing. Damaged or ambiguous `AGENTS.md` markers, a skill target that is a symlink or a file, or an unrecognised old copy stop the install with exit 1 and nothing written.
- A legacy un-marked copy is moved to `AGENTS.md.bak` (never overwrites an existing backup) instead of being cut out by a guessed span.
- Skills are replaced through a staged copy, so a failed copy keeps the old skill. Read-only files no longer break an upgrade.
- The managed block no longer carries the kit's own Install section. Files are written as UTF-8 with LF.
- Both legacy Cursor rules (`sdd-agent-kit.mdc`, `sdd-agent-kit_cn.mdc`) are removed for every `--ide`.

### Validator (`sdd-check/scripts/validate-specs.py`)

- Empty required fields count as missing; a list in `sourced-from` / `owned-by` / `target` is an error.
- Headings match case-insensitively and ignore fenced code; `### Task` / `#### Task` and Chinese `阶段` / `任务` are accepted.
- `depends-on` lines that cannot be parsed are errors (`DEPENDS_UNPARSED`) instead of silent parallelism; duplicate tasks, malformed task headings and plans with no tasks are reported.
- Change-delta ACs count as pending (`AC_PENDING_DELTA`, info) instead of orphans; a delta `target` that does not resolve is `LINK_BROKEN`.
- Story artifacts (`owned-by`) join the status-consistency check. `commit-range` format is checked.

### `check-doc-pairs.py`

- Defaults to the current directory, judges hidden directories relative to the root, and exits 1 on an orphan `_cn` file or when no pairs are found.

### Skills

- One owner per status move. `sdd-score` moves BR / ER to `in-review`; `sdd-build` moves a story to `in-review`; only `sdd-audit` writes a story's `done`. Delivery-notes and audit-report templates start as `in-review`.
- `sdd-score` verdicts are Pass / Revise / Rewrite everywhere.
- New `slice-registry` template and Rust style guide. Script paths are given from the project root.

### memo-box sample

- A `null` state file is a parse error instead of a panic. Saves use a unique temp file with fsync. Usage errors exit 2 for every subcommand.
- Tests that could not fail were replaced; AC assertions on persisted state were added (26 → 36 tests).
- Specs record the fixes through the fast lane, a re-review (r2), and a rerun integrity report.

### Docs and CI

- Corrected mode names, file names, language claims and the framework comparison. Added the Chinese Cursor rule's "instead of `AGENTS.md`" warning.
- Added `.github/workflows/ci.yml`: the script tests on Python 3.8 and 3.12, the sample spec check, the doc-pair check, and `gofmt` / `go vet` / `go test` for memo-box.

## 2.0.0 — 2026-07-26

Renamed skills, files and frontmatter fields to the current names (old-to-new table: usage guide §4.6). Added the installer, the fast lane for bug fixes, quick-change mode in `sdd-revise`, and wave execution from `depends-on`.
