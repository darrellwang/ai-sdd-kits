# SDD Agent Kit

> English：[English](./README.md)

面向 Cursor / CodeBuddy 的规格驱动开发（SDD）Agent 技能套件。文档默认英文；中文版在扩展名前加 `_cn`。

## 内容

| 目录 | 说明 |
|------|------|
| `skills/` | 12 个可安装 Skill（一律 `sdd-` 前缀） |
| `agent/` | Agent 常驻指令（英文 `STANDING.md`，中文 `STANDING_cn.md`，以及 Cursor rule） |
| `samples/memo-box/` | 本地备忘收件箱 CLI 完整追溯样例（Go） |
| `docs/` | 说明文档。默认英文；中文文件名带 `_cn` |

## 快速开始

```bash
KIT=/path/to/ai-sdd-kits

# Skill（Cursor 示例；CodeBuddy 改用 .codebuddy/skills）
mkdir -p .cursor/skills
cp -a "$KIT/skills/"* .cursor/skills/

# Agent 常驻指令
cp "$KIT/agent/STANDING_cn.md" ./AGENTS.md
mkdir -p .cursor/rules
cp "$KIT/agent/cursor/sdd-agent-kit_cn.mdc" .cursor/rules/
```

在 Agent 对话中输入：

```
Run sdd-init
```

完整步骤见 [docs/sdd-kit-usage-guide_cn.md](docs/sdd-kit-usage-guide_cn.md)。

## 校验样例

```bash
python3 skills/sdd-check/scripts/validate-specs.py samples/memo-box/specs
python3 skills/sdd-check/scripts/test_validate_specs.py
python3 skills/sdd-check/scripts/check-doc-pairs.py
cd samples/memo-box && go test ./... -cover
```

`check-doc-pairs.py` 比对英文文档和对应 `_cn` 文件的标题层级（代码块里的标题不算）。层级不一致就失败。

## 提交说明

Git 提交说明使用英文，用一两句说明这次改动的原因。

## 许可证

[MIT](LICENSE)。

## 设计要点（一句话）

行为变更从规格单向进入代码；冲突走 Drift 协议；已发布规格用 delta 演进；门槛与偏差各自只有一个权威落点。
