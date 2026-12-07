# SDD Agent Kit

> English：[English](./README.md)

SDD Agent Kit（仓库与插件名 `ai-sdd-kits`）是面向 Cursor / CodeBuddy / Claude Code / GitHub Copilot 的规格驱动开发（SDD）Agent 技能套件。指南与 README 以英文为主，各有一份在扩展名前加 `_cn` 的中文版。以下内容只有中文：每个技能的 `README.md`、各 `SKILL.md` 的触发 `description`、memo-box 样例规格、框架对比、维护记录，以及校验脚本的输出。

第一次用？先读 [5 分钟快速上手](docs/quickstart_cn.md)。

## 内容

| 目录 | 说明 |
|------|------|
| `skills/` | 12 个可安装 Skill（一律 `sdd-` 前缀） |
| `agent/` | Agent 常驻指令（英文 `STANDING.md`，中文 `STANDING_cn.md`，以及 Cursor rule） |
| `scripts/` | `install.py`：把套件安装或升级到业务仓库 |
| `.claude-plugin/` | Claude Code 插件与 marketplace 清单；`plugin.json` 是套件版本的唯一来源 |
| `CHANGELOG.md` | 套件版本记录（英文） |
| `samples/memo-box/` | 本地备忘收件箱 CLI 完整追溯样例（Go） |
| `docs/` | 说明文档。英文版配 `_cn` 中文版；`sdd-frameworks-comparison.md` 与 `maintenance/` 只有中文 |

## 快速开始

```bash
# 在业务仓库根目录（Windows 用 python）
python3 /path/to/ai-sdd-kits/scripts/install.py . --ide cursor --lang cn   # cursor | codebuddy | claude | copilot；可重复 --ide
```

升级时重跑同一条命令。Claude Code 用户也可以把 Skill 作为插件安装：

```
/plugin install ai-sdd-kits --marketplace darrellwang/ai-sdd-kits
```

插件只含 Skill；常驻指令仍需跑一次 `install.py --ide claude`。

在 Agent 对话中输入：

```
Run sdd-init
```

完整步骤见 [docs/sdd-kit-usage-guide_cn.md](docs/sdd-kit-usage-guide_cn.md)。

## 校验样例

```bash
# 在套件仓库根目录
python3 skills/sdd-check/scripts/validate-specs.py samples/memo-box/specs
python3 skills/sdd-check/scripts/test_validate_specs.py
python3 skills/sdd-check/scripts/check-doc-pairs.py
python3 skills/sdd-check/scripts/test_check_doc_pairs.py
python3 scripts/test_install.py
cd samples/memo-box && go test ./... -cover
```

`check-doc-pairs.py` 比对当前目录（或传入的目录）下英文文档和对应 `_cn` 文件的标题层级（代码块里的标题不算）。层级不一致、`_cn` 文件缺少英文原件、或一对都没找到，都会失败。CI 在每次推送时运行以上全部命令（`.github/workflows/ci.yml`）。

## 提交说明

Git 提交说明使用英文，用一两句说明这次改动的原因。

## 许可证

[MIT](LICENSE)。

## 设计要点（一句话）

行为变更从规格单向进入代码；冲突走 Drift 协议；已发布规格用 delta 演进；门槛与偏差各自只有一个权威落点。
