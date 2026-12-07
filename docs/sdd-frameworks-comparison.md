# SDD（规格驱动开发）框架对比

> 整理日期：2026-11-05。各框架信息来自当天抓取的官方页面（见文末「来源」）。SDD Agent Kit 一节于 2026-12-08 按公开仓库 `main` 分支更新。

## 1. 结论速览

| 你的情况 | 推荐 |
|----------|------|
| 新项目、想最快用上、社区资料多 | **Spec Kit** |
| 已有代码、频繁小改动、要轻量 | **OpenSpec** |
| 想要 IDE 一体化体验（任务一键执行、并行） | **Kiro**（闭源） |
| 想模拟完整敏捷团队、多角色协作 | **BMAD-METHOD** |
| 主要问题是 AI 不守团队代码规范 | **Agent OS** |
| 需要需求→测试全链路可追溯、有审计/合规要求 | **SDD Agent Kit**（设计最贴合，但尚无社区验证） |

**Kiro 的 SDD 开源吗？** 不开源。`github.com/kirodotdev/Kiro` 只放 issue、文档和 issue 自动化脚本，README 写明 "The Kiro product source code is not hosted here"，版权声明为 All Rights Reserved。它的规格文件是普通 Markdown，格式可以照搬，但 IDE 里的执行体验无法复制。

**一个共同趋势：** 各家都在解决"流程太重"的问题——Kiro 有 Quick Spec，BMAD 自称"规模自适应"，Spec Kit 加了修 bug 扩展，SDD Agent Kit 加了快速通道和 CV7「流程与风险成正比」。

## 2. 各框架简介

### Spec Kit（GitHub）

- **许可 / 热度：** MIT，约 147k star，社区最大。
- **安装：** Python 3.11+ 与 uv；`uv tool install specify-cli`，再 `specify init <项目> --integration <工具>`。
- **流程：** `/speckit-constitution`（每个项目一次）→ `/speckit-specify` → `/speckit-plan` → `/speckit-tasks` → `/speckit-implement` ⇄ `/speckit-converge`（循环直到 `Converged`）。
- **扩展：** 修 bug（`/speckit-bug-assess` → `-fix` → `-test`）、想法评估（`/speckit-assess-*`，结论 go / needs-clarification / kill）；另有 preset、workflow、扩展目录、离线使用等。
- **特点：** 从 0 到 1 最顺；有「已有项目」和「演进已有规格」的文档，但核心仍以单个功能为单位推进。

### OpenSpec（Fission-AI）

- **许可 / 热度：** MIT，约 74k star。
- **安装：** 独立安装脚本、npm（`@fission-ai/openspec`，Node 22.12+）、Homebrew 等；项目里 `openspec init`。
- **流程（OPSX）：** `/opsx:explore`（可选）→ `/opsx:propose <名字>` → `/opsx:apply` → `/opsx:archive`。扩展档另有 `new / continue / ff / verify / bulk-archive / onboard`。
- **目录：** `openspec/specs/` 放当前生效规格；`openspec/changes/<变更>/` 放 `proposal.md`、`specs/`（增量）、`design.md`、`tasks.md`；归档到 `changes/archive/<日期>-<变更>/`。需求用 SHALL 句式 + WHEN/THEN 场景。
- **特点：** 明确定位"为已有项目而生"、流程轻；支持 30+ 工具；新功能 Stores（beta）让多个仓库共享一份规划。默认开启匿名遥测，可关闭。

### Kiro（AWS，闭源 IDE）

- **形态：** IDE，另有 CLI 和 Web 版。
- **规格文件：** 每个 spec 三份文件——`requirements.md`（修 bug 时为 `bugfix.md`）、`design.md`、`tasks.md`。
- **规格类型：** Feature Spec（可选「需求优先」或「设计优先」）、**Quick Spec**（熟悉的功能一次生成三份文件，跳过审批关口）、**Bugfix Spec**（记录现状 / 期望 / 不变的行为）。
- **执行：** `tasks.md` 上实时显示进度；「全部执行」时按依赖关系分成多波，波内任务并行。IDE 里还有基于属性的测试（Correctness）。
- **特点：** 体验最完整；但锁定在 Kiro 一个工具里。早期文档用 EARS 句式写需求，当前 Specs 页面只说"structured notation"。

### BMAD-METHOD

- **许可 / 热度：** MIT，约 55k star。
- **版本：** 稳定版 v6.12（`npx bmad-method install`，只修 bug）；V7 处于 alpha，改为 skill 形式，可通过 Claude Code / Codex 插件市场安装，目标 2026 年 11 月中发布。
- **流程：** 澄清 → 规划 → 构建并验证 → 学习调整 → 回到规划；小改动直接进入构建。
- **特点：** 多视角（产品、架构、UX、开发、测试）协作；「规模自适应」；有测试架构、整个 Epic 无人值守执行等官方模块。适合愿意接受较重流程、想要完整团队角色的场景。

### Agent OS（Builder Methods）

- **许可 / 热度：** MIT，约 5.6k star。
- **定位：** 与其说是 SDD 流程，不如说是**规范注入**：从代码库提炼团队规范（Discover）、按需注入（Deploy）、帮助写出更好的规格（Shape Spec）、整理索引（Index）。
- **支持：** Claude Code、Cursor、Antigravity 等。安装与命令细节在官网文档。

### Tessl（已转型）

- 上次列入时它是"规格即源码"方向的 SDD 产品；**现已转型为商业化的"Agent 赋能平台"**，核心是 skill 注册中心与定时执行的 loop，首页不再提规格。有免费额度，闭源。**不再作为 SDD 框架对比。**

### SDD Agent Kit（darrellwang）

- **许可 / 热度：** MIT；公开仓库，社区尚小（提交数、star 数变化快，这里不记录）。
- **组成：** 12 个 `sdd-*` skill + Agent 常驻指令（`AGENTS.md`）+ Go 示例项目 memo-box + 零依赖校验脚本。
- **流程：**
  - **首次（1 的路径）：** `sdd-init` → `sdd-biz` → `sdd-score`（→ `sdd-heal` / `sdd-clarify`）→ `sdd-derive` → `sdd-slice` → `sdd-build` → `sdd-audit` → `sdd-check`
  - **迭代（N 的路径）：** `sdd-check` → `sdd-revise` 提案 → slice / build / audit → `sdd-revise` 归档 → `sdd-check`
  - **快速通道：** 修 bug、行为不变的改动不开新切片；修 bug 时先列出必须保持不变的 AC
  - **快速变更：** 在一个已发布 ER 内加小功能（≤ 3 个 AC，不动 BR），提案、增量、精简 Story 一次完成，只批准一次
  - **按依赖分波执行：** 计划里可写 `depends-on`，`validate-specs.py --waves` 算出每个 Phase 的执行波次，同一波内可并行
- **工作契约 CV1–CV7：** 规格以纯文本存于仓库；权威只存一处；条目可判定并由测试证明；追溯可机器计算；已发布规格只能增量修改；人在标明的关口做决定；流程与风险成正比。
- **安装：** `scripts/install.py`（零依赖，支持 Cursor / CodeBuddy / Claude Code / Copilot，重跑即升级）；Claude Code 插件 `ai-sdd-kits`（`/plugin install ai-sdd-kits --marketplace darrellwang/ai-sdd-kits`，只含 skill，常驻指令仍用 `install.py --ide claude` 安装）。

## 3. 对比总表

| 维度 | Spec Kit | OpenSpec | Kiro | BMAD | Agent OS | SDD Agent Kit |
|------|----------|----------|------|------|----------|---------------|
| 开源 | ✅ MIT | ✅ MIT | ❌ 闭源 | ✅ MIT | ✅ MIT | ✅ MIT |
| 社区热度 | ~147k ★ | ~74k ★ | 商业产品 | ~55k ★ | ~5.6k ★ | 0 ★ |
| 形态 | CLI + 斜杠命令 | CLI + 斜杠命令 | IDE / CLI / Web | skill / 插件 | 命令 + 规范库 | skill + 安装脚本 |
| 支持工具 | 多（以集成方式接入） | 30+ | 仅 Kiro | Claude Code、Codex 等 | Claude Code、Cursor 等 | Cursor、CodeBuddy、Claude Code、Copilot |
| 新项目 | ★★★ | ★★ | ★★★ | ★★★ | ★ | ★★★ |
| 已有项目迭代 | ★★ | ★★★ | ★★ | ★★ | ★★ | ★★★ |
| 增量修改已发布规格 | 演进已有规格 | ✅ ADDED 等增量 + 归档 | — | — | — | ✅ ADDED / MODIFIED / REMOVED + 确定性合并 |
| 修 bug 路径 | ✅ bug 扩展 | 走一次变更 | ✅ Bugfix Spec | 小改动直接构建 | — | ✅ 快速通道 + 不变 AC 清单 |
| 轻量通道 | — | 本身就轻 | ✅ Quick Spec | ✅ 规模自适应 | — | ✅ 快速通道 + 快速变更 |
| 可追溯 | AI 一致性分析 | 规格 ↔ 变更 | 需求 → 任务 | 文档传递上下文 | — | **条目级 ID + 脚本校验** |
| 产品侧（需求打分、优先级） | 想法评估扩展 | — | — | 产品视角 | — | ✅ biz / score / heal / prio |
| 并行执行 | — | — | ✅ 依赖分波 | Loop 模块 | — | ✅ 依赖分波（`depends-on` + `--waves`，按 Phase） |
| 流程轻重 | 中 | **轻** | 中（可选轻） | 重（可自适应） | 轻 | 中重（完整链路 + 快速通道 / 快速变更） |

★ 为主观评估。「—」表示官方页面未提及，不代表一定没有。

## 4. 专项对比

### 4.1 修 bug 怎么走

| 框架 | 做法 |
|------|------|
| Spec Kit | 安装 bug 扩展：评估 → 修复 → 测试，产物在 `.specify/bugs/<slug>/`，结论 verified / partial / failed |
| OpenSpec | 没有专门通道，开一个轻量变更 propose → apply → archive |
| Kiro | Bugfix Spec：`bugfix.md` 记录现状、期望行为、**不应改变的行为**，再走设计和任务 |
| BMAD | 规模自适应，清楚的小改动直接进入构建 |
| SDD Agent Kit | 不开新切片。Story 已完成时：先列出必须保持不变的 AC，再写回归测试并修复，测试、修复提交和不变 AC 一起登记到该 Story `delivery-notes.md` §4；规格没覆盖的缺陷记为 §6 遗留项，由 `sdd-check` 提示后走 `sdd-revise` 补 AC；需要决定行为"应该是什么"的就不算修 bug |

「必须保持不变的 AC」借鉴自 Kiro Bugfix Spec 的"不应改变的行为"；`sdd-audit` 会检查这份清单是否存在、对应测试是否仍然通过。

### 4.2 可追溯性

SDD Agent Kit 是唯一做到**条目级、可机器校验**的：`FR → ENQ → AC → 任务 → 测试`，每一环用 `covers` / `verifies` 链接，`validate-specs.py`（仅用标准库）检查断链、孤儿条目、状态矛盾，退出码可直接用于 CI。Spec Kit 和 OpenSpec 依赖 AI 做一致性分析，结果不确定。

### 4.3 已发布规格怎么改

OpenSpec 和 SDD Agent Kit 思路一致：不改原文，用增量描述差异，完成后合并回去并归档。SDD Agent Kit 多了两点：归档前先预演完整 diff，合并规则是确定性的；并把它写成契约 CV5。

### 4.4 流程轻重

- **最轻：** OpenSpec、Agent OS。
- **可选轻：** Kiro 的 Quick Spec、BMAD 的规模自适应。
- **分级：** SDD Agent Kit 的完整链路有 BR → ER → 切片三层，加上打分、审计；另有两条轻量路径：
  - **快速通道：** 修 bug、行为不变的改动。
  - **快速变更：** 借鉴 Kiro Quick Spec，在一个已发布 ER 内加小功能，例如加一个命令行参数。和 Quick Spec 不同的是，它仍保留增量、一次人工批准和审计，只省掉切片的多次单独确认。

## 5. SDD Agent Kit 的定位与差距

**独有优势：**

1. 条目级追溯 + 零依赖校验脚本，可直接接入 CI。
2. 从产品到工程的完整链路，并有规格质量打分和自动修复（其他框架基本从工程需求开始）。
3. 偏差三分类（LOCAL / BEHAVIORAL / SPEC-SPLIT），只记在一个账本里。
4. 7 条工作契约有明确编号，审计时可以直接引用。
5. 中英双语文档，并有脚本检查两种语言的标题结构是否对齐。

**已借鉴并实现：**

1. **修 bug 的"必须保持不变的 AC"清单**（来自 Kiro Bugfix Spec）。
2. **小功能的快速变更模式**（来自 Kiro Quick Spec）。
3. **按依赖分波执行**（来自 Kiro）：计划里写 `depends-on`，校验脚本检查依赖是否存在、是否指向后面的 Phase、是否循环，并用 `--waves` 输出波次。与 Kiro 不同，分波只在一个 Phase 内进行，以保留 Phase 检查点。

**主要差距（按影响排序）：**

1. **没有社区验证。** 仓库已公开、插件可安装，但还没有外部用户的反馈与贡献。
2. **并行依赖 agent 能力。** 分波由脚本算出，但并行执行要靠 agent 能否启动子 agent；不支持时只能按波次逐个执行。Kiro 是在 IDE 里原生并行。
3. **不支持跨仓库规划。** OpenSpec 已有 Stores（beta）。
4. **术语门槛偏高。** 已加 5 分钟快速上手，但概念数量仍多于 OpenSpec。

## 6. 来源

抓取于 2026-11-05：

- Spec Kit：<https://github.com/github/spec-kit>
- OpenSpec：<https://github.com/Fission-AI/OpenSpec>
- Kiro Specs 文档：<https://kiro.dev/docs/specs/>；Kiro 仓库（是否开源）：<https://github.com/kirodotdev/Kiro>
- BMAD-METHOD：<https://github.com/bmad-code-org/BMAD-METHOD>
- Agent OS：<https://github.com/buildermethods/agent-os>
- Tessl：<https://tessl.io>
- SDD Agent Kit：<https://github.com/darrellwang/ai-sdd-kits>

**未能核实的部分：**

- Spec Kit、OpenSpec、Agent OS 的仓库页面没有显示最新版本号和发布日期。
- Spec Kit 支持的完整工具列表在另一个文档页，未抓取。
- Kiro 当前是否仍使用 EARS 句式，Specs 页面没写。
- Agent OS 的具体命令和生成的文件在其官网文档里，未抓取。
