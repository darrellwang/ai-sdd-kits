#!/usr/bin/env python3
"""Install or upgrade SDD Agent Kit into a product repo.

Usage:
    python3 scripts/install.py [TARGET] --ide IDE [--ide IDE ...]
                               [--lang en|cn] [--user] [--dry-run]

    TARGET   product repo root (default: current directory)
    --ide    cursor | codebuddy | claude | copilot  (repeatable)
    --lang   language of the standing instructions (default: en)
    --user   install skills to the user-level dir (~/...) instead of the repo;
             repo files (AGENTS.md, rules) are left alone
    --dry-run  print the plan, write nothing

Re-running is the upgrade path: kit skills (sdd-*) are replaced wholesale,
skills that are not part of the kit are never touched, and the standing
instructions live in one managed block in AGENTS.md that is rewritten in place.

AGENTS.md is the single source, so no tool reads the rules twice: Cursor,
CodeBuddy and Copilot read AGENTS.md directly; Claude Code reads CLAUDE.md,
which gets an `@AGENTS.md` import. The kit's old Cursor rule
(.cursor/rules/sdd-agent-kit.mdc) duplicated AGENTS.md and is removed on upgrade.

Exit codes: 0 ok, 2 usage error. Zero dependencies (stdlib only).
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent

SKILL_DIRS = {
    # ide: (project-level, user-level relative to home)
    "cursor": (".cursor/skills", ".cursor/skills"),
    "codebuddy": (".codebuddy/skills", ".codebuddy/skills"),
    "claude": (".claude/skills", ".claude/skills"),
    "copilot": (".github/skills", ".copilot/skills"),
}

BEGIN = "<!-- sdd-agent-kit:begin (managed by ai-sdd-kits scripts/install.py; edits inside this block are overwritten) -->"
END = "<!-- sdd-agent-kit:end -->"
BEGIN_PREFIX = "<!-- sdd-agent-kit:begin"
CLAUDE_IMPORT = "@AGENTS.md"
LEGACY_CURSOR_RULE = ".cursor/rules/sdd-agent-kit.mdc"
# Last line of each STANDING text shipped before the installer existed (v1.0, manual `cp` installs).
# Used to find where an unmarked old copy ends inside a product repo's AGENTS.md.
LEGACY_END_LINES = (
    "Skills still install under `.cursor/skills/` or `.codebuddy/skills/`.",
    "Skill 仍须安装到 `.cursor/skills/` 或 `.codebuddy/skills/`（见使用指南）。",
)
# Never ship caches or the kit's own dev tests into a product repo.
COPY_IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "test_*.py", ".DS_Store")


def kit_skills(source: Path | None = None) -> list[Path]:
    root = source or KIT / "skills"
    return sorted(p for p in root.iterdir() if (p / "SKILL.md").is_file())


def skills_dir(ide: str, target: Path, user: bool, home: Path) -> Path:
    project, personal = SKILL_DIRS[ide]
    return home / personal if user else target / project


def standing_text(lang: str) -> str:
    name = "STANDING_cn.md" if lang == "cn" else "STANDING.md"
    return (KIT / "agent" / name).read_text(encoding="utf-8").strip()


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def write(path: Path, text: str, dry: bool) -> None:
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def install_skills(dest: Path, dry: bool, source: Path | None = None) -> str:
    skills = kit_skills(source)
    replaced = sum((dest / s.name).exists() for s in skills)
    if not dry:
        dest.mkdir(parents=True, exist_ok=True)
        for skill in skills:
            shutil.rmtree(dest / skill.name, ignore_errors=True)
            shutil.copytree(skill, dest / skill.name, ignore=COPY_IGNORE)
    return f"skills  {dest}  ({len(skills)} skills, {replaced} replaced)"


def legacy_copy_span(old: str) -> int | None:
    """Length of a plain (unmarked) kit copy at the top of the file, or -1 if one starts there but its end is unknown."""
    headings = {standing_text(lang).splitlines()[0] for lang in ("en", "cn")}
    lines = old.lstrip().splitlines()
    if not lines or lines[0] not in headings:
        return None
    ends =list(LEGACY_END_LINES) + [standing_text(lang).splitlines()[-1] for lang in ("en", "cn")]
    best = -1
    for end in ends:
        i = old.find(end)
        if i != -1:
            best = max(best, i + len(end))
    return best


def upsert_block(path: Path, lang: str, dry: bool) -> str:
    """Write the standing instructions as one managed block; rewrite it in place on re-run."""
    block = f"{BEGIN}\n\n{standing_text(lang)}\n\n{END}\n"
    old = read(path)

    if not old:
        new, action = block, "created"
    elif BEGIN_PREFIX in old and END in old:
        head, rest = old.split(BEGIN_PREFIX, 1)
        tail = rest.split(END, 1)[1].lstrip("\n")
        new = head + block + tail
        action = "unchanged" if new == old else "updated block"
    elif (span := legacy_copy_span(old)) is not None:
        if span == -1:
            return f"rules   {path}  (WARNING: starts like an old kit copy but its end is unrecognised; left as is — replace it by hand to avoid loading the rules twice)"
        tail = old[span:].lstrip("\n")
        new = block + ("\n" + tail if tail else "")
        action = "converted old plain copy to managed block"
    else:
        new, action = old.rstrip("\n") + "\n\n" + block, "appended block"

    if new != old:
        write(path, new, dry)
    return f"rules   {path}  ({action})"


def remove_legacy_cursor_rule(target: Path, dry: bool) -> str | None:
    path = target / LEGACY_CURSOR_RULE
    if not path.is_file():
        return None
    if not dry:
        path.unlink()
    return f"rules   {path}  (removed: duplicated AGENTS.md)"


def ensure_claude_import(target: Path, dry: bool) -> str:
    # Claude Code reads CLAUDE.md; it reads AGENTS.md only when no CLAUDE.md exists.
    path = target / "CLAUDE.md"
    old = read(path)
    if any(line.strip() == CLAUDE_IMPORT for line in old.splitlines()):
        return f"rules   {path}  (already imports AGENTS.md)"
    new = (old.rstrip("\n") + "\n\n" if old else "") + CLAUDE_IMPORT + "\n"
    write(path, new, dry)
    return f"rules   {path}  ({'added' if old else 'created with'} {CLAUDE_IMPORT})"


def parse(argv: list[str]) -> dict | None:
    opts = {"target": None, "ides": [], "lang": "en", "user": False, "dry": False, "home": None}
    args = iter(argv[1:])
    for arg in args:
        if arg == "--ide":
            opts["ides"].append(next(args, ""))
        elif arg == "--lang":
            opts["lang"] = next(args, "")
        elif arg == "--home":  # test hook
            opts["home"] = next(args, "")
        elif arg == "--user":
            opts["user"] = True
        elif arg == "--dry-run":
            opts["dry"] = True
        elif arg.startswith("-") or opts["target"] is not None:
            return None
        else:
            opts["target"] = arg
    if not opts["ides"] or any(i not in SKILL_DIRS for i in opts["ides"]):
        return None
    if opts["lang"] not in ("en", "cn"):
        return None
    return opts


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    opts = parse(argv)
    if opts is None:
        print(__doc__)
        return 2

    target = Path(opts["target"] or ".").resolve()
    home = Path(opts["home"]) if opts["home"] else Path.home()
    dry, lang, ides = opts["dry"], opts["lang"], list(dict.fromkeys(opts["ides"]))

    report = [install_skills(skills_dir(ide, target, opts["user"], home), dry) for ide in ides]
    if not opts["user"]:
        report.append(upsert_block(target / "AGENTS.md", lang, dry))
        if "cursor" in ides:
            report.append(remove_legacy_cursor_rule(target, dry))
        if "claude" in ides:
            report.append(ensure_claude_import(target, dry))

    print(("[dry-run] " if dry else "") + f"SDD Agent Kit -> {'user scope' if opts['user'] else target}")
    for line in filter(None, report):
        print("  " + line)
    if not dry and not opts["user"]:
        print("Next: open the agent chat and say `Run sdd-init`.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
