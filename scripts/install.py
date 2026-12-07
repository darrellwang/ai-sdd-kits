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
which gets an `@AGENTS.md` import. The kit's old Cursor rules
(.cursor/rules/sdd-agent-kit.mdc and sdd-agent-kit_cn.mdc) duplicate AGENTS.md
and are removed whenever AGENTS.md is written.

Every change is planned before anything is written. If a step cannot be done
safely (damaged block markers, an old kit copy whose end is unknown, a skill
path that is a symlink or a file), nothing is written and the exit code is 1.

Exit codes: 0 ok, 1 cannot proceed safely (nothing written), 2 usage error.
Zero dependencies (stdlib only), Python 3.8+.
"""

from __future__ import annotations

import os
import shutil
import stat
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
LEGACY_CURSOR_RULES = (".cursor/rules/sdd-agent-kit.mdc", ".cursor/rules/sdd-agent-kit_cn.mdc")
# Last line of each STANDING text shipped before the installer existed (v1.0, manual `cp` installs).
# Used to find where an unmarked old copy ends inside a product repo's AGENTS.md.
LEGACY_END_LINES = (
    "Skills still install under `.cursor/skills/` or `.codebuddy/skills/`.",
    "Skill 仍须安装到 `.cursor/skills/` 或 `.codebuddy/skills/`（见使用指南）。",
)
# The STANDING section that tells people how to install the kit; it is not copied into product repos.
INSTALL_HEADINGS = ("## Install", "## 安装位置")
# Never ship caches or the kit's own dev tests into a product repo.
COPY_IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "test_*.py", ".DS_Store")


class InstallError(Exception):
    """A step cannot be done safely; nothing has been written."""


def kit_skills(source: Path | None = None) -> list[Path]:
    root = source or KIT / "skills"
    return sorted(p for p in root.iterdir() if (p / "SKILL.md").is_file())


def skills_dir(ide: str, target: Path, user: bool, home: Path) -> Path:
    project, personal = SKILL_DIRS[ide]
    return home / personal if user else target / project


def standing_file(lang: str) -> str:
    name = "STANDING_cn.md" if lang == "cn" else "STANDING.md"
    return (KIT / "agent" / name).read_text(encoding="utf-8").strip()


def standing_text(lang: str) -> str:
    """The standing instructions as written into a product repo: the file without its Install section."""
    lines = standing_file(lang).splitlines()
    for i, line in enumerate(lines):
        if line.startswith(INSTALL_HEADINGS):
            lines = lines[:i]
            break
    return "\n".join(lines).strip()


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def write(path: Path, text: str, dry: bool) -> None:
    if not dry:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)


def _retry_writable(func, path, _exc) -> None:
    # Read-only files (and read-only parent dirs on POSIX) block deletion; make both writable and retry.
    for p in (os.path.dirname(path), path):
        try:
            os.chmod(p, stat.S_IRWXU)
        except OSError:
            pass
    func(path)


def remove_tree(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif sys.version_info >= (3, 12):
        shutil.rmtree(path, onexc=_retry_writable)
    else:
        shutil.rmtree(path, onerror=_retry_writable)


def check_skill_targets(dest: Path, skills: list[Path]) -> None:
    if dest.exists() and not dest.is_dir():
        raise InstallError(f"{dest} exists and is not a directory")
    for skill in skills:
        path = dest / skill.name
        if path.is_symlink():
            raise InstallError(f"{path} is a symlink; replace it with a real directory or remove it, then re-run")
        if path.exists() and not path.is_dir():
            raise InstallError(f"{path} exists and is not a directory; move it away, then re-run")


def replace_dir(src: Path, dst: Path) -> None:
    """Swap in a fresh copy of src at dst. A failure leaves the old dst in place."""
    staging = dst.with_name(f".{dst.name}.sdd-new")
    retired = dst.with_name(f".{dst.name}.sdd-old")
    for leftover in (staging, retired):
        if leftover.exists() or leftover.is_symlink():
            remove_tree(leftover)
    shutil.copytree(src, staging, ignore=COPY_IGNORE)
    had_old = dst.exists()
    if had_old:
        dst.rename(retired)
    try:
        staging.rename(dst)
    except OSError:
        if had_old:
            retired.rename(dst)
        raise
    if had_old:
        remove_tree(retired)


def install_skills(dest: Path, dry: bool, source: Path | None = None) -> str:
    skills = kit_skills(source)
    check_skill_targets(dest, skills)
    replaced = sum((dest / s.name).exists() for s in skills)
    if not dry:
        dest.mkdir(parents=True, exist_ok=True)
        for skill in skills:
            replace_dir(skill, dest / skill.name)
    return f"skills  {dest}  ({len(skills)} skills, {replaced} replaced)"


def marker_lines(text: str) -> list[tuple[str, int, int]]:
    """Managed-block marker lines outside code fences, as (kind, start offset, end offset)."""
    found: list[tuple[str, int, int]] = []
    fence = False
    pos = 0
    for line in text.splitlines(keepends=True):
        stripped = line.strip()
        if stripped.startswith(("```", "~~~")):
            fence = not fence
        elif not fence:
            if stripped.startswith(BEGIN_PREFIX):
                found.append(("begin", pos, pos + len(line)))
            elif stripped == END:
                found.append(("end", pos, pos + len(line)))
        pos += len(line)
    return found


def legacy_copy_span(old: str) -> int | None:
    """Where a plain (unmarked) kit copy at the top of the file ends; -1 if one starts there but its end is unknown.

    The end is the first whole line that matches a known last line. Taking the first one means a
    sentence quoted later in the user's own rules can never pull the cut further down.
    """
    headings = {standing_file(lang).splitlines()[0] for lang in ("en", "cn")}
    lines = old.lstrip().splitlines()
    if not lines or lines[0] not in headings:
        return None
    ends = set(LEGACY_END_LINES) | {standing_file(lang).splitlines()[-1] for lang in ("en", "cn")}
    pos = 0
    for line in old.splitlines(keepends=True):
        pos += len(line)
        if line.strip() in ends:
            return pos
    return -1


def plan_block(path: Path, lang: str) -> tuple[str, str, bool]:
    """New AGENTS.md text, the action label, and whether the old file must be backed up first."""
    block = f"{BEGIN}\n\n{standing_text(lang)}\n\n{END}\n"
    old = read(path)

    if not old:
        return block, "created", False

    marks = marker_lines(old)
    if marks:
        kinds = [kind for kind, _, _ in marks]
        if kinds != ["begin", "end"]:
            raise InstallError(
                f"{path}: the sdd-agent-kit block markers are damaged (found {', '.join(kinds)};"
                " expected one begin line followed by one end line). Fix them by hand, then re-run"
            )
        start, stop = marks[0][1], marks[1][2]
        new = old[:start] + block + old[stop:].lstrip("\n")
        return new, ("unchanged" if new == old else "updated block"), False

    span = legacy_copy_span(old)
    if span == -1:
        raise InstallError(
            f"{path} starts like an old kit copy but its end is unrecognised. Replace that copy by hand"
            " (or delete it), then re-run; otherwise the rules would load twice"
        )
    if span is not None:
        tail = old[span:].lstrip("\n")
        return block + ("\n" + tail if tail else ""), "converted old plain copy to managed block", True

    return old.rstrip("\n") + "\n\n" + block, "appended block", False


def backup_path(path: Path) -> Path:
    candidate = path.with_name(path.name + ".bak")
    n = 1
    while candidate.exists():
        candidate = path.with_name(f"{path.name}.bak.{n}")
        n += 1
    return candidate


def plan_claude_import(path: Path) -> tuple[str | None, str]:
    # Claude Code reads CLAUDE.md; it reads AGENTS.md only when no CLAUDE.md exists.
    old = read(path)
    if any(line.strip() == CLAUDE_IMPORT for line in old.splitlines()):
        return None, "already imports AGENTS.md"
    new = (old.rstrip("\n") + "\n\n" if old else "") + CLAUDE_IMPORT + "\n"
    return new, f"{'added' if old else 'created with'} {CLAUDE_IMPORT}"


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
    dests = [skills_dir(ide, target, opts["user"], home) for ide in ides]

    # Plan everything first, so a problem found late cannot leave a half-installed repo.
    writes: list[tuple[Path, str]] = []
    deletes: list[Path] = []
    backups: list[tuple[Path, Path]] = []
    rule_report: list[str] = []
    try:
        skills = kit_skills()
        for dest in dests:
            check_skill_targets(dest, skills)
        if not opts["user"]:
            agents = target / "AGENTS.md"
            new, action, backup = plan_block(agents, lang)
            if backup:
                saved = backup_path(agents)
                backups.append((agents, saved))
                action += f"; previous file saved as {saved.name}"
            if new != read(agents):
                writes.append((agents, new))
            rule_report.append(f"rules   {agents}  ({action})")
            for rel in LEGACY_CURSOR_RULES:
                legacy = target / rel
                if legacy.is_file():
                    deletes.append(legacy)
                    rule_report.append(f"rules   {legacy}  (removed: duplicated AGENTS.md)")
            if "claude" in ides:
                claude = target / "CLAUDE.md"
                new, action = plan_claude_import(claude)
                if new is not None:
                    writes.append((claude, new))
                rule_report.append(f"rules   {claude}  ({action})")
    except InstallError as exc:
        print(f"error: {exc}", file=sys.stderr)
        print("Nothing was written.", file=sys.stderr)
        return 1

    report = [install_skills(dest, dry) for dest in dests] + rule_report
    if not dry:
        for original, saved in backups:
            shutil.copy2(original, saved)
        for path, text in writes:
            write(path, text, dry)
        for path in deletes:
            path.unlink()

    print(("[dry-run] " if dry else "") + f"SDD Agent Kit -> {'user scope' if opts['user'] else target}")
    for line in report:
        print("  " + line)
    if not dry and not opts["user"]:
        print("Next: open the agent chat and say `Run sdd-init`.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
