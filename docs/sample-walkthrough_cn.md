# 样例项目演练指南：memo-box

`samples/memo-box` 是一个**可直接编译运行**的 SDD 样例，展示从业务需求到代码评审的完整**条目级**追溯链。

本文两用：

1. **对照成品**：看 `samples/memo-box` 里每一步留下了什么文件。
2. **照着做新项目**：按第 4 节的提示词与 Skill，在空仓库复刻同一条 empty-repo 链路。

> English：[English](./sample-walkthrough.md)  
> 安装 Skill / 常驻指令见 [使用指南](./sdd-kit-usage-guide_cn.md) §2。

## 1. 项目是什么

本地备忘收件箱 CLI（Go ≥ 1.22，仅标准库，零外部依赖）：

```bash
memobox start buy-milk    # 开始一条备忘
memobox status            # 查看全部备忘
memobox stop buy-milk     # 停止并输出耗时
```

状态文件默认写在 `.memobox/memos.json`；可用环境变量 `MEMOBOX_HOME` 改目录。

## 2. 环境准备

| 依赖 | 用途 | 最低版本 |
|------|------|----------|
| Go | 编译 / 测试 / 安装 | 1.22+（`go version`） |
| Python 3 | 跑 `validate-specs.py` | 3.8+（仅标准库） |
| Cursor 或 CodeBuddy | 执行 SDD Skill | 已按使用指南安装 12 个 Skill + `AGENTS.md` |

在**业务仓库根目录**（新项目）或本套件仓库根目录确认 Skill 可用：

```
列出当前可用的 SDD skills，并说明 sdd-init 会产出哪些文件
```

## 3. 编译、安装、运行与验证

以下均在 `samples/memo-box` 目录执行（新项目把路径换成你的仓库根即可）。

### 3.1 编译

```bash
cd samples/memo-box

# 当前目录产出二进制
go build -o memobox ./cmd/memobox

# 交叉编译示例（可选）
GOOS=linux   GOARCH=amd64 go build -o memobox-linux-amd64   ./cmd/memobox
GOOS=darwin  GOARCH=arm64 go build -o memobox-darwin-arm64  ./cmd/memobox
GOOS=windows GOARCH=amd64 go build -o memobox.exe           ./cmd/memobox
```

本样例是单二进制 CLI，**没有服务端、没有容器编排、没有云部署**。所谓「部署」= 把二进制放到 PATH 可执行位置（或任意目录后用绝对路径调用）。

### 3.2 安装到本机 PATH

```bash
# 安装到 GOPATH/bin 或 GOBIN（需该目录已在 PATH 中）
go install ./cmd/memobox

# 或手动安装
go build -o memobox ./cmd/memobox
sudo mv memobox /usr/local/bin/   # Linux / macOS 示例
```

### 3.3 不安装直接跑

```bash
go run ./cmd/memobox start buy-milk
go run ./cmd/memobox status
go run ./cmd/memobox stop buy-milk
```

### 3.4 测试与静态检查

```bash
go test ./... -v -count=1     # 样例 26 个测试全绿
go test ./... -cover          # 对照 specs/acceptance-gates.md 门槛
gofmt -l .                    # 无输出 = 通过
go vet ./...                  # 无输出 = 通过
```

### 3.5 规格结构校验（可进 CI）

```bash
# 在套件仓库内相对路径：
python3 ../../skills/sdd-check/scripts/validate-specs.py specs/
# → 期望 0 error / 0 warning
```

### 3.6 手动冒烟（对齐 ER 的 Gherkin）

```bash
export MEMOBOX_HOME=/tmp/memobox-demo
rm -rf "$MEMOBOX_HOME"

go run ./cmd/memobox start buy-milk
go run ./cmd/memobox start buy-milk   # → error: memo already running
go run ./cmd/memobox status
go run ./cmd/memobox stop buy-milk
go run ./cmd/memobox stop ghost       # → error: memo not found
cat "$MEMOBOX_HOME/memos.json"       # 查看持久化状态
```

### 3.7 发布清单（样例级）

| 步骤 | 命令 / 动作 | 通过标准 |
|------|-------------|----------|
| 测试 | `go test ./... -count=1` | 全绿 |
| 覆盖率 | `go test ./... -cover` | 满足 `acceptance-gates.md` |
| 格式 / vet | `gofmt -l .` / `go vet ./...` | 无输出 |
| 规格体检 | `validate-specs.py` 或 `Run sdd-check` | 0 Critical |
| 构建产物 | `go build -o memobox ./cmd/memobox` | 单文件二进制 |
| 分发 | 拷贝二进制 / `go install` | 目标机可执行，无需运行时服务 |

## 4. 从零复刻：逐步提示词与 Skill

下面是 memo-box 走过的 **empty-repo 主路径**。  
**新项目**：在空目录打开 Agent，逐步粘贴「提示词」。  
**对照样例**：每步「对照产物」栏可打开 `samples/memo-box/...` 看成品长什么样。

> 约定：提示词可直接复制；尖括号 `<...>` 换成你的内容。Agent 一次一问时按样例意图作答即可。

### 总览

```
sdd-init
  → sdd-biz →（可选 sdd-prio）→ sdd-score →（可选 sdd-heal / sdd-clarify）→ 你确认 BR ready
  → sdd-derive（ASK → WRITE）→ sdd-score → 你确认 ER ready
  → sdd-slice → sdd-build → sdd-audit → sdd-check
```

---

### Step 0 — 建仓库并安装套件

**你做：**

```bash
mkdir my-memo-box && cd my-memo-box
git init   # 可选

# 从套件仓库拷贝 Skill + 常驻指令（路径按本机调整）
KIT_ROOT=/path/to/ai-sdd-kits
mkdir -p .cursor/skills .cursor/rules
for s in sdd-clarify sdd-biz sdd-heal sdd-check sdd-revise sdd-derive \
         sdd-build sdd-slice sdd-audit sdd-init sdd-score sdd-prio; do
  cp -a "$KIT_ROOT/skills/$s" ".cursor/skills/$s"
done
cp "$KIT_ROOT/agent/STANDING_cn.md" ./AGENTS.md
cp "$KIT_ROOT/agent/cursor/sdd-agent-kit_cn.mdc" .cursor/rules/sdd-agent-kit.mdc
```

用 Cursor / CodeBuddy 打开 `my-memo-box` 作为工作区根。

---

### Step 1 — 初始化规格骨架 · Skill：`sdd-init`

**提示词：**

```
Run sdd-init
```

**交互时按 memo-box 意图回答（摘要）：**

| Agent 可能问的 | 样例答案方向 |
|----------------|--------------|
| 仓库模式 | empty-repo |
| 产品是什么 | 本地备忘收件箱 CLI：start / stop / status |
| 用户 | 个人开发者，离线/内网，在意隐私 |
| 非目标 | 云同步、GUI、报表、多机 |
| 不可协商条款 | 零外部依赖；数据不出本机；状态写入原子；覆盖率只升不降 |
| 技术栈 | Go ≥ 1.22，仅标准库，`go test` |
| 质量门槛 | 采用推荐门槛，写入 `acceptance-gates.md` 唯一事实源 |

**完成标志：** 存在 `specs/project.md`、`project-guidelines.md`、`non-negotiables.md`、`tech-stack.md`、`acceptance-gates.md`、`code-style-guide/`、`slice-registry.md` 及空的 `biz-req/` / `eng-req/` / `stories/`。

**对照产物：** `samples/memo-box/specs/project.md` 等同名文件。

---

### Step 2 — 写业务规格 · Skill：`sdd-biz`

**提示词（推荐，草稿优先）：**

```
生成业务规格：本地备忘收件箱 CLI。个人开发者用一条命令 start/stop/status 追踪本机任务耗时；
数据只存本地 JSON；同名 running 时拒绝重复 start；空 status 要有引导提示；不写云同步/GUI/报表。
成功标准：安装到首次 start < 60 秒，常规命令 p95 < 100ms，状态文件损坏时可读错误而非 panic。
```

需求很糊时改用：

```
生成业务规格 --thorough
```

**你要做的：** 只回答 `[NEEDS CLARIFICATION]` 标记处；确认产出含 `FR-001`…、`NFR-…`、`SC-…`；状态保持 `draft`（不要让 Agent 擅自标 `ready`）。

**对照产物：** `specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md`

---

### Step 3（可选）— 战略优先级 · Skill：`sdd-prio`

**提示词：**

```
评定优先级 specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md
```

样例结果：`prio-band: Band-B`。跳过亦可（`not-assessed` 不扣质量分）。

---

### Step 4 — 质量门禁 · Skill：`sdd-score`（必要时 `sdd-heal` / `sdd-clarify`）

**提示词：**

```
评估规格质量 specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md
```

| 得分 | 判定 | 下一步提示词 |
|------|------|----------------|
| ≥90% | Pass | 人工确认后将 BR 标为 `ready` |
| 70–89% | Revise | `改进规格 specs/biz-req/BZ-00001/...` |
| <70% | Rewrite | 先 `改进规格 ...`，必要时 `澄清规格 ...` |

样例 BR：`quality-score: 92%`，状态最终为 `done`（实现完成后）。**进入 derive 前至少应为 `ready`。**

---

### Step 5 — BR → ER · Skill：`sdd-derive`

**提示词（建议按序）：**

```
Derive eng-req from biz-req — ASK mode，针对 specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md
```

```
Derive eng-req from biz-req — WRITE mode，针对 specs/biz-req/BZ-00001/BZ-00001-local-memo-inbox-spec.md
```

范围大时可在 ASK 与 WRITE 之间插入：

```
Derive eng-req from biz-req — PLAN mode / SPLIT mode
```

**生成后自检：**

- [ ] 每个 `FR-NNN` 至少一条 `ENQ-NNN` 且 `covers: FR-NNN`
- [ ] Gherkin 带 `[AC-NNN]` 与 `# covers: ENQ-...`
- [ ] 「覆盖自检」无空白行

再跑：

```
评估规格质量 specs/eng-req/EN-CORE-001/eng-spec.md
```

≥90% 后由你确认 ER → `ready`。

**对照产物：** `specs/eng-req/EN-CORE-001/eng-spec.md`（ENQ-001~004，AC-001~007）

---

### Step 6 — 开 Story · Skill：`sdd-slice`

**提示词：**

```
Run sdd-slice for EN-CORE-001
```

**确认产出：**

| 文件 | 看什么 |
|------|--------|
| `design.md` | 触点分析、设计决策的不可协商条款核对、AC 映射表 |
| `build-plan.md` | Red-Green 任务、`verifies: AC-NNN`、`[P]` 并行标记 |
| `slice-registry.md` | 已登记本 Story |

**对照产物：** `specs/stories/EN-CORE-001-memo-lifecycle/design.md`、`build-plan.md`

---

### Step 7 — TDD 实现 · Skill：`sdd-build`

**提示词：**

```
Run sdd-build for EN-CORE-001-memo-lifecycle
```

**执行中注意：**

- 严格 Red → Green → Refactor；覆盖率只读 `specs/acceptance-gates.md`。
- 偏差三态：`LOCAL` / `BEHAVIORAL`（需你批准）/ `SPEC-SPLIT`（先修规格）。
- 账本只写 `delivery-notes.md`；收敛循环补齐缺测 / 负向断言。

**本步同时完成编译与测试**（Agent 应跑 `go test`；你也可本地验证 §3）。

**对照产物：** `cmd/`、`internal/`、`delivery-notes.md`（含 D-1 SPEC-SPLIT 实例）

---

### Step 8 — 代码评审 · Skill：`sdd-audit`

**提示词：**

```
Run sdd-audit for EN-CORE-001-memo-lifecycle
```

Critical / High 不可忽略，修完必须复评。期望样例级结论：APPROVE。

**对照产物：** `specs/stories/EN-CORE-001-memo-lifecycle/audit-report.md`

---

### Step 9 — 发布前体检 · Skill：`sdd-check`

**提示词：**

```
Run sdd-check
```

或只跑脚本（见 §3.5）。期望：0 error；Critical 断链为 0。

**对照产物：** `specs/integrity-report.md`

---

### Step 10 — 编译安装与冒烟

按 §3 执行 `go build` / `go install` / 手动冒烟。新项目若有额外分发方式（容器、包管理器），写进你自己的 `tech-stack.md`「构建与分发」节——memo-box 仅单二进制拷贝。

## 5. 目录结构与追溯链

```
samples/memo-box/
├── go.mod / cmd/ / internal/          # 代码与测试
└── specs/                             # SDD 规格层
    ├── project.md                     # ① sdd-init
    ├── project-guidelines.md          # ① sdd-init
    ├── non-negotiables.md             # ① sdd-init（C-1 ~ C-4）
    ├── tech-stack.md                  # ① sdd-init（含构建命令）
    ├── acceptance-gates.md            # ① sdd-init（门槛唯一事实源）
    ├── code-style-guide/              # ① sdd-init
    ├── slice-registry.md
    ├── biz-req/BZ-00001/              # ② sdd-biz（Band-B, 92%）
    ├── eng-req/EN-CORE-001/           # ③ sdd-derive
    ├── stories/EN-CORE-001-memo-lifecycle/
    │   ├── design.md                  # ④ sdd-slice
    │   ├── build-plan.md              # ④ sdd-slice
    │   ├── delivery-notes.md          # ⑤ sdd-build
    │   └── audit-report.md            # ⑥ sdd-audit
    └── integrity-report.md            # ⑦ sdd-check
```

**文档级：**

```
BZ-00001 ──sourced-from── EN-CORE-001 ──sourced-from── design.md
                                                        └─owned-by─ build-plan / delivery-notes / audit-report
```

`sourced-from` 只用于真派生链；Story 内部制品用 `owned-by`。

**条目级：**

```
FR-001 ──covers── ENQ-001 ──covers── [AC-001] ──verifies── Task 2.1 ── TestStart_CreatesRunningMemo
```

## 6. 只读对照各 Skill（不重跑时）

| Skill | 打开什么 |
|-------|----------|
| `sdd-init` | `project.md`、`non-negotiables.md`、`acceptance-gates.md`（门槛数字只此一处） |
| `sdd-biz` | `biz-req/BZ-00001/`，注意 FR/NFR/SC 与「待澄清项」为空 |
| `sdd-score` | 用 rubric 重打 BZ-00001，核对 92% |
| `sdd-derive` | 对比 BR↔ER：ENQ + Gherkin + 覆盖自检 |
| `sdd-slice` | `design.md` 决策的不可协商条款核对 + AC 映射表 |
| `sdd-build` | `build-plan.md`↔测试；`delivery-notes.md` 的 D-1 为何是 SPEC-SPLIT |
| `sdd-audit` | `audit-report.md` 六维度与严重度门禁 |
| `sdd-check` | 跑脚本 + 读 `integrity-report.md` 覆盖矩阵 |
| `sdd-revise` | 样例尚无变更提案；见 §8 练习 A |

## 7. 关键学习点

1. **规格先行**：`design.md` 决策「零依赖」否决了 CLI 框架；代码无第三方 import。C-1 让违规在评审时是 Critical。
2. **TDD 痕迹**：`build-plan.md` 每个 Task 的 Red 对应真实测试函数，并用 `verifies` 绑 AC。
3. **SPEC-SPLIT 实例**：空 `status` 是否打表头改变了用户可见输出 → 不是 LOCAL；以 ER 为准修 `design.md`，并回补负向断言。
4. **收敛循环**：AC-006 仅有正向断言时不够；补「不含表头」后才发现表头打印顺序 bug。
5. **确定性输出**：List 排序同时出现在 design / 实现 / 测试 / audit——一处权威，其余派生。

## 8. 下一步练习

### 练习 A：新增 `rm <name>`（走完整变更链路）

| 步 | 提示词 | Skill |
|----|--------|-------|
| 1 | `Run sdd-revise`（说明：给已 done 的 EN-CORE-001 增加 `rm <name>`，删除备忘记录） | `sdd-revise` |
| 2 | 批准提案后：`Run sdd-slice`（关联 EN-CORE-001，AC 映射引用 delta 新编号） | `sdd-slice` |
| 3 | `Run sdd-build for <新 story-id>` | `sdd-build` |
| 4 | `Run sdd-audit for <story-id>`（注意 C-4 覆盖率只升不降） | `sdd-audit` |
| 5 | 归档合并后：`Run sdd-check` | `sdd-check` |
| 6 | `go test ./...` 与 `go build -o memobox ./cmd/memobox` | — |

### 练习 B：故意断链

把 `design.md` 某 AC 改成不存在的编号，跑 `validate-specs.py`，观察 `AC_ORPHAN`，再改回。
