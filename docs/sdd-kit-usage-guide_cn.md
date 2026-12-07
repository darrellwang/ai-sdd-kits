# SDD Agent Kit 使用指南

> 面向在 **Cursor**、**CodeBuddy**、**Claude Code** 与 **GitHub Copilot** 中使用本套件的实践者：如何安装 12 个 Skill、从零新建项目、以及在已有代码库上继续走规格驱动开发。
>
> 配套阅读：[快速上手](./quickstart_cn.md) · [套件总览](./sdd-kit-overview_cn.md) · [样例演练](./sample-walkthrough_cn.md)
>
> English：[English](./sdd-kit-usage-guide.md)

## 1. 你需要先知道的事

| 概念 | 含义 |
|------|------|
| Skill | 教 Agent 做一件事的指令包（目录 + `SKILL.md`） |
| Workflow | 多个 Skill 串成的交付路径（见总览「完整生命周期」：1 / N 的路径） |
| Agent 常驻指令 | 每个会话默认生效的纪律；`agent/STANDING_cn.md`，可装为 `AGENTS.md` / Cursor rule |
| 触发语 | 聊天里说的短句，用来激活对应 Skill（如 `Run sdd-init`） |
| `specs/` | 项目内规格唯一家园；代码改行为必须先改规格（或走 `sdd-revise`） |
| empty-repo | 空目录 / 几乎无源码 → 从愿景与 BR 起步 |
| existing-codebase | 已有代码库 → 先建规格骨架，再按缺口补 BR/ER/Story |

**两条铁律**：

1. **规格进入 `ready` 之后，行为变更禁止就地改正文**——走 `sdd-revise`。
2. **覆盖率门槛只改 `specs/acceptance-gates.md` 一处**；偏差账本只写在 Story 的 `delivery-notes.md`。

## 2. 安装 Skill

本套件无品牌绑定：把 `skills/<name>/` 整目录复制到 IDE 约定路径即可。各 IDE 都支持「项目级」与「用户级」。

### 2.0 一条命令安装 / 升级（推荐）

`scripts/install.py`（Python 3.8+，仅标准库）把 12 个 Skill 复制到各 IDE 的目录，并写入 Agent 常驻指令。**升级就是重跑一次：** 套件自带的 `sdd-*` Skill 整目录替换，你自己的 Skill 不动；常驻指令放在一个受管块里，原地改写。

```bash
# 在业务仓库根目录；KIT_ROOT 指向 ai-sdd-kits（Windows 用 python）
python3 "$KIT_ROOT/scripts/install.py" . --ide cursor             # cursor | codebuddy | claude | copilot；可重复 --ide
python3 "$KIT_ROOT/scripts/install.py" . --ide claude --lang cn   # 中文常驻指令
python3 "$KIT_ROOT/scripts/install.py" . --ide cursor --dry-run   # 只打印计划，不写文件
python3 "$KIT_ROOT/scripts/install.py" --ide claude --user        # 只装用户级 Skill
```

| `--ide` | Skill 位置 | 常驻指令 |
|---------|------------|----------|
| `cursor` | `.cursor/skills/` | `AGENTS.md` 受管块 |
| `codebuddy` | `.codebuddy/skills/` | `AGENTS.md` 受管块 |
| `claude` | `.claude/skills/` | `AGENTS.md` 受管块 + `CLAUDE.md` 中一行 `@AGENTS.md` |
| `copilot` | `.github/skills/` | `AGENTS.md` 受管块 |

**`AGENTS.md` 是唯一来源**，任何工具都不会重复读取：Cursor、CodeBuddy、Copilot 直接读 `AGENTS.md`；Claude Code 读 `CLAUDE.md`，由它导入 `AGENTS.md`。已有的 `AGENTS.md` / `CLAUDE.md` 内容会保留，套件块只加一次。从旧版手动安装升级时，整份复制的 `STANDING.md` 会转换成受管块（原文件先备份为 `AGENTS.md.bak`）。无论 `--ide` 选了什么，旧的 Cursor 规则 `.cursor/rules/sdd-agent-kit.mdc` / `sdd-agent-kit_cn.mdc` 都会被删除，因为它们与 `AGENTS.md` 重复。受管块只含规则正文，不含"安装位置"一节。

安装器先规划、后写入：受管块标记损坏、旧副本的结尾认不出、或某个 Skill 目录是符号链接或普通文件时，它报错并以退出码 1 结束，**什么都不写**。§2.2–§2.2.1 是等价的手动做法。

### 2.1 路径对照

| 范围 | Cursor | CodeBuddy | Claude Code | GitHub Copilot |
|------|--------|-----------|-------------|----------------|
| 项目级（推荐，随仓库共享） | `<repo>/.cursor/skills/<name>/` | `<repo>/.codebuddy/skills/<name>/` | `<repo>/.claude/skills/<name>/` | `<repo>/.github/skills/<name>/` |
| 用户级（本机所有项目） | `~/.cursor/skills/<name>/` | `~/.codebuddy/skills/<name>/` | `~/.claude/skills/<name>/` | `~/.copilot/skills/<name>/` |
| **不要写入** | `~/.cursor/skills-cursor/`（Cursor 内置保留） | — | — | — |

优先级：同名 Skill 时，**项目级覆盖用户级**。

### 2.2 手动安装：Skill

优先用 §2.0。无法运行 Python 时，在业务仓库根目录手动复制；`DEST` 取 §2.1 中对应 IDE 的 Skill 目录：

```bash
KIT_ROOT=/path/to/ai-sdd-kits
DEST=.cursor/skills          # .codebuddy/skills | .claude/skills | .github/skills
mkdir -p "$DEST"
for d in "$KIT_ROOT"/skills/sdd-*/; do
  s=$(basename "$d")
  rm -rf "$DEST/$s" && cp -a "$d" "$DEST/$s"
done
find "$DEST" -name "__pycache__" -prune -exec rm -rf {} +   # 不要分发缓存
```

用户级安装：把 `DEST` 改成 §2.1 中的用户级路径。

### 2.2.1 安装 Agent 常驻指令

Skill 管「单步怎么做」；常驻指令管「默认走哪条 Workflow、哪些事必须停手」。两者都要装。

**只放一处：**

```bash
# 在业务仓库根目录；KIT_ROOT 指向 ai-sdd-kits
cp "$KIT_ROOT/agent/STANDING_cn.md" ./AGENTS.md
# 仅 Claude Code：让 CLAUDE.md 导入它
grep -qx '@AGENTS.md' CLAUDE.md 2>/dev/null || echo '@AGENTS.md' >> CLAUDE.md
```

如果 `AGENTS.md` 里已有你自己的规则，把套件正文粘进去而不是覆盖，或者用 §2.0 自动管理一个受管块。

`agent/cursor/sdd-agent-kit_cn.mdc` 是给不想要 `AGENTS.md`、且手动安装的 Cursor 仓库的**替代方案**。只能二选一，不要同时装：Cursor 两个都会读，规则会被加载两次。`install.py` 总会写 `AGENTS.md`，因此会删除这条规则。

> **CI：** `validate-specs.py` 随 `sdd-check/scripts/` 一起安装；CI 可以引用安装后的副本或套件仓库路径。

### 2.3 CodeBuddy 额外方式

- 命令面板：`CodeBuddy: Install Skill`（导入已有 Skill 目录）
- 终端：`/skills` 或 `/skills list` 查看是否已发现本套件 Skill

### 2.4 安装后自检

在 Cursor / CodeBuddy 的 Agent 聊天中任选一句：

```
列出当前可用的 SDD skills，并说明 sdd-init 会产出哪些文件
```

期望：Agent 能点名 `sdd-init`、`sdd-biz`、`sdd-derive` 等，并提到 `non-negotiables.md` / `acceptance-gates.md`。

若未发现：

1. 确认路径是 `.cursor/skills/<name>/SKILL.md`（或 `.codebuddy/...`），不是少一层目录。
2. 重启 Agent 会话或重开窗口。
3. 确认未误装到 `~/.cursor/skills-cursor/`。

### 2.5 建议纳入 Git 的内容

| 纳入版本库 | 通常不纳入 |
|------------|------------|
| §2.1 中各 IDE 的 Skill 目录（团队统一方法论） | `specs/setup_state.json`（可本地断点，提交与否按团队约定） |
| `AGENTS.md`（Claude Code 还有 `CLAUDE.md`）（Agent 常驻指令） | 用户级 Skill 目录（`~/.cursor/skills` 等） |
| 整个 `specs/`（规格即代码） | |

### 2.6 Claude Code 与 GitHub Copilot

这些 Skill 是标准的 Agent Skill（`SKILL.md` 带 `name` + `description`），两者都能直接加载，无需改动。

**Claude Code**

- 插件（只含 Skill）：`/plugin install ai-sdd-kits --marketplace darrellwang/ai-sdd-kits`（Claude Code 2.1.275+）。旧版本：先 `/plugin marketplace add darrellwang/ai-sdd-kits`，再 `/plugin install ai-sdd-kits@ai-sdd-kits`。插件 Skill 带命名空间，例如 `/ai-sdd-kits:sdd-init`。
- 插件不带常驻指令。仍需在业务仓库里跑一次 `install.py --ide claude`，或自己加 `AGENTS.md` 受管块并在 `CLAUDE.md` 中写一行 `@AGENTS.md`。仓库里没有 `CLAUDE.md` 时，Claude Code 才会自己读 `AGENTS.md`。
- 不用插件时，`install.py --ide claude` 也会把 Skill 装到 `.claude/skills/`。

**GitHub Copilot（VS Code / Visual Studio）**

- `install.py --ide copilot` → `.github/skills/`，常驻指令写入 `AGENTS.md`，Copilot 会直接读取。已有的 `.github/copilot-instructions.md` 不动；不要再把套件规则粘贴进去。
- Copilot 也会发现 `.claude/skills/` 与 `.agents/skills/`，两种工具并用的团队可以共用一份。
- VS Code：如果看不到 Skill，开启 **Chat: Use Agent Skills**（`chat.agent.skills`），并使用 agent 模式。

## 3. 场景 A：新建项目（empty-repo）

适用于：空仓库、新服务、从想法起步。完整链路约等于总览里的「1 的路径」。

### 3.0 准备

```bash
mkdir my-app && cd my-app
git init   # 可选；sdd-init 在 empty-repo 下也会询问是否 init
# 安装 Skill（见 §2，指向本业务仓库）
```

打开 Cursor 或 CodeBuddy，工作区根目录选 `my-app`。

### 3.1 初始化规格环境 — `sdd-init`

**触发语：**

```
Run sdd-init
```

**你要做的：**

1. 确认 Agent 判定为 **empty-repo**。
2. 按一次一问回答：产品问题、用户、核心功能、非目标、成功标准；命名/文案；不可协商条款条款（建议 3–7 条）；技术栈；是否采用推荐质量门槛。
3. **每个文件落盘前确认**（CV6）：`project.md`、`project-guidelines.md`、`non-negotiables.md`、`tech-stack.md`、`acceptance-gates.md`、风格指南。
4. 中断可再说一次 `Run sdd-init`，从 `setup_state.json` 断点续传。

**完成标志：** 存在如下骨架：

```
specs/
├── project.md              # 产品愿景与目标
├── project-guidelines.md   # 命名 / 文案 / 用语规范
├── non-negotiables.md      # 不可协商条款（违反即 Critical）
├── tech-stack.md           # 技术选型清单
├── acceptance-gates.md     # 质量门槛唯一事实源（覆盖率等）
├── code-style-guide/       # 按技术栈复制的编码规范
├── slice-registry.md       # 工作切片登记表
├── biz-req/                # 业务规格（BR，sdd-biz 写入）
├── eng-req/                # 工程规格（ER，sdd-derive 写入）
├── stories/                # 工作切片（design / plan / notes…）
└── changes/_archive/       # 已归档的规格差分变更
```

### 3.2 写业务需求 — `sdd-biz`

**触发语（默认草稿优先）：**

```
生成业务规格：<用一两段话说清要做什么、给谁用、成功长什么样>
```

需求很模糊时：

```
生成业务规格 --thorough
```

**流程要点：**

1. Agent 先出完整 BR 草稿，不确定处标 `[NEEDS CLARIFICATION]`。
2. 只就标记处澄清（通常 ≤3 轮）；深度模式走 7 阶段访谈。
3. 产物路径：`specs/biz-req/BZ-NNNNN/<id>-*-spec.md`，含 `FR-NNN` / `NFR-NNN` / `SC-NNN`。
4. 状态应为 `draft`（Skill 不会擅自写成 `ready`）。

**可选：**

```
评定优先级 specs/biz-req/BZ-00001/...
```

跳过无妨：`prio-band: not-assessed`，质量评分不扣分。

### 3.3 质量门禁 — `sdd-score` →（可选）`sdd-heal` / `sdd-clarify`

```
评估规格质量 specs/biz-req/BZ-00001/<文件名>.md
```

| 得分 | 判定 | 下一步 |
|------|------|--------|
| ≥90% | Pass | 可将状态推进到 `in-review`，**你确认后**再标 `ready` |
| 70–89% | Revise | `改进规格 <path>` |
| <70% | Rewrite | 先 `改进规格`，必要时 `澄清规格 <path>` |

```
改进规格 specs/biz-req/BZ-00001/<文件名>.md
澄清规格 specs/biz-req/BZ-00001/<文件名>.md
```

**人类门禁：** 只有你确认后，BR 才从 `in-review` → `ready`。未 `ready` 的 BR 不要急着 WRITE 完整 ER 并开 Story 实现。

### 3.4 BR → ER — `sdd-derive`

**推荐顺序：**

```
Derive eng-req from biz-req — ASK mode，针对 specs/biz-req/BZ-00001/...
```

（若范围大，可再：）

```
Derive eng-req from biz-req — PLAN mode
```

```
Derive eng-req from biz-req — WRITE mode
```

**检查清单（生成后你要看的）：**

- [ ] 每个 `FR-NNN` 至少有一条 `ENQ-NNN` 且 `covers: FR-NNN`
- [ ] Gherkin 场景带 `[AC-NNN]` 与 `# covers: ENQ-...`
- [ ] 「覆盖自检」无空白行
- [ ] 对 ER 再跑一次 `评估规格质量 <eng-spec.md>`，≥90% 后再 `ready`

### 3.5 开 Story — `sdd-slice`

```
Run sdd-slice for EN-CORE-001
```

或描述功能/缺陷/重构；无 ER 的纯技术债用 TechDebt ID 规则（见该 Skill）。

**你要确认的产出：**

| 文件 | 看什么 |
|------|--------|
| `design.md` | 触点分析、设计决策的**不可协商条款核对**、AC 映射表 |
| `build-plan.md` | Red-Green 任务、`verifies: AC-NNN`、`[P]` 并行标记 |
| `slice-registry.md` | 已登记本 Story |

### 3.6 TDD 实现 — `sdd-build`

```
Run sdd-build for <story-id>
```

例：`Run sdd-build for EN-CORE-001-memo-lifecycle`

**执行中注意：**

- 严格 Red → Green → Refactor；覆盖率读 `specs/acceptance-gates.md`。
- 偏差三态：`LOCAL`（可记入账本继续）/ `BEHAVIORAL`（需你批准）/ `SPEC-SPLIT`（先修规格或回退实现）。
- 偏差只记在 `delivery-notes.md`，不要写进 `design.md` 当账本。
- 收敛循环：AC 无对应测试或负向断言缺失时补测再继续。

### 3.7 评审 — `sdd-audit`

```
Run sdd-audit for <story-id>
```

六维度含**不可协商条款符合性**。Critical / High **不可忽略**，修完必须复评直至通过。产出：`audit-report.md`。

### 3.8 发布前体检 — `sdd-check`

```
Run sdd-check
```

或只跑确定性脚本：

```bash
python3 <套件或项目内路径>/skills/sdd-check/scripts/validate-specs.py specs/
```

期望：0 error；Critical 断链为 0。报告写入 `specs/integrity-report.md`。

### 3.9 empty-repo 一句话清单

```
sdd-init
  → 生成业务规格 → 评估规格质量 →（改进/澄清）→ 你确认 BR ready
  → Generate ER（ASK → PLAN? → WRITE）→ 评估 ER → ER ready
  → sdd-slice → sdd-build → sdd-audit
  → sdd-check
```

## 4. 场景 B：已有项目继续用（existing-codebase）

适用于：已有代码、测试、甚至文档，但还没有（或只有残缺的）`specs/` 契约。

### 4.1 原则：规格追上代码，而不是立刻重写代码

existing-codebase 的目标是先建立**可追溯的规格层**，再按缺口开 Story。禁止一上来大范围按「理想 ER」重写实现。

### 4.2 第一步仍是 `sdd-init`（existing-codebase 模式）

在业务仓库根目录安装 Skill 后：

```
Run sdd-init
```

Agent 应：

1. 扫到源码 → 判定 **existing-codebase**。
2. **先只读扫描**（尊重 `.gitignore`），推断技术栈，请你确认。
3. **不擅自改现有业务代码**；只新建/补齐 `specs/` 下基线文档。
4. 不可协商条款与门槛要按「现状可执行」来定（例如：现有覆盖率若低于推荐值，先写清豁免与达标计划，避免第二天所有 Story 全红）。

若仓库里已有零散 README/设计文档：在回答产品愿景问题时主动引用，让 Agent 吸收进 `project.md`，避免两套真相。

### 4.3 盘点现状（人工 + Agent）

建议在聊天中给出明确任务：

```
只读扫描本仓库：列出主要模块、对外接口、现有测试与覆盖率工具。
对照即将生成的 specs，标出：已有行为、无测试的行为、与文档不一致的行为。
不要修改代码。
```

把结论记在临时笔记或 Issue；后续写 BR/ER 时当作输入。

### 4.4 为「已实现能力」补 BR / ER（描述现状，标出差距）

对**已经在线上或主干里的行为**：

```
生成业务规格：描述当前系统已具备的 <能力>，成功标准对齐现有用户可观察行为；
未知处标 [NEEDS CLARIFICATION]，不要发明未实现的功能。
```

然后：

```
评估规格质量 <br-path>
Derive eng-req from biz-req — 先 ASK 再 WRITE；
ER 的 Gherkin 必须能被现有测试或即将补的测试证伪。
```

**关键约定：**

| 情况 | 做法 |
|------|------|
| 代码行为正确、缺规格 | BR/ER 写清现状 → Story 可标为「规格对齐 / 补测」，`plan` 以补测试与追溯为主 |
| 规格（或产品口头约定）与代码不一致 | **不要悄悄改代码**；开 `sdd-revise` 或显式 Story，在该 Story 的 `delivery-notes.md` 第 3 节按 SPEC-SPLIT / BEHAVIORAL 协议登记 |
| 大范围遗留无测代码 | 在 `acceptance-gates.md` 写豁免 + 替代验证；新代码仍走新门槛 |

### 4.5 从「最高风险缺口」开第一个 Story

不要试图一次 Spec 化整个单体。推荐顺序：

1. 对外 API / CLI 契约
2. 资金/权限/数据一致性路径
3. 最近常改的模块

```
Run sdd-slice：为 <模块> 补齐与 EN-XXX 对齐的验收测试与必要修复
```

其后与 empty-repo 相同：`sdd-build` → `sdd-audit` → `sdd-check`。

### 4.6 已有项目若已有部分 `specs/`（从 v1 或手写迁到 v2）

旧名对照如下。改完后按第 2 步重跑校验。

| 旧常见名 | 本套件 |
|----------|--------|
| `sdd-setup` 等 | `sdd-init` / `sdd-slice` / `sdd-derive` / … |
| `sdd-ledger.mdc` | `sdd-agent-kit.mdc`（`agent/cursor/`） |
| `product.md` / `constitution.md` / `quality-gates.md` | `project.md` / `non-negotiables.md` / `acceptance-gates.md` |
| `vision.md` / `voice-and-naming.md` / `stack.md` / `style-guides/` | `project.md` / `project-guidelines.md` / `tech-stack.md` / `code-style-guide/` |
| `dd.md` / `plan.md` / `summary.md` | `design.md` / `build-plan.md` / `delivery-notes.md` |
| `br/` / `biz/` / `eng/` / `eng-reqs/` | `biz-req/` / `eng-req/` |
| `derives-from` / `doc-type` | `sourced-from` / `artifact-kind` |
| Backflow MINOR/MAJOR | Drift LOCAL/BEHAVIORAL（另有 SPEC-SPLIT） |
| 契约 `C1`…`C9` | `CV1`…`CV7`：C1+C5→CV1，C2→CV2，C3→CV3（新增「由测试证明」），C4+C6→CV4，C7→CV5（新增「只能增量修改」），C8+C9→CV6，新增 CV7（流程与风险成正比） |

1. 统一 frontmatter：`artifact-kind`、`sourced-from`/`owned-by`、五态 `status`、条目 ID。抽出覆盖率数字到 `acceptance-gates.md`；补 `non-negotiables.md`。
2. 跑：

```bash
python3 skills/sdd-check/scripts/validate-specs.py specs/
```

3. 有行为变更需求时用 `sdd-revise`，不要直接改 `ready` 文档正文。

### 4.7 existing-codebase 一句话清单

```
安装 Skill → sdd-init（existing-codebase，只读推断）
  → 盘点模块/测试/文档矛盾
  → 为关键能力补 BR → 质量门禁 → ER（对齐现状）
  → 按风险开 Story（优先补测与契约）→ implement → review → analyze
  → 以后改行为一律 sdd-revise
```

## 5. 场景 C：日常迭代（N 的路径）

规格已 `ready`/`done`，要加功能、改接口、改验收：

```
Run sdd-check          # 先体检，可选但推荐
Run sdd-revise           # 或：提出变更：<一句话>
```

三阶段：

1. **PROPOSE** — `proposal.md` + `deltas/*.md`（ADDED/MODIFIED/REMOVED）→ **你批准**
2. **IMPLEMENT** — 复用 `sdd-slice` → `sdd-build` → `sdd-audit`
3. **ARCHIVE** — dry-run diff → 确定性合并回上游 → `_archive` → 再 `sdd-check`

| 改动类型 | 走哪个 |
|----------|--------|
| 改行为 / 增删 FR·ENQ·AC | `sdd-revise` |
| 修 bug：代码违背已有 AC，或规格未覆盖处的明显缺陷 | 快速通道，不开新切片：先列出必须保持不变的 AC，再修复 + 回归测试；Story 已 `done` 时把测试和不变 AC 记进其 `delivery-notes.md` §4（见 `sdd-build`） |
| 需要决定行为「应该是什么」的「修复」 | `sdd-revise` |
| 在一个 `ready` 的 ER 内加小功能（≤ 3 个 AC，不动 BR / 不可协商项 / 门禁 / 技术栈，一个 Story） | `sdd-revise` 快速模式（`快速变更：...`）：提案 + delta + 精简 Story 只批准一次 |
| 错别字、格式、补测（行为不变） | 直接改 |
| 补小节、编号、澄清（行为不变） | `sdd-heal` |

## 6. 十二个 Skill 速查卡

| Skill | 触发语示例 | 主要产出 | 何时用 |
|-------|------------|----------|--------|
| `sdd-init` | `Run sdd-init` | `specs/` 基线 + 目录树 | 新项目或首次引入 SDD |
| `sdd-biz` | `生成业务规格：...` | `specs/biz-req/BZ-*/` | 新业务需求 |
| `sdd-score` | `评估规格质量 <path>` | 评分与改进清单 | BR/ER 门禁 |
| `sdd-heal` | `改进规格 <path>` | 修订后的 BR/ER | 分 <90% |
| `sdd-clarify` | `澄清规格 <path>` | ≤5 问 + 回写 | 定稿前消歧 |
| `sdd-prio` | `评定优先级 <path>` | `prio-band` | 可选排期 |
| `sdd-derive` | `Derive eng-req from biz-req` | `eng-req/EN-*/eng-spec.md` | BR→可实现规格 |
| `sdd-slice` | `Run sdd-slice` | `design.md` + `build-plan.md` | 开实现单元 |
| `sdd-build` | `Run sdd-build for <id>` | 代码 + `delivery-notes.md` | TDD 落地 |
| `sdd-audit` | `Run sdd-audit` | `audit-report.md` | 合并前评审 |
| `sdd-check` | `Run sdd-check` | `integrity-report.md` | 一致性体检 / CI |
| `sdd-revise` | `Run sdd-revise` / `快速变更：...` | `changes/CH-*/` | 已发布规格演进；小功能走快速模式 |

## 7. Cursor 与 CodeBuddy 使用差异（实操层）

| 点 | Cursor | CodeBuddy |
|----|--------|-----------|
| Skill 目录 | `.cursor/skills/` | `.codebuddy/skills/` |
| 发现方式 | Agent 按 description 匹配；可用自然语言点名 Skill | 同上；另可用 `/skills`、安装命令 |
| 推荐工作流 | Agent 模式聊天；复杂变更可开独立 Composer/Agent 会话，会话开头贴触发语与路径 | 同左；注意项目级 Skill 优先 |
| Agent 常驻指令 | 根目录 `AGENTS.md`（或改用 `agent/cursor/sdd-agent-kit_cn.mdc`，二选一） | 项目规则/记忆，或根目录 `AGENTS.md`（正文见 `agent/STANDING_cn.md`） |
| 脚本 | 终端跑 `validate-specs.py`；Agent 也可代跑 | 同左；Skill 内 `scripts/` 路径相对 Skill 目录 |

**两边通用的会话开场模板：**

```
请严格按 sdd-build Skill 执行。
Story：specs/stories/<id>/
先读 build-plan.md 与 design.md，再读 specs/acceptance-gates.md 与 non-negotiables.md。
写文件前列出将改路径并等我确认。
```

把 `sdd-build` 换成当前阶段的 Skill 名即可。

## 8. 常见问题

**Q：Agent 没走 Skill，直接开写代码？**  
A：会话开头写明 `Run ...` / `生成业务规格`；确认 Skill 已安装；要求「先读 SKILL.md 再执行」。

**Q：empty-repo 能否跳过 BR 直接 ER？**  
A：不推荐。无 FR 的 ER 无法做条目级覆盖自检，`sdd-check` 会报未兑现/幽灵需求。极小spike 可本地试验，合入主干前仍应补 BR→ER。

**Q：existing-codebase 现有测试很多，还要不要按 plan 重写？**  
A：优先把现有测试映射到 `[AC-NNN]`（在 `design.md` AC 映射表写清）；缺口才补测。不要为「形式上的 Red」删除已有有效测试。

**Q：旧版本的 Skill 名找不到？**  
A：Skill 和规格文件都改过名，对照表在 §4.6。然后用 `scripts/install.py` 重新安装。

**Q：能否只装部分 Skill？**  
A：可以。最小闭环：`sdd-init` + `sdd-biz` + `sdd-score` + `sdd-derive` + `sdd-slice` + `sdd-build` + `sdd-audit`。强烈建议加上 `sdd-check`；有迭代则加 `sdd-revise`。

## 9. 与样例项目对照练习

在动手真实项目前，建议用 `samples/memo-box` 走读一遍产物，对照 [样例演练指南](./sample-walkthrough_cn.md)。可在样例上练习：

```
Run sdd-check
提出变更：为 memo-box 增加 rm <name> 删除备忘的能力
```

观察 `sdd-revise` 的 delta 与归档合并是否保持追溯链不断。

---

**文档版本：** 与套件 v2.1 对齐（2026-12-08；变更见 [CHANGELOG](../CHANGELOG.md)）。Skill 语义变更以各目录 `SKILL.md` / `skill.yaml` 为准。
