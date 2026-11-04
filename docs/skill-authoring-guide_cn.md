# Skill 编写规范

> 如何为本模板新增或修改一个 Skill（`skills/<name>/`）。
> English：[English](./skill-authoring-guide.md)

## 1. 必须满足的条件

1. **可执行**：步骤写成祈使句，Agent 读完能直接干活，不靠口头默契。
2. **有边界**：写清何时启用、何时停手、与相邻 Skill 如何交接。
3. **体积可控**：`SKILL.md` 正文建议 ≤500 行；长资料进 `references/`。
4. **命名**：目录名 = `skill.yaml` 的 `name` = kebab-case。
5. **frontmatter**：至少 `name` + `description`。`SKILL.md` 正文用英文。Cursor 只根据 description 决定是否加载 Skill，所以 description 必须同时写中文和英文触发语。`skill.yaml` 的 `description` 用英文概括职责。
6. **交界格式**：凡是人机共写处，给出固定表格/勾选符/字段名。
7. **Pitfalls**：至少列出 3 条易踩坑，写在文末独立节。

## 2. 提交前自检

- [ ] `name` / `description` 齐全，`SKILL.md` 的 description 含中英触发语
- [ ] 步骤标了 `[auto]` / `[gate]`（如适用）
- [ ] 产出路径与 `artifact-kind` 契约一致
- [ ] 模板放在 `templates/`，未在 SKILL 里内嵌大段样板
- [ ] `skill.yaml` version 有语义化更新
- [ ] 对 `samples/memo-box/specs` 跑过 `validate-specs.py`（若改了契约）
- [ ] Pitfalls ≥ 3

## 3. Frontmatter 契约（制品侧）

规格文件使用 YAML frontmatter。关键字段：

| 字段 | 含义 |
|------|------|
| `id` | 稳定标识 |
| `artifact-kind` | 受控类型（见校验脚本 `DOC_TYPES`） |
| `status` | 五态之一 |
| `sourced-from` | 真派生上游（BZ→EN→design） |
| `owned-by` | 切片内子件归属 design |
| `slice-kind` | 仅 design：feature / bugfix / tech-debt 等 |
| `prio-band` | 可选 Band-A…F 或 `not-assessed` |
| `created` / `updated` | ISO 日期 |

状态只能按 `sdd-init` 中的转移表推进，Skill 不得越权改状态。

## 4. 贡献方式

1. 在分支上改 Skill 与文档。
2. 样例或最小夹具证明可跑。
3. PR 说明：动机、契约是否破坏、迁移动作。
4. 评审关注：可判定性、与相邻 Skill 是否重复提问、是否破坏单一权威源。

## 5. 与校验脚本同步

若新增 `artifact-kind` 或必填字段，必须同步修改：

`skills/sdd-check/scripts/validate-specs.py` 中的 `DOC_TYPES` / `REQUIRED_FIELDS` / `REQUIRED_SECTIONS`。

英文文档用原名，中文版在扩展名前加 `_cn`。标题层级用 `skills/sdd-check/scripts/check-doc-pairs.py` 比对。
