# sdd-revise

已发布规格的迭代变更管理。解决"首个 Story 完成之后，规格怎么演进"的问题。

## 触发方式

```
Run sdd-revise
提出变更：<描述>
```

## 什么时候用

| 变更 | 走 change？ |
|------|-------------|
| 改变已 `ready` 规格的行为、接口、验收标准 | 是 |
| 新增/删除 FR、ERQ、AC 条目 | 是 |
| 错别字、格式、补测试 | 否，直接改 |
| 补齐小节、编号、澄清（不改行为） | 否，走 `sdd-heal` |

判定原则：**这次改动会让任何已通过的测试失效吗？**

## 三阶段

```
PROPOSE（提案 + delta + 影响面）
   ↓ 用户批准
IMPLEMENT（sdd-slice → sdd-build → sdd-audit）
   ↓ 全部 Story done
ARCHIVE（dry-run diff → 确定性合并回上游 → 移入 _archive → sdd-check 复查）
```

## 目录结构

```
specs/changes/
├── CH-007-add-task-tags/
│   ├── proposal.md
│   └── deltas/
│       └── EN-CORE-001.md
└── _archive/
    └── 2026-08-01-CH-006-.../
```

## 为什么用 delta 而不是直接改正文

已发布规格被就地编辑后，历史 Story 的 `sourced-from` 与 AC 引用会**静默失真**：链条看起来完整，实际指向了改动后的内容。delta 让"改了什么"本身成为可评审、可追溯的制品。

## 关键约束

- 编号永不复用；`REMOVED` 保留编号写墓碑行
- Story 未完成不得归档合并
- 合并规则确定性：任何一条无法确定性执行，整体回滚交人工
