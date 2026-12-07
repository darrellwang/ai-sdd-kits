# 2026-12 全量复核与修复计划

> 本文是一次维护记录（中文），不属于用户文档的阅读顺序。
> 输入：另一个大模型对本仓库的分析（下称"原分析"）。本文对其逐条复核、补充遗漏、给出修复方案，并记录每条的处理结果。

## 0. 方法与证据等级

每条结论都标注证据等级：

| 等级 | 含义 |
|------|------|
| **实跑** | 在本机写最小复现并运行，观察到所述现象（Python 3.8.20 / 3.9.25 / 3.12.3，Go 1.22.2） |
| **读码** | 逐行阅读源码确认，未写复现（通常因为结论是纯静态的，如文档自相矛盾） |
| **勘误** | 原分析的结论不成立或已过时 |

基线（修复前）：

| 检查 | 结果 |
|------|------|
| `python3 scripts/test_install.py`（3.12） | 19 OK |
| `python3 scripts/test_install.py`（**3.8**） | **15 errors**（`write_text() got an unexpected keyword argument 'newline'`） |
| `python3 skills/sdd-check/scripts/test_validate_specs.py` | 27 OK |
| `validate-specs.py samples/memo-box/specs` | 0 error / 0 warning |
| `check-doc-pairs.py` | 10 对一致 |
| `go vet` / `gofmt -l` / `go test -cover` | 通过；26 个测试；internal/memo 82.9%，cmd/memobox 83.3% |

结论与原分析一致：**自检全绿，但有一批本该拦截错误的检查自身拦不住错误**。下面的清单按"会造成不可逆损伤 → 让门禁失效 → 设计矛盾 → 示例失真 → 文档门面"排序。

## 1. 对原分析的勘误与补充

### 1.1 勘误（不要照抄进修复）

| # | 原分析说法 | 复核结果 |
|---|-----------|----------|
| K-1 | 空 `sourced-from` 会让 `DOC_NO_UPSTREAM` 静默 | **该 Finding 码不存在**（全仓 grep 零命中）。真实被静默的是 `FM_FIELD_MISSING`、`LINK_BROKEN`、`COVERS_BROKEN`、`FR_UNCOVERED` |
| K-2 | `sdd-init/SKILL.md:103` 写着"校验器要求所有产物先 `status: draft`"；`:147` 说 registry"列定义在它自己的模板里" | **两句引文均不存在**。`:103` 是 `### Step 7: Code style guides`。真实缺口是：`slice-registry.md` 只出现在目录树里，没有模板，而校验器把它列为受控 `artifact-kind`，缺 frontmatter 就报 `FM_MISSING` |
| K-3 | README 与使用指南的插件命令"两套语法互相矛盾" | 不矛盾：使用指南明确把两步式标成旧版写法。真正过时的是 `sdd-frameworks-comparison.md` 的"要推送到 GitHub 后才能安装""1 个提交、0 star"——仓库已公开推送（`gh repo view` 显示 PUBLIC） |
| K-4 | `sdd-score` 越权写 `in-review` | 对 BR 不成立（状态表把 BR 的该迁移判给 `sdd-score`）。冲突只存在于 ER（表里写"用户发起"）以及 `sdd-heal` 自己也写 `in-review` |
| K-5 | AC-004"状态文件为空"是实现 bug | 是**前置条件措辞歧义**：按"文件不存在"读，实现与测试都对；按"0 字节"读，实现报 parse 错误 |
| K-6 | `null` 状态文件让"所有命令崩栈" | 只有写路径（`start`/`stop`）panic（**实跑**确认）；`status` 不崩，但会把损坏文件静默显示成 `inbox empty`——这也是缺陷，只是不是崩溃 |
| K-7 | audit-report 的 `commit-range` 是假 SHA | `a1b2c3d..c2d3e4f` 恰好是合法十六进制；非法的是 `build-plan.md` 里的 `e4f5g6h`、`i7j8k9l`、`m0n1o2p`…，且 `c2d3e4f` 被 Phase 3 检查点和 Task 3.2 共用 |
| K-8 | Python 版本"约 3.10，未拿到权威条目" | **实跑**确认：3.9 的 `Path.write_text` 签名无 `newline`；3.8 下 `test_install.py` 15 个用例报错 |

### 1.2 原分析遗漏、本次新发现

| # | 发现 | 证据 |
|---|------|------|
| N-1 | `delivery-notes-template.md` 和 `audit-report-template.md` 的默认 `status` 是 **`done`**：`sdd-build` 按模板写交付总结时，审计还没开始就写了 done | 读码 |
| N-2 | `check-doc-pairs.py` 用**绝对路径**判断"是否在隐藏目录里"：仓库只要位于任何以 `.` 开头的目录下（如 `~/.dotfiles/...`、安装后的 `.cursor/skills/...`），所有文件都被跳过，0 对，恒绿 | 实跑 |
| N-3 | `Store.Save` 写临时文件后不 `fsync` 就 `rename`：在 ext4 等延迟分配的文件系统上断电，可能留下 0 字节的目标文件，C-3"原子写入"的承诺打折 | 读码 |
| N-4 | ER 在 `done` 状态下于 2026-11-04 被**原地修改**，其中"`stop`/`status` 也去除首尾空白"是行为变更——这违反了 STANDING 硬规则 1（ready/done 规格的行为变更必须走 `sdd-revise`），原分析只指出了下游没跟上 | 读码 |
| N-5 | 安装器只在 `--ide cursor` 时清理旧 `.mdc`；但只要写了 `AGENTS.md`，仓库里残留的旧 `.mdc` 就会让 Cursor 用户加载两遍规则，与选了哪个 IDE 无关 | 读码 |
| N-6 | （修复过程中发现）`skills/sdd-init/README.md` 风格指南表的 Go 一行被写成 `Pass`，是 sdd-score 判定改名时的误替换 | 读码 |

## 2. 问题清单与修复方案

严重度：**P0** 会造成用户数据损失或让核心门禁失效；**P1** 承诺与实现不符、会误导使用者；**P2** 一致性与可维护性；**P3** 措辞。

### A. 安装器 `scripts/install.py`

| ID | 级别 | 问题 | 证据 | 修复方案 |
|----|------|------|------|----------|
| A1 | P0 | 受管块标记顺序颠倒、只剩一个、或出现在代码围栏里时，`rest.split(END, 1)[1]` 抛 `IndexError`。此时 12 个技能已替换完、`AGENTS.md` 没写——半安装 | 实跑：END 在 BEGIN 之前 → traceback，技能目录已有 12 个 | 标记按**整行**识别并跳过代码围栏；恰好一个 BEGIN 行、其后恰好一个 END 行才原地替换，其余情况报错。**先规划、后执行**：所有规则文件的新内容先算好，任何一步无法安全进行就以退出码 1 结束，且不写任何文件 |
| A2 | P0 | `legacy_copy_span` 在**全文**找结束标记并取 `max()`：用户规则里只要出现某个结束句（如 STANDING 末句），旧副本与该句之间的用户内容被静默删除，还报告"converted" | 实跑：用户段落"IMPORTANT USER RULE"被删 | 结束标记必须**整行**匹配，并取**第一个**出现位置（失败方向从"删多了"变成"删少了"，后者肉眼可见、可补救）；转换前把原文件备份为 `AGENTS.md.bak` |
| A3 | P0 | 先 `rmtree(ignore_errors=True)` 再 `copytree`：目标是符号链接或普通文件时 `rmtree` 失败被吞，`copytree` 抛 `FileExistsError`，前面的技能已替换、后面的没装 | 实跑：只剩 8 个技能 | 预检：任何目标技能路径是符号链接或非目录，报错退出 1、什么都不写。替换改为"复制到同目录暂存 → 旧目录改名 → 新目录就位 → 删除旧目录"，删除时对只读文件先改权限再重试 |
| A4 | P1 | 只清理 `sdd-agent-kit.mdc`，不清理 `sdd-agent-kit_cn.mdc`；且只在 `--ide cursor` 时清理（N-5） | 读码 | 只要写了 `AGENTS.md`，两个旧 `.mdc` 都删除 |
| A5 | P1 | 文档声明 Python 3.8+，代码用了 3.10 才有的 `Path.write_text(newline=)` | 实跑（K-8） | 改用 `open(..., newline="\n")`；CI 在 3.8 上跑测试 |
| A6 | P2 | STANDING 全文（含"## Install"小节）被注入业务仓库的 `AGENTS.md`，于是业务仓库的 `AGENTS.md` 里写着"Cursor 不用 AGENTS.md 时改装 `.mdc`"——自相矛盾，且安装器下次运行会删掉那个 `.mdc` | 读码 | 注入时剥离 Install 小节；STANDING 的 `.mdc` 一行改为"仅限手动安装、不跑安装器的仓库；`install.py` 会删除它" |
| A7 | P3 | docstring 只声明退出码 0/2 | 读码 | 补上 1 = 无法安全进行，未写任何文件 |

### B. 校验脚本 `validate-specs.py` / `check-doc-pairs.py`

| ID | 级别 | 问题 | 证据 | 修复方案 |
|----|------|------|------|----------|
| B1 | P0 | 必备字段写成 `sourced-from:`（留空）被解析成 `[]`，`== ""` 判不出缺失；关系检查只认 `str`，覆盖检查因父文档为空整体跳过 → CI 变绿 | 实跑：ER 指向不存在的 `FR-009` 也不报 | 空列表视为缺失（`FM_FIELD_MISSING`）；`sourced-from` / `owned-by` 写成非空列表报 `FM_FIELD_INVALID`（只支持单个上游） |
| B2 | P0 | `depends-on: Task 1`（漏了小数）解析不出 id，被当成"无依赖"，有依赖的 Task 进入同一波并行 | 实跑：`wave 1: Task 1.1, Task 1.2（可并行）`，exit 0 | 逐项解析；任何一项不是 `Task N.M` / `N.M` 就报 `DEPENDS_UNPARSED`（error），且该 Task 退回默认的保守等待 |
| B3 | P2 | `depends-on` 行必须以 `-` 开头，`* **depends-on**:` 或行首直接写的被整行忽略 | 读码 | 接受 `-` / `*` / `+` 列表项或行首 `depends-on` |
| B4 | P1 | `--waves` 解析不到任何 Task（如 `#### Task 1.1`、`### 任务 1.1`）时只打印文件名、exit 0 | 实跑 | `--waves` 零 Task 报 `NO_TASKS`、exit 1；树检查中计划零 Task 报 `PLAN_NO_TASKS`（warning）。标题接受 `###`/`####` 与 `Task`/`任务`，Phase 接受 `Phase`/`阶段` |
| B5 | P2 | 重复 Task id 后者静默覆盖前者 | 读码 | 报 `TASK_DUPLICATE`（error） |
| B6 | P1 | 英文标题别名大小写敏感（只有 Scope 特判了 `(?i)`），`## Acceptance Criteria` 报 `SECTION_MISSING`；标题收集不排除代码围栏 | 实跑：Title Case 的 ER 报 4 个 error | 英文别名忽略大小写；收集标题时跳过围栏内的行 |
| B7 | P1 | `sdd-revise` 死锁：Phase 2 的 story 在 AC 映射表里引用 delta 新增的 AC，归档合并前该 AC 不在父 ER 里 → `AC_ORPHAN`（error）；而 `sdd-check` 要求先清零 error、`sdd-revise` 要求 story done 才归档 | 读码 | 未归档、状态不是 done/cancelled 的 `change-delta` 中，`target` 指向父 ER 的 `[AC-NNN]` 视为"待合并"，降级为 `AC_PENDING_DELTA`（info） |
| B8 | P2 | 状态一致性只在"父为 draft 且子 ≥ ready"时告警；`owned-by` 的 plan/summary/audit 不参与 | 读码 | 子为 ready/done 而父低于 ready 即告警；`owned-by` 制品纳入"子比父成熟"与"父已 cancelled"两项检查（不参与 `STATUS_PROMOTABLE`） |
| B9 | P2 | audit-report 的 `commit-range` 只检查存在、不检查格式 | 读码 | 不符合 `<hex7-40>..<hex7-40>` 报 `COMMIT_RANGE_FORMAT`（warning） |
| B10 | P1 | `check-doc-pairs.py`：0 对、孤立的 `_cn`（缺英文原件）、路径不存在都 exit 0；用绝对路径判断隐藏目录（N-2）；安装后默认根 `parents[3]` 指向 `<repo>/.cursor`；没有任何测试 | 实跑 | 默认根改为当前目录；隐藏目录按相对路径判断；0 对或孤立 `_cn` → exit 1；路径不存在 → exit 2；新增 `test_check_doc_pairs.py` |
| B11 | P1 | 测试空洞：`check_item_coverage` 的 `COVERS_BROKEN` / `FR_UNCOVERED` / `AC_COVERS_BROKEN` / `ENQ_NO_AC` / `AC_ORPHAN` / `VERIFIES_BROKEN` / `PLAN_NO_VERIFIES`，以及 `LINK_BROKEN` / `LINK_WRONG_LAYER` / `STATUS_PROMOTABLE`、frontmatter 负面用例均无测试 | 读码 | 为每个 Finding 补至少一个能失败的用例，并加一条"完整链路零 Finding"的正向用例 |

### C. 技能状态机与技能文本

| ID | 级别 | 问题 | 证据 | 修复方案 |
|----|------|------|------|----------|
| C1 | P0 | story 的 `done` 有两个写入者：状态表判给 `sdd-audit` APPROVE，`sdd-build` 收尾步骤却 `[auto]` 把 registry 写成 done（发生在审计之前）。审计门禁形同虚设 | 读码：`sdd-init` 状态表 / `sdd-build` "After implementation" 第 5 步 / `sdd-audit` Re-review | `sdd-build` 开工时把 `design.md` 与 registry 行置 `in-review`（状态表本就判给它），收尾只提示运行 `sdd-audit`；`sdd-audit` 在无未关闭 Critical/High 的批准结论下，把 `design.md`、registry 行以及同目录 plan/summary/report 一起置 `done` |
| C2 | P0 | N-1：交付总结与审计报告模板默认 `status: done` | 读码 | 两个模板改为 `in-review`，由 C1 的 `sdd-audit` 统一推进 |
| C3 | P1 | `draft → in-review`：ER 行写"用户在 `sdd-derive` 后发起"，但 `sdd-score` 对 ER 打分 ≥90% 也会写；`sdd-heal` 也写 | 读码 | BR 与 ER 统一由 `sdd-score` ≥ 90% 写（与 `acceptance-gates` 的"BR/ER 质量分 ≥ 90%"一致）；`sdd-heal` 改为"复评由 `sdd-score` 推进状态，本技能不写 status" |
| C4 | P1 | B7 的技能侧：`sdd-revise` 没说明窗口期校验如何表现 | 读码 | Phase 2 说明 `AC_PENDING_DELTA` 是预期的 info，归档后消失 |
| C5 | P1 | 校验脚本调用路径三种写法互斥：`sdd-check` 写 `scripts/validate-specs.py specs/`（脚本相对技能目录、`specs/` 相对项目根），`sdd-build` / `sdd-slice` 写 `../sdd-check/...` | 读码 | 统一为"在项目根运行 `python3 <skills>/sdd-check/scripts/validate-specs.py ...`，`<skills>` 是技能安装目录（`.cursor/skills` 等）" |
| C6 | P1 | K-2：`slice-registry.md` 无模板，新项目建骨架后 `sdd-check` 第一步就报 `FM_MISSING` | 读码 | 新增 `skills/sdd-init/templates/slice-registry-template.md`，`sdd-init` Step 8 引用它 |
| C7 | P2 | `sdd-init` 技术栈选项有 Rust，但 Step 7 复制表没有 Rust 行，也没有 `rust.md`；而 `sdd-audit` 把违反风格指南判为 High | 读码 | 新增 `code-style-guide/rust.md`，复制表加 Rust 行 |
| C8 | P2 | `sdd-score` 判定标签四处不一致：description 写 Pass/Fix/Rewrite，正文 Go/Revise/Rewrite，`skill.yaml` Go/Revise/Major-Revise，rubric 与 README 是 Pass/Revise/Rewrite | 读码 | 统一为 **Pass / Revise / Rewrite** |
| C9 | P3 | `skills/sdd-heal/README.md` 写"由 `sdd-heal` 更名而来"（新名 = 旧名，旧名在全局替换中丢失，git 历史也无法还原） | 读码 | 改为不点名的描述 |

### D. Go 示例代码 `samples/memo-box`

| ID | 级别 | 问题 | 证据 | 修复方案 |
|----|------|------|------|----------|
| D1 | P0 | 状态文件内容为 `null` 时 `json.Unmarshal` 把 map 置 nil 且不报错，`start`/`stop` 写 nil map → panic；`status` 把它显示成 `inbox empty`（K-6）。违反 FR-004"文件损坏时给出可读错误而非崩溃" | 实跑：`panic: assignment to entry in nil map` | `Load` 解码后若 map 为 nil，返回含文件路径的 parse 错误 |
| D2 | P1 | C-3 的守护测试 `TestSave_AtomicNoTempLeft` 只断言 `.tmp` 不存在：把 `Save` 换成非原子的 `os.WriteFile(path)` 照样通过——违反 `acceptance-gates.md`"不允许永远不会失败的断言" | 读码 | `Store` 增加未导出的 `rename` 注入点；新测试让 rename 失败，断言原文件内容不变、目录里没有残留临时文件。非原子实现必然让它失败 |
| D3 | P1 | 固定临时名 `path + ".tmp"`：两个进程同时写同一个临时文件再 rename，可能 rename 出交错内容（真损坏，而规格只承认"可能丢更新"）；且无 fsync（N-3） | 读码 | `os.CreateTemp` 在同目录生成唯一临时名；写完 `Sync` 再关闭；权限按 NFR-002 设为 0644；任何失败都删除临时文件。并发写的剩余风险只剩"后写覆盖先写"，与规格一致 |
| D4 | P1 | 子命令缺参返回 1，违反 ER 第 3 节"用法错误退出码 2，适用于全部子命令"；`TestRun_MissingNameArg` 把 1 固化为期望 | 实跑：`memobox start` → exit 1 | 引入 `usageError`，`run` 对它返回 2；修正测试，并给 `stop` 缺参、`status` 多参补用例 |
| D5 | P2 | K-5：AC-004 前置"状态文件为空"歧义；0 字节文件按损坏处理但无测试 | 实跑 | 澄清 AC-004 前置为"状态文件不存在（尚无任何 memo）"（澄清、不改行为，属 `sdd-heal` 范畴）；0 字节文件维持"可读 parse 错误"并补 CLI 用例——静默当作空收件箱会掩盖数据丢失 |
| D6 | P2 | 关键断言缺失：AC-002"StartedAt 不变"、AC-001/003"状态文件中记录"、AC-007"stderr 含路径 + exit 1"都只测了一半 | 读码 | 补测试：重复 start 前推进时钟再断言 StartedAt 未变；从新 Store 读回断言落盘；CLI 级损坏文件 / `null` / 0 字节断言 exit 1 与 stderr 含路径 |

### E. 示例规格链

| ID | 级别 | 问题 | 证据 | 修复方案 |
|----|------|------|------|----------|
| E1 | P1 | `build-plan.md` 的 SHA 非十六进制、且 `c2d3e4f` 被两个提交共用（K-7） | 读码 | 改为合法且唯一的十六进制，并在文首注明这些是示意值（样例没有保留独立的 git 历史）；本次修复的提交引用本仓库的真实 SHA |
| E2 | P1 | N-4：ER 2026-11-04 在 done 状态下原地做了行为变更，下游 design / plan / audit / integrity 仍停在 2026-07-25 | 读码 | 不改写历史；在 ER 修订记录与 integrity-report 里如实登记这次违规，并以本次复评（audit-report re-review）和重跑的 integrity-report 补上缺失的审计 |
| E3 | P2 | integrity-report："扫描文档数 11"（实际 15）、"追溯覆盖率 100%"只统计 FR/ENQ/AC，NFR 与 SC-001~003 无下游认领却未说明 | 读码 | 以实测数据重写，明确覆盖口径，把 NFR/SC 的认领情况列为已知缺口 |
| E4 | P2 | 术语：`project-guidelines.md` 规定工程规格里一律称 memo，ER 与 story 文档标题仍写"任务" | 读码 | ER 与 story 文档中的"任务"改为 memo（BR 是业务叙述，保留） |
| E5 | P2 | D1–D6 修复后，交付总结、审计报告中的测试数与覆盖率需要更新 | — | 按 `sdd-build` 快速通道在 `delivery-notes.md` 第 4 节登记修复行（含 `unchanged:` 列表），第 6 节登记规格缺口；audit-report 以复评形式更新 |

### F. 文档与门面

| ID | 级别 | 问题 | 证据 | 修复方案 |
|----|------|------|------|----------|
| F1 | P1 | 中文 `sdd-agent-kit_cn.mdc` 缺少英文版末尾"代替 `AGENTS.md`，不要两者都装"的警告 | 读码 | 补齐 |
| F2 | P2 | `SPLIT mode` 不存在（`sdd-derive` 只有 ASK / PLAN / WRITE），出现在 `sample-walkthrough(.md/_cn.md)` 与中文使用指南 | 读码 | 改为 PLAN 模式 |
| F3 | P2 | 中文使用指南仍用改名前的 `summary`，违反"偏差账本只有一个家" | 读码 | 改为 `delivery-notes.md` |
| F4 | P2 | `sdd-frameworks-comparison.md` 过时（K-3） | `gh repo view` | 去掉易变的提交数 / star 数，更新"可安装"的事实 |
| F5 | P2 | README / docs 索引写"Docs are English by default"，但 12 个技能 README、`description`、校验器输出都是中文 | 读码 | 把声明改成准确范围；全量翻译列为延后项 |
| F6 | P2 | 版本号四处不一致：`plugin.json` 1.0.0、overview "Version 1.0"、使用指南 "kit v2"、各 `skill.yaml` 各自为政 | 读码 | 定义"套件版本"只有一处来源：`plugin.json`。升为 2.1.0（本次修复），overview 与使用指南引用同一版本；各 `skill.yaml` 是技能自身版本，保持独立并在 CHANGELOG 说明；新增 `CHANGELOG.md` |
| F7 | P1 | README 教的自检命令没有任何自动执行点 | 读码 | 新增 GitHub Actions：Python 3.8 与 3.12 跑两个测试文件、校验样例规格、`check-doc-pairs`；Go 跑 `gofmt` / `vet` / `test` |

## 3. 不修或延后的项

| 项 | 理由 |
|----|------|
| WSL 路径下 git 的 `dubious ownership` | 贡献者本机环境问题，不是仓库缺陷 |
| 本地残留的 `memobox` 二进制与 `memos.json` | 已被 `.gitignore` 忽略，不在版本库里 |
| 技能 README、校验器消息、overview 英文版内容的全量双语化 | 工作量大且不影响正确性；本次只把"英文优先"的声明改准确（F5） |
| 多进程并发写的文件锁 | BR 明确列为 Out of Scope 并附重评条件；D3 已消除"交错内容"这一真损坏路径，剩余风险与规格声明一致 |
| `/plugin install ... --marketplace` 语法是否被 Claude Code 支持 | 无法在本环境验证，文档已同时给出旧版两步式写法 |
| CONTRIBUTING / SECURITY | 非缺陷；本次只补 CHANGELOG |

## 4. 修复顺序与提交计划

每组一个提交，先补能失败的测试，再修实现。

1. 安装器：A1–A7（`scripts/install.py`、`scripts/test_install.py`、STANDING 两份）
2. 校验器：B1–B9、B11（`validate-specs.py`、`test_validate_specs.py`）
3. 双语检查：B10（`check-doc-pairs.py`、新增测试）
4. 技能状态机与文本：C1–C9
5. Go 示例代码：D1–D6
6. 示例规格链：E1–E5（引用第 5 步的真实提交 SHA）
7. 文档门面与版本：F1–F6
8. CI：F7

## 5. 验证命令

```bash
python3 scripts/test_install.py
python3 skills/sdd-check/scripts/test_validate_specs.py
python3 skills/sdd-check/scripts/test_check_doc_pairs.py
python3 skills/sdd-check/scripts/validate-specs.py samples/memo-box/specs
python3 skills/sdd-check/scripts/check-doc-pairs.py
python3 skills/sdd-check/scripts/validate-specs.py --waves samples/memo-box/specs/stories/EN-CORE-001-memo-lifecycle/build-plan.md
(cd samples/memo-box && gofmt -l . && go vet ./... && go test -count=1 -cover ./...)
# 兼容性：同样的两个 Python 测试文件在 Python 3.8 上运行
```

## 6. 处理结果

全部 P0 / P1 / P2 项已按第 4 节分组修复，每组一个提交；第 3 节所列项未处理。

| 组 | 覆盖项 | 提交 | 验证 |
|----|--------|------|------|
| 1 安装器 | A1–A7、N-5 | `404929e` | `test_install.py` 19 → 32 个测试；新测试在修复前代码上失败 |
| 2 校验器 | B1–B9、B11 | `e9e2e69` | `test_validate_specs.py` 27 → 67 个测试；对修复前校验器 18 failures + 4 errors |
| 3 双语检查 | B10、N-2 | `6b69046` | 新增 `test_check_doc_pairs.py` 8 个测试；对修复前脚本 5 failures |
| 4 技能文本 | C1–C9、N-1、N-6 | `1d919d1` | 状态转移表与各技能正文逐条一致；样例校验 0 error |
| 5 Go 代码 | D1–D6、N-3 | `aa704c5` | 26 → 36 个测试（含子测试 56）；internal/memo 82.9% → 86.8%（store.go 86.5%），cmd/memobox 83.3% → 91.8%；新 CLI 测试在修复前代码上失败（含 nil map panic） |
| 6 样例规格 | E1–E5、N-4 | `a6750c2` | `validate-specs.py samples/memo-box/specs` 0 error / 0 warning；`--waves` 正常 |
| 7 文档 | F1–F6 | `0a799f1` | `check-doc-pairs.py` 10 对一致 |
| 8 CI | F7 | `ce9387c` | 本地按 workflow 同样的命令在 Python 3.8.20 / 3.12.3 与 Go 1.22 上全部通过 |

执行中的补充：

- **N-6（新发现）**：`skills/sdd-init/README.md` 的风格指南表把 Go 一行写成了 `Pass`，是早先把 sdd-score 的 `Go` 判定改名为 `Pass` 时误伤的。已在第 4 组修正，并补了 Rust 一行。
- **D4 的流程判断**：快速通道规定"改坏一个通过的测试"要转 `sdd-revise`。`TestRun_MissingNameArg` 把与 ER 第 3 节矛盾的退出码 1 固化成了期望，而 ER 明文规定 2，不需要做行为决策，所以仍按 bug 修复处理；`delivery-notes.md` 第 4 节写明了理由，复评 r2 把它列为 M-1 供评审确认。
- **复评而非改写**：首轮评审报告保留为 `audit-report-2026-07-25.md`，新的 `audit-report.md` 是复评 r2（`re-review-of` 指向首轮）。首份 integrity-report 由重跑结果替换，旧版见 git 历史。
- **新的规格缺口**（已记入样例 `delivery-notes.md` 第 6 节，留给 `sdd-revise`）：AC-007 未定义"损坏"的范围；C-3 未要求临时文件唯一与 fsync；BR NFR-003 与 SC-001~003 没有工程侧认领，且 ER 的 NFR-003 与 BR 的 NFR-003 同号不同义。
