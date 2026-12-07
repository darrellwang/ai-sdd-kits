# SDD Agent Kit

> 中文：[中文](./README_cn.md)

SDD Agent Kit (repository and plugin name `ai-sdd-kits`) is a spec-driven development kit for Cursor / CodeBuddy / Claude Code / GitHub Copilot. Guides and READMEs are in English, each with a Chinese copy that adds `_cn` before the extension. Some parts are in Chinese only: each skill's `README.md`, the trigger `description` in each `SKILL.md`, the memo-box sample specs, the framework comparison, the maintenance notes, and the validator's messages.

New here? Read the [5-minute quickstart](docs/quickstart.md).

## Contents

| Path | What it is |
|------|------------|
| `skills/` | 12 installable skills (all prefixed `sdd-`) |
| `agent/` | Standing instructions (`STANDING.md`, Chinese `STANDING_cn.md`, plus a Cursor rule) |
| `scripts/` | `install.py`: install or upgrade the kit in a product repo |
| `.claude-plugin/` | Claude Code plugin and marketplace manifests; `plugin.json` holds the kit version |
| `CHANGELOG.md` | Kit release history |
| `samples/memo-box/` | Traceable local memo-inbox CLI sample (Go) |
| `docs/` | Docs. English with a `_cn` Chinese copy; `sdd-frameworks-comparison.md` and `maintenance/` are Chinese only |

## Quick start

```bash
# In the product repo root (on Windows: python)
python3 /path/to/ai-sdd-kits/scripts/install.py . --ide cursor   # cursor | codebuddy | claude | copilot; repeat --ide
```

Re-run the same command to upgrade. Claude Code users can also install the skills as a plugin:

```
/plugin install ai-sdd-kits --marketplace darrellwang/ai-sdd-kits
```

The plugin carries skills only; run `install.py --ide claude` for the standing instructions.

In the agent chat:

```
Run sdd-init
```

Full steps: [docs/sdd-kit-usage-guide.md](docs/sdd-kit-usage-guide.md).

## Validate the sample

```bash
# From the kit repo root
python3 skills/sdd-check/scripts/validate-specs.py samples/memo-box/specs
python3 skills/sdd-check/scripts/test_validate_specs.py
python3 skills/sdd-check/scripts/check-doc-pairs.py
python3 skills/sdd-check/scripts/test_check_doc_pairs.py
python3 scripts/test_install.py
cd samples/memo-box && go test ./... -cover
```

`check-doc-pairs.py` compares heading levels of each English doc and its `_cn` copy under the current directory (or the directory you pass). Headings inside fenced code blocks are ignored. A mismatch, a `_cn` file with no English original, or finding no pair at all fails the check. CI runs all of these on every push (`.github/workflows/ci.yml`).

## Commit messages

Git commit messages are in English. Use one or two sentences to say why the change was made.

## License

[MIT](LICENSE).

## Design in one line

Behavior changes enter through specs; conflicts follow the drift protocol; published specs evolve by delta; gates and drift each have one authoritative home.
