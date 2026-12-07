#!/usr/bin/env python3
"""确定性校验 specs/ 目录的结构合法性与追溯链完整性。

只做机器可判定的检查，不做语义判断。零外部依赖（仅标准库）。

用法：
    python3 validate-specs.py [specs 目录] [--warn-only] [--json]
    python3 validate-specs.py --waves <build-plan.md> [--json]
        按依赖（[P] 标记与 depends-on）输出各 Phase 的执行波次，同一波内的 Task 可并行。

退出码：
    0  通过（或 --warn-only）
    1  存在 error（--waves：依赖有误）
    2  用法错误
"""

from __future__ import annotations

import json
import os
import re
import sys
from dataclasses import dataclass, field

STATUSES = ["draft", "in-review", "ready", "done", "cancelled"]
STATUS_RANK = {"draft": 0, "in-review": 1, "ready": 2, "done": 3, "cancelled": -1}

DOC_TYPES = {
    "project",
    "project-guidelines",
    "non-negotiables",
    "tech-stack",
    "acceptance-gates",
    "slice-registry",
    "code-style-guide",
    "business-requirement",
    "engineering-requirement",
    "story-design",
    "implementation-plan",
    "implementation-summary",
    "audit-report",
    "runtime-env",
    "change-proposal",
    "change-delta",
    "integrity-report",
}

# artifact-kind -> (必备 frontmatter 键, 必备正文小节关键词)
REQUIRED_FIELDS = {
    "business-requirement": ["id", "artifact-kind", "status", "created", "updated"],
    "engineering-requirement": ["id", "artifact-kind", "status", "created", "updated", "sourced-from"],
    "story-design": ["id", "artifact-kind", "slice-kind", "status", "created", "updated", "sourced-from"],
    "implementation-plan": ["id", "artifact-kind", "status", "created", "owned-by"],
    "implementation-summary": ["id", "artifact-kind", "status", "created", "owned-by"],
    "audit-report": ["id", "artifact-kind", "status", "created", "owned-by", "commit-range"],
    "runtime-env": ["id", "artifact-kind", "status", "created", "owned-by"],
    "change-proposal": ["id", "artifact-kind", "status", "created", "affects"],
    "change-delta": ["id", "artifact-kind", "status", "created", "target"],
}

# Relation fields that name exactly one upstream document.
SINGLE_ID_FIELDS = ("sourced-from", "owned-by", "target")

# Each entry is one required section. Any alias (Chinese or English) satisfies it.
REQUIRED_SECTIONS = {
    "business-requirement": [
        ("问题陈述", "Problem statement"),
        ("范围", "Scope"),
        ("功能需求", "Functional requirements"),
        ("非功能需求", "Non-functional requirements"),
    ],
    "engineering-requirement": [
        ("工程目标", "Engineering goal"),
        ("功能规格", "Functional specification"),
        ("验收标准", "Acceptance criteria"),
        ("覆盖自检", "Coverage check"),
    ],
    "story-design": [
        ("代码触点分析", "Code touchpoint analysis"),
        ("设计决策", "Design decisions"),
        ("验收标准", "Acceptance criteria"),
    ],
    "implementation-plan": [
        ("完成定义", "Definition of done"),
    ],
    "implementation-summary": [
        ("偏差记录", "Drift record"),
        ("收敛检查", "Convergence check"),
    ],
    "audit-report": [
        ("总体结论", "Overall verdict"),
        ("处理记录", "Resolution log"),
    ],
    "change-proposal": [
        ("变更理由", "Reason for change"),
        ("影响面", "Impact"),
        ("Delta",),
    ],
}

STORY_CHILD_TYPES = {
    "implementation-plan",
    "implementation-summary",
    "audit-report",
    "runtime-env",
}

ID_PATTERNS = {
    "business-requirement": re.compile(r"^BZ-\d{5}$"),
    "engineering-requirement": re.compile(r"^EN-[A-Z]+-\d{3}$"),
}

PLACEHOLDER_LITERALS = ["TODO", "TBD", "<YYYY-MM-DD>", "<NNN", "<占位符>"]
# 风格指南会把 TODO 与 <函数> 当作讲解对象，不是留白。
PLACEHOLDER_EXEMPT_TYPES = {"code-style-guide"}
CJK_ANGLE = re.compile(r"<[^<>\n]*[\u4e00-\u9fff][^<>\n]*>")
TABLE_ROW = re.compile(r"^\s*\|(.+)\|\s*$")
AC_TAG = re.compile(r"\[(AC-\d+)\]")
COVERS_INLINE = re.compile(r"covers[:：]\s*([A-Za-z]+-\d+)")
VERIFIES_INLINE = re.compile(r"verifies\*{0,2}[:：]\s*([A-Za-z0-9,\s-]+)")
ITEM_ID = re.compile(r"^(FR|NFR|SC|ENQ|AC)-\d+$")
PHASE_HEAD = re.compile(r"^##\s+(?:Phase|阶段)\s*(\d+)", re.IGNORECASE)
TASK_HEAD = re.compile(r"^#{3,4}\s+(?:Task|任务)\s*(\d+\.\d+)(.*)$", re.IGNORECASE)
TASK_LIKE_HEAD = re.compile(r"^#{2,6}\s+(?:Task|任务)(?![A-Za-z])", re.IGNORECASE)
DEPENDS_LINE = re.compile(r"^(?:[-*+]\s+)?\*{0,2}depends-on\*{0,2}\s*[:：]\s*(.*)$", re.IGNORECASE)
DEPENDS_ITEM = re.compile(r"^(?:Task|任务)?\s*(\d+\.\d+)$", re.IGNORECASE)
DEPENDS_SPLIT = re.compile(r"\s*(?:[,，、;；]|\band\b)\s*", re.IGNORECASE)
DEPENDS_NOTE = re.compile(r"[（(][^）)]*[）)]")
NO_DEPS = {"none", "无", "-", ""}
COMMIT_RANGE = re.compile(r"^[0-9a-f]{7,40}\.\.[0-9a-f]{7,40}$", re.IGNORECASE)


@dataclass
class Finding:
    level: str  # error | warning | info
    code: str
    path: str
    message: str

    def render(self) -> str:
        return f"[{self.level.upper():7}] {self.code:22} {self.path}\n{' ' * 32}{self.message}"


@dataclass
class Doc:
    path: str
    rel: str
    meta: dict
    body: str
    defines: dict = field(default_factory=dict)   # kind -> set(id)
    covers: dict = field(default_factory=dict)    # child id -> parent item id
    refs: dict = field(default_factory=dict)      # kind -> set(id)
    fm_warnings: list = field(default_factory=list)

    @property
    def doc_id(self) -> str:
        return str(self.meta.get("id", ""))

    @property
    def doc_type(self) -> str:
        return str(self.meta.get("artifact-kind", ""))


def parse_frontmatter(text: str) -> tuple[dict, str, list[str]]:
    """极简 YAML frontmatter 解析。

    支持：`key: value` 标量（可加一层单引号或双引号）、`key:` 后接 `- item` 列表。
    不支持：行内列表、嵌套映射、`|` / `>` 多行块。遇到这些时记一条 warning 并忽略该字段。
    """
    warnings: list[str] = []
    if not text.startswith("---"):
        return {}, text, warnings
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text, warnings
    raw = text[3:end].strip("\n")
    body = text[end + 4 :]
    meta: dict = {}
    current_list_key = None
    for lineno, line in enumerate(raw.split("\n"), start=1):
        if not line.strip() or line.strip().startswith("#"):
            continue
        if re.match(r"^\s+-\s+", line) and current_list_key:
            meta[current_list_key].append(line.strip()[2:].strip())
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)\s*:\s*(.*)$", line)
        if not m:
            warnings.append(f"L{lineno}: 无法解析的 frontmatter 行")
            current_list_key = None
            continue
        key, value = m.group(1), m.group(2).strip()
        if value == "":
            meta[key] = []
            current_list_key = key
            continue
        current_list_key = None
        if value[0] in "[{|>":
            warnings.append(
                f"L{lineno}: 字段 '{key}' 使用了不受支持的 YAML（行内列表、映射或多行块），该值被忽略"
            )
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        meta[key] = value
    return meta, body, warnings


def table_rows(body: str):
    for line in body.split("\n"):
        m = TABLE_ROW.match(line)
        if not m:
            continue
        cells = [c.strip() for c in m.group(1).split("|")]
        if all(set(c) <= set("-: ") for c in cells):
            continue
        yield cells


def collect_items(doc: Doc) -> None:
    dt = doc.doc_type
    defines: dict = {}
    covers: dict = {}
    refs: dict = {}

    def add(container: dict, kind: str, value: str) -> None:
        container.setdefault(kind, set()).add(value)

    if dt == "business-requirement":
        for cells in table_rows(doc.body):
            head = cells[0]
            if ITEM_ID.match(head):
                add(defines, head.split("-")[0], head)

    elif dt == "engineering-requirement":
        for cells in table_rows(doc.body):
            head = cells[0]
            if ITEM_ID.match(head) and head.startswith(("ENQ-", "NFR-")):
                add(defines, head.split("-")[0], head)
                if len(cells) > 1 and re.match(r"^(FR|NFR)-\d+$", cells[1]):
                    covers[head] = cells[1]
        for tag in AC_TAG.findall(doc.body):
            add(defines, "AC", tag)
        for line in doc.body.split("\n"):
            if line.strip().startswith("#"):
                m = COVERS_INLINE.search(line)
                if m:
                    add(refs, "ENQ", m.group(1))

    elif dt == "story-design":
        for cells in table_rows(doc.body):
            if re.match(r"^AC-\d+$", cells[0]):
                add(refs, "AC", cells[0])
        for tag in AC_TAG.findall(doc.body):
            add(defines, "AC", tag)

    elif dt == "implementation-plan":
        for m in VERIFIES_INLINE.finditer(doc.body):
            for token in re.findall(r"AC-\d+", m.group(1)):
                add(refs, "AC", token)

    elif dt == "change-delta":
        for tag in AC_TAG.findall(doc.body):
            add(defines, "AC", tag)

    doc.defines, doc.covers, doc.refs = defines, covers, refs


def load_docs(root: str) -> list[Doc]:
    docs: list[Doc] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d != "_archive"]
        for name in sorted(filenames):
            if not name.endswith(".md"):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
            meta, body, fm_warnings = parse_frontmatter(text)
            doc = Doc(
                path=path,
                rel=os.path.relpath(path, root),
                meta=meta,
                body=body,
                fm_warnings=fm_warnings,
            )
            collect_items(doc)
            docs.append(doc)
    return docs


def check_frontmatter(doc: Doc, out: list[Finding]) -> None:
    for message in doc.fm_warnings:
        out.append(Finding("warning", "FM_UNSUPPORTED", doc.rel, message))

    if not doc.meta:
        out.append(Finding("error", "FM_MISSING", doc.rel, "缺少 YAML frontmatter"))
        return

    dt = doc.doc_type
    if not dt:
        out.append(Finding("error", "FM_NO_DOCTYPE", doc.rel, "缺少 artifact-kind 字段"))
    elif dt not in DOC_TYPES:
        out.append(
            Finding("error", "FM_DOCTYPE_INVALID", doc.rel, f"artifact-kind '{dt}' 不在受控词表内")
        )

    if "type" in doc.meta:
        out.append(
            Finding(
                "error",
                "FM_LEGACY_TYPE",
                doc.rel,
                "使用了已废弃的 'type' 字段，应拆分为 artifact-kind 与 slice-kind",
            )
        )

    status = str(doc.meta.get("status", ""))
    if not status:
        out.append(Finding("error", "FM_NO_STATUS", doc.rel, "缺少 status 字段"))
    elif status not in STATUSES:
        out.append(
            Finding(
                "error",
                "FM_STATUS_INVALID",
                doc.rel,
                f"status '{status}' 越出五态词表 {STATUSES}",
            )
        )

    # `key:` with nothing after it parses as an empty list; that is as missing as no key at all.
    for key in REQUIRED_FIELDS.get(dt, []):
        if doc.meta.get(key) in (None, "", []):
            out.append(Finding("error", "FM_FIELD_MISSING", doc.rel, f"缺少必备字段 '{key}'（或值为空）"))

    for key in SINGLE_ID_FIELDS:
        if isinstance(doc.meta.get(key), list) and doc.meta[key]:
            out.append(
                Finding("error", "FM_FIELD_INVALID", doc.rel, f"字段 '{key}' 只能是单个 id，不能是列表")
            )

    if dt == "audit-report":
        commit_range = doc.meta.get("commit-range")
        if isinstance(commit_range, str) and commit_range and not COMMIT_RANGE.match(commit_range):
            out.append(
                Finding(
                    "warning",
                    "COMMIT_RANGE_FORMAT",
                    doc.rel,
                    f"commit-range '{commit_range}' 不是 <sha>..<sha>（7–40 位十六进制）",
                )
            )

    if dt == "business-requirement" and "sourced-from" in doc.meta:
        out.append(
            Finding(
                "error",
                "FM_BR_HAS_DERIVES",
                doc.rel,
                "BR 是追溯链根节点，不应有 sourced-from",
            )
        )

    if dt in STORY_CHILD_TYPES and "sourced-from" in doc.meta:
        out.append(
            Finding(
                "error",
                "FM_WRONG_RELATION",
                doc.rel,
                "Story 内部制品应使用 owned-by，而不是 sourced-from",
            )
        )

    pattern = ID_PATTERNS.get(dt)
    if pattern and doc.doc_id and not pattern.match(doc.doc_id):
        out.append(
            Finding("error", "ID_FORMAT", doc.rel, f"id '{doc.doc_id}' 不符合 {pattern.pattern}")
        )


def heading_has(headings: str, alias: str) -> bool:
    """True when a heading line contains this alias.

    Chinese aliases match by substring. English aliases match as whole words, ignoring case.
    A heading that is only "Out of Scope" does not satisfy "Scope".
    """
    for line in headings.split("\n"):
        if alias == "Scope":
            if re.search(r"(?i)(?<![A-Za-z])scope(?![A-Za-z])", line) and not re.search(
                r"(?i)out of\s+scope", line
            ):
                return True
            continue
        if any("\u4e00" <= ch <= "\u9fff" for ch in alias):
            if alias in line:
                return True
            continue
        if re.search(rf"(?i)(?<![A-Za-z]){re.escape(alias)}(?![A-Za-z])", line):
            return True
    return False


def outside_fences(body: str) -> list[str]:
    lines: list[str] = []
    fence = False
    for line in body.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
            continue
        if not fence:
            lines.append(line)
    return lines


def check_sections(doc: Doc, out: list[Finding]) -> None:
    headings = "\n".join(line for line in outside_fences(doc.body) if line.startswith("#"))
    for aliases in REQUIRED_SECTIONS.get(doc.doc_type, []):
        if any(heading_has(headings, alias) for alias in aliases):
            continue
        shown = " / ".join(aliases)
        out.append(
            Finding("error", "SECTION_MISSING", doc.rel, f"缺少必备小节：标题需包含 {shown} 之一")
        )


def check_placeholders(doc: Doc, out: list[Finding]) -> None:
    if doc.doc_type in PLACEHOLDER_EXEMPT_TYPES:
        return
    hits: list[str] = []
    for literal in PLACEHOLDER_LITERALS:
        if literal in doc.body:
            hits.append(literal)
    hits.extend(CJK_ANGLE.findall(doc.body)[:5])
    if hits:
        preview = ", ".join(dict.fromkeys(hits))[:160]
        out.append(Finding("warning", "PLACEHOLDER", doc.rel, f"疑似占位符残留：{preview}"))


def check_relations(docs: list[Doc], index: dict, out: list[Finding]) -> None:
    for doc in docs:
        dt = doc.doc_type

        parent_id = doc.meta.get("sourced-from")
        if isinstance(parent_id, str) and parent_id and parent_id != "TechDebt":
            parent = index.get(parent_id)
            if parent is None:
                out.append(
                    Finding(
                        "error",
                        "LINK_BROKEN",
                        doc.rel,
                        f"sourced-from '{parent_id}' 指向不存在的文档",
                    )
                )
            else:
                expected = {
                    "engineering-requirement": "business-requirement",
                    "story-design": "engineering-requirement",
                }.get(dt)
                if expected and parent.doc_type != expected:
                    out.append(
                        Finding(
                            "error",
                            "LINK_WRONG_LAYER",
                            doc.rel,
                            f"sourced-from 应指向 {expected}，实际指向 {parent.doc_type}",
                        )
                    )

        owner_id = doc.meta.get("owned-by")
        if isinstance(owner_id, str) and owner_id:
            owner = index.get(owner_id)
            if owner is None:
                out.append(
                    Finding(
                        "error", "LINK_BROKEN", doc.rel, f"owned-by '{owner_id}' 指向不存在的 Story"
                    )
                )
            elif owner.doc_type != "story-design":
                out.append(
                    Finding(
                        "error",
                        "LINK_WRONG_LAYER",
                        doc.rel,
                        f"owned-by 应指向 story-design，实际指向 {owner.doc_type}",
                    )
                )

        target_id = doc.meta.get("target")
        if dt == "change-delta" and isinstance(target_id, str) and target_id and target_id not in index:
            out.append(
                Finding("error", "LINK_BROKEN", doc.rel, f"target '{target_id}' 指向不存在的文档")
            )


def pending_delta_acs(docs: list[Doc]) -> dict:
    """ACs that open (not yet archived) change deltas add to each target ER: target id -> {AC: delta path}."""
    pending: dict = {}
    for doc in docs:
        if doc.doc_type != "change-delta" or str(doc.meta.get("status", "")) in ("done", "cancelled"):
            continue
        target = doc.meta.get("target")
        if isinstance(target, str) and target:
            for ac in doc.defines.get("AC", set()):
                pending.setdefault(target, {})[ac] = doc.rel
    return pending


def check_item_coverage(docs: list[Doc], index: dict, out: list[Finding]) -> None:
    pending = pending_delta_acs(docs)
    for doc in docs:
        dt = doc.doc_type

        if dt == "engineering-requirement":
            parent = index.get(str(doc.meta.get("sourced-from", "")))
            parent_items: set = set()
            if parent:
                for kind in ("FR", "NFR"):
                    parent_items |= parent.defines.get(kind, set())
            for child_item, target in doc.covers.items():
                if parent and target not in parent_items:
                    out.append(
                        Finding(
                            "error",
                            "COVERS_BROKEN",
                            doc.rel,
                            f"{child_item} 的 covers '{target}' 在上游 {parent.doc_id} 中不存在",
                        )
                    )
            if parent:
                covered = set(doc.covers.values())
                for fr in sorted(parent.defines.get("FR", set())):
                    if fr not in covered:
                        out.append(
                            Finding(
                                "warning",
                                "FR_UNCOVERED",
                                doc.rel,
                                f"上游 {fr} 未被本 ER 的任何 ENQ covers（可能由其他 ER 覆盖）",
                            )
                        )
            for erq in sorted(doc.refs.get("ENQ", set())):
                if erq not in doc.defines.get("ENQ", set()):
                    out.append(
                        Finding(
                            "error",
                            "AC_COVERS_BROKEN",
                            doc.rel,
                            f"Gherkin 场景标注的 covers '{erq}' 在本 ER 中未定义",
                        )
                    )
            for erq in sorted(doc.defines.get("ENQ", set())):
                if erq not in doc.refs.get("ENQ", set()):
                    out.append(
                        Finding("warning", "ENQ_NO_AC", doc.rel, f"{erq} 没有任何 AC 场景验证")
                    )

        elif dt == "story-design":
            parent = index.get(str(doc.meta.get("sourced-from", "")))
            parent_acs = parent.defines.get("AC", set()) if parent else set()
            local_acs = doc.defines.get("AC", set())
            parent_pending = pending.get(parent.doc_id, {}) if parent else {}
            for ac in sorted(doc.refs.get("AC", set())):
                if ac in parent_acs or ac in local_acs:
                    continue
                if ac in parent_pending:
                    out.append(
                        Finding(
                            "info",
                            "AC_PENDING_DELTA",
                            doc.rel,
                            f"{ac} 来自未归档的变更 {parent_pending[ac]}，归档合并后进入 {parent.doc_id}",
                        )
                    )
                else:
                    out.append(
                        Finding(
                            "error",
                            "AC_ORPHAN",
                            doc.rel,
                            f"AC 映射表引用的 {ac} 在父 ER 中不存在，也非本 Story 新增",
                        )
                    )

        elif dt == "implementation-plan":
            owner = index.get(str(doc.meta.get("owned-by", "")))
            if owner:
                known = owner.refs.get("AC", set()) | owner.defines.get("AC", set())
                for ac in sorted(doc.refs.get("AC", set())):
                    if ac not in known:
                        out.append(
                            Finding(
                                "error",
                                "VERIFIES_BROKEN",
                                doc.rel,
                                f"Task 的 verifies '{ac}' 不在 design.md 的 AC 映射表中",
                            )
                        )
                if not doc.refs.get("AC"):
                    out.append(
                        Finding("warning", "PLAN_NO_VERIFIES", doc.rel, "没有任何 Task 标注 verifies")
                    )


@dataclass
class PlanTask:
    id: str                    # "1.2"
    phase: int
    parallel: bool             # heading carries [P]
    depends: list | None       # explicit depends-on ids; None = implicit
    unparsed: list = field(default_factory=list)  # depends-on items that are not a task id


def parse_depends(value: str) -> tuple[list | None, list]:
    """depends-on 的值 -> (依赖的 Task id 列表, 无法解析的项)。

    括号里的说明会被去掉。只要有一项无法解析，依赖就按"未写 depends-on"处理（等本 Phase 前面所有 Task），
    宁可少并行，也不能把有依赖的 Task 排进同一波。
    """
    value = DEPENDS_NOTE.sub("", value).strip().strip("`").strip()
    if value.lower() in NO_DEPS:
        return [], []
    refs, unparsed = [], []
    for item in DEPENDS_SPLIT.split(value):
        item = item.strip().strip("`*").strip()
        if not item:
            continue
        m = DEPENDS_ITEM.match(item)
        if m:
            refs.append(m.group(1))
        else:
            unparsed.append(item)
    return (None if unparsed else refs), unparsed


def parse_plan_tasks(body: str) -> list[PlanTask]:
    """读取 build-plan 中的 Task 标题、[P] 标记与 depends-on 行（代码围栏内的内容不算）。"""
    tasks: list[PlanTask] = []
    phase = 0
    current = None
    for line in outside_fences(body):
        text = line.strip()
        m = PHASE_HEAD.match(text)
        if m:
            phase, current = int(m.group(1)), None
            continue
        m = TASK_HEAD.match(text)
        if m:
            label = re.split(r"[:：]", m.group(2), maxsplit=1)[0]
            current = PlanTask(m.group(1), phase or int(m.group(1).split(".")[0]), "[P]" in label, None)
            tasks.append(current)
            continue
        m = DEPENDS_LINE.match(text)
        if m and current is not None:
            current.depends, current.unparsed = parse_depends(m.group(1))
    return tasks


def analyse_plan(tasks: list[PlanTask]) -> tuple[list[dict], list[tuple[str, str]]]:
    """按 Phase 计算执行波次。

    默认依赖（没有 depends-on 时）：普通 Task 等本 Phase 内排在它前面的所有 Task；
    连续的 [P] Task 一起等这一串 [P] 之前的所有 Task。depends-on 只替换该 Task 自己的等待对象。
    Phase 之间按顺序执行，所以依赖更早 Phase 的 Task 视为已满足。
    """
    issues: list[tuple[str, str]] = []
    unique: list[PlanTask] = []
    for t in tasks:
        if any(u.id == t.id for u in unique):
            issues.append(("TASK_DUPLICATE", f"Task {t.id} 重复出现；后出现的那个被忽略，请重新编号"))
            continue
        unique.append(t)
        if t.unparsed:
            issues.append(
                (
                    "DEPENDS_UNPARSED",
                    f"Task {t.id} 的 depends-on 无法解析：{', '.join(t.unparsed)}"
                    "（应写 'Task N.M'，多个用逗号分隔，或写 none）；暂按默认顺序等待",
                )
            )
    tasks = unique
    by_id = {t.id: t for t in tasks}
    deps: dict = {}
    phases = sorted({t.phase for t in tasks})
    for ph in phases:
        earlier: list[str] = []
        run_base: set = set()
        prev_parallel = False
        for t in (x for x in tasks if x.phase == ph):
            if t.parallel:
                if not prev_parallel:
                    run_base = set(earlier)
                implicit = set(run_base)
            else:
                implicit = set(earlier)
            prev_parallel = t.parallel
            earlier.append(t.id)
            if t.depends is None:
                deps[t.id] = implicit
                continue
            explicit: set = set()
            for ref in t.depends:
                target = by_id.get(ref)
                if target is None:
                    issues.append(("DEPENDS_BROKEN", f"Task {t.id} 的 depends-on 'Task {ref}' 在计划中不存在"))
                elif target.phase > t.phase:
                    issues.append(
                        ("DEPENDS_LATER_PHASE", f"Task {t.id} 依赖后面 Phase 的 Task {ref}；Phase 按顺序执行，永远等不到")
                    )
                elif target.phase == t.phase:
                    explicit.add(ref)
            deps[t.id] = explicit

    result = []
    for ph in phases:
        ids = [t.id for t in tasks if t.phase == ph]
        remaining, done, waves = set(ids), set(), []
        while remaining:
            ready = [i for i in ids if i in remaining and deps[i] <= done]
            if not ready:
                issues.append(("DEPENDS_CYCLE", f"Phase {ph} 存在循环依赖：Task {', Task '.join(sorted(remaining))}"))
                break
            waves.append(ready)
            done |= set(ready)
            remaining -= set(ready)
        result.append({"phase": ph, "waves": waves})
    return result, issues


def plan_waves(tasks: list[PlanTask]) -> list[dict]:
    return analyse_plan(tasks)[0]


def plan_report(body: str) -> tuple[list[dict], list[tuple[str, str]]]:
    """波次与问题清单：依赖问题、认不出的 Task 标题，以及一个 Task 都没有（NO_TASKS）。"""
    tasks = parse_plan_tasks(body)
    phases, issues = analyse_plan(tasks)
    for line in outside_fences(body):
        text = line.strip()
        if TASK_LIKE_HEAD.match(text) and not TASK_HEAD.match(text):
            issues.append(("TASK_HEAD_INVALID", f"认不出的 Task 标题：'{text}'（应为 '### Task N.M: 标题'）"))
    if not tasks:
        issues.append(("NO_TASKS", "没有识别到任何 Task（应为 '## Phase N' 下的 '### Task N.M: 标题'）"))
    return phases, issues


def check_plan_dependencies(rel: str, body: str, out: list[Finding]) -> None:
    for code, message in plan_report(body)[1]:
        if code == "NO_TASKS":
            out.append(Finding("warning", "PLAN_NO_TASKS", rel, message))
        else:
            out.append(Finding("error", code, rel, message))


def check_status_consistency(docs: list[Doc], index: dict, out: list[Finding]) -> None:
    """父子状态矛盾。

    子文档包括 sourced-from 的下游（ER、Story）与 owned-by 的 Story 内部制品（plan / summary / audit）。
    子为 ready / done 而父还没到 ready，或父已 cancelled 而子没有，都是矛盾。
    "可推进为 done"只看 sourced-from 的下游：Story 的 done 由 sdd-audit 决定，不由内部制品决定。
    """
    derived: dict = {}
    owned: dict = {}
    for doc in docs:
        for key, bucket in (("sourced-from", derived), ("owned-by", owned)):
            parent_id = doc.meta.get(key)
            if isinstance(parent_id, str) and parent_id in index:
                bucket.setdefault(parent_id, []).append(doc)

    for parent_id in sorted(set(derived) | set(owned)):
        parent = index[parent_id]
        parent_status = str(parent.meta.get("status", ""))
        prank = STATUS_RANK.get(parent_status, 0)
        for kid in derived.get(parent_id, []) + owned.get(parent_id, []):
            kid_status = str(kid.meta.get("status", ""))
            if parent_status == "cancelled":
                if kid_status != "cancelled":
                    out.append(
                        Finding(
                            "warning",
                            "STATUS_CONFLICT",
                            kid.rel,
                            f"上游 {parent_id} 已 cancelled，下游状态仍为 '{kid_status}'",
                        )
                    )
                continue
            if STATUS_RANK.get(kid_status, 0) >= 2 and prank < 2:
                out.append(
                    Finding(
                        "warning",
                        "STATUS_CONFLICT",
                        kid.rel,
                        f"下游状态 '{kid_status}' 超前于上游 {parent_id} 的 '{parent_status}'",
                    )
                )
        kids = derived.get(parent_id, [])
        if (
            parent_status != "cancelled"
            and kids
            and all(STATUS_RANK.get(str(k.meta.get("status", "")), 0) == 3 for k in kids)
            and prank != 3
        ):
            out.append(
                Finding(
                    "info",
                    "STATUS_PROMOTABLE",
                    parent.rel,
                    f"全部下游（{len(kids)} 个）已 done，{parent_id} 可推进为 done",
                )
            )


def check_duplicate_ids(docs: list[Doc], out: list[Finding]) -> None:
    seen: dict = {}
    for doc in docs:
        if not doc.doc_id:
            continue
        if doc.doc_id in seen:
            out.append(
                Finding("error", "ID_DUPLICATE", doc.rel, f"id '{doc.doc_id}' 与 {seen[doc.doc_id]} 重复")
            )
        else:
            seen[doc.doc_id] = doc.rel


def run(root: str) -> list[Finding]:
    docs = load_docs(root)
    out: list[Finding] = []
    if not docs:
        return [Finding("error", "NO_DOCS", root, "目录下没有找到任何 .md 文档")]

    index = {d.doc_id: d for d in docs if d.doc_id}
    for doc in docs:
        check_frontmatter(doc, out)
        check_sections(doc, out)
        check_placeholders(doc, out)
    check_duplicate_ids(docs, out)
    check_relations(docs, index, out)
    check_item_coverage(docs, index, out)
    check_status_consistency(docs, index, out)
    for doc in docs:
        if doc.doc_type == "implementation-plan":
            check_plan_dependencies(doc.rel, doc.body, out)
    return out


def print_waves(path: str, as_json: bool) -> int:
    with open(path, encoding="utf-8") as handle:
        _, body, _ = parse_frontmatter(handle.read())
    phases, issues = plan_report(body)
    if as_json:
        print(json.dumps({"phases": phases, "errors": [{"code": c, "message": m} for c, m in issues]},
                         ensure_ascii=False, indent=2))
    else:
        print(path)
        for phase in phases:
            print(f"Phase {phase['phase']}")
            for n, wave in enumerate(phase["waves"], start=1):
                note = "  （可并行）" if len(wave) > 1 else ""
                print(f"  wave {n}: " + ", ".join(f"Task {t}" for t in wave) + note)
        for code, message in issues:
            print(f"[ERROR  ] {code:22} {message}")
    return 1 if issues else 0


def main(argv: list[str]) -> int:
    # Output is Chinese; avoid UnicodeEncodeError on non-UTF-8 consoles (e.g. Windows cp1252).
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    args = [a for a in argv[1:] if not a.startswith("--")]
    flags = {a for a in argv[1:] if a.startswith("--")}

    if "--waves" in flags:
        if flags - {"--waves", "--json"} or len(args) != 1 or not os.path.isfile(args[0]):
            print(__doc__)
            return 2
        return print_waves(args[0], "--json" in flags)

    unknown = flags - {"--warn-only", "--json"}
    if unknown or len(args) > 1:
        print(__doc__)
        return 2

    root = args[0] if args else "specs"
    if not os.path.isdir(root):
        print(f"error: 目录不存在：{root}")
        return 2

    findings = run(root)
    errors = [f for f in findings if f.level == "error"]
    warnings = [f for f in findings if f.level == "warning"]
    infos = [f for f in findings if f.level == "info"]

    if "--json" in flags:
        print(json.dumps([f.__dict__ for f in findings], ensure_ascii=False, indent=2))
    else:
        for level in ("error", "warning", "info"):
            for finding in findings:
                if finding.level == level:
                    print(finding.render())
        print()
        print(f"扫描目录：{root}")
        print(f"结果：{len(errors)} error / {len(warnings)} warning / {len(infos)} info")
        if not errors:
            print("结构校验通过。")

    if errors and "--warn-only" not in flags:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
