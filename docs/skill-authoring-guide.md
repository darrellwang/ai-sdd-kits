# Skill authoring guide

> How to add or change a skill under `skills/<name>/`.
> 中文：[中文](./skill-authoring-guide_cn.md)

## Requirements

1. Imperative, executable steps.
2. Clear activation/stop/handoff boundaries.
3. Keep `SKILL.md` lean (≈≤500 lines); park bulk in `references/`.
4. Directory name = `skill.yaml` `name` = kebab-case.
5. Frontmatter: `name` + `description`. The body of `SKILL.md` is English. Cursor decides when to load a skill from the description alone, so that description must include both Chinese and English trigger phrases. The `skill.yaml` `description` is an English summary of the skill.
6. Lock formats at human–AI seams.
7. End with a **Pitfalls** section (≥3).

## Pre-merge checklist

- [ ] Frontmatter complete; `SKILL.md` description has Chinese and English trigger phrases
- [ ] `[auto]` / `[gate]` tags where relevant
- [ ] Outputs match `artifact-kind` contract
- [ ] Templates live under `templates/`
- [ ] Semver bump in `skill.yaml`
- [ ] `validate-specs.py` still green on the sample
- [ ] Pitfalls ≥ 3

## Artifact frontmatter

Core fields: `id`, `artifact-kind`, `status`, `sourced-from`, `owned-by`, `slice-kind`, `prio-band`, `created`, `updated`.

Status transitions are owned by the table in `sdd-init` — skills must not promote status out of turn.

## How to contribute

1. Change the skill and docs on a branch.
2. Prove it with the sample or a minimal fixture.
3. PR notes: motivation, whether the contract breaks, and the migration.
4. Review for decidability, duplicated questions with neighboring skills, and a single authoritative source.

## Sync the validator

New kinds/fields require updates in `skills/sdd-check/scripts/validate-specs.py`.

`skills/sdd-check/scripts/check-doc-pairs.py` compares heading levels of each English doc and its `_cn` copy.
