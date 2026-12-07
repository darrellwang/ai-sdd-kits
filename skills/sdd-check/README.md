# sdd-check

对 `specs/` 做跨文档一致性体检。**只读**，不修改任何文件。

## 触发方式

```
Run sdd-check
检查规格一致性
```

## 两层检查

| 层 | 手段 | 查什么 |
|----|------|--------|
| 结构层 | `scripts/validate-specs.py`（确定性，可进 CI） | frontmatter、词表、ID 格式、引用可解析、必备小节、占位符、Task 依赖（`depends-on` 不存在 / 指向后面 Phase / 循环）；`--waves` 输出执行波次 |
| 语义层 | Agent 分析 | 覆盖矩阵、未兑现承诺、幽灵需求、状态矛盾 |

## 四类问题

- **未兑现的承诺**：FR 无 ENQ / ENQ 无 AC / AC 无 Story / AC 所属 Story 未写明通过的测试（High）
- **规格缺口遗留**：`delivery-notes.md` §6 中未勾选的 `spec gap` 条目（走 `sdd-revise` 补 AC）
- **幽灵需求**：下游条目找不到上游来源（High）
- **ID 断链**：引用指向不存在的文档或条目（Critical）
- **状态矛盾**：下游状态比上游更靠后（Medium）

## 单独使用校验脚本

```bash
# 在项目根目录运行；<skills> 为技能安装目录（.cursor/skills、.claude/skills 等）
python3 <skills>/sdd-check/scripts/validate-specs.py specs/
echo $?   # 0 = 通过；1 = 存在错误；2 = 用法错误
```

脚本零外部依赖（仅标准库，Python 3.8+），可直接接入 CI。`--warn-only` 让 error 也不影响退出码（只报告）。

## 输出

`specs/integrity-report.md`：覆盖矩阵 + 按严重度排序的问题清单 + 修复路由（每条指明该由哪个 Skill 处理）。
