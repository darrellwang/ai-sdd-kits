# SDD Agent Kit

> 中文：[中文](./README_cn.md)

Spec-driven development (SDD) agent kit for Cursor / CodeBuddy. Docs are English by default. A Chinese copy uses `_cn` before the extension.

## Contents

| Path | What it is |
|------|------------|
| `skills/` | 12 installable skills (all prefixed `sdd-`) |
| `agent/` | Standing instructions (`STANDING.md`, Chinese `STANDING_cn.md`, plus a Cursor rule) |
| `samples/memo-box/` | Traceable local memo-inbox CLI sample (Go) |
| `docs/` | Docs. English by default; Chinese files end in `_cn` |

## Quick start

```bash
KIT=/path/to/ai-sdd-kits

# Skills (Cursor; CodeBuddy uses .codebuddy/skills)
mkdir -p .cursor/skills
cp -a "$KIT/skills/"* .cursor/skills/

# Standing instructions
cp "$KIT/agent/STANDING.md" ./AGENTS.md
mkdir -p .cursor/rules
cp "$KIT/agent/cursor/sdd-agent-kit.mdc" .cursor/rules/
```

In the agent chat:

```
Run sdd-init
```

Full steps: [docs/sdd-kit-usage-guide.md](docs/sdd-kit-usage-guide.md).

## Validate the sample

```bash
python3 skills/sdd-check/scripts/validate-specs.py samples/memo-box/specs
python3 skills/sdd-check/scripts/test_validate_specs.py
python3 skills/sdd-check/scripts/check-doc-pairs.py
cd samples/memo-box && go test ./... -cover
```

`check-doc-pairs.py` compares heading levels of each English doc and its `_cn` copy. Headings inside fenced code blocks are ignored. A mismatch fails the check.

## Commit messages

Git commit messages are in English. Use one or two sentences to say why the change was made.

## License

[MIT](LICENSE).

## Design in one line

Behavior changes enter through specs; conflicts follow the drift protocol; published specs evolve by delta; gates and drift each have one authoritative home.
