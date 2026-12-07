#!/usr/bin/env python3
"""Compare heading-level outlines of bilingual document pairs.

Usage:
    python3 check-doc-pairs.py [ROOT]     (default: the current directory)

Headings inside fenced code blocks are ignored. The check compares
heading levels only, because the two copies are different languages.
Files under hidden directories (relative to ROOT) are skipped.

The default file is English. A Chinese copy uses the same name with
`_cn` before the extension (`guide.md` / `guide_cn.md`,
`rule.mdc` / `rule_cn.mdc`).

Exit codes:
    0  every pair has the same heading-level outline
    1  a pair differs, a Chinese copy has no English original, or no pair was found
    2  ROOT is not a directory
"""

from __future__ import annotations

import re
import sys
from pathlib import Path


def heading_levels(path: Path) -> list[int]:
    levels: list[int] = []
    fence = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            fence = not fence
            continue
        if fence:
            continue
        match = re.match(r"^(#{1,6})\s+\S", line)
        if match:
            levels.append(len(match.group(1)))
    return levels


def pairs(root: Path) -> tuple[list[tuple[Path, Path]], list[Path]]:
    """(chinese, english) pairs, and Chinese copies whose English original is missing."""
    found: list[tuple[Path, Path]] = []
    orphans: list[Path] = []
    for chinese in sorted(root.rglob("*_cn.md")) + sorted(root.rglob("*_cn.mdc")):
        if any(part.startswith(".") for part in chinese.relative_to(root).parts):
            continue
        stem, _, ext = chinese.name.rpartition("_cn.")
        english = chinese.with_name(f"{stem}.{ext}")
        if english.is_file():
            found.append((chinese, english))
        else:
            orphans.append(chinese)
    return found, orphans


def main(argv: list[str]) -> int:
    root = Path(argv[1] if len(argv) > 1 else ".").resolve()
    if not root.is_dir():
        print(f"error: not a directory: {root}")
        return 2
    found, orphans = pairs(root)
    problems = 0
    for chinese, english in found:
        left, right = heading_levels(chinese), heading_levels(english)
        if left == right:
            continue
        problems += 1
        print(
            f"heading outline differs: {chinese.relative_to(root)} ({len(left)})"
            f" vs {english.relative_to(root)} ({len(right)})"
        )
        print(f"  zh: {left}")
        print(f"  en: {right}")
    for chinese in orphans:
        problems += 1
        print(f"missing English original for {chinese.relative_to(root)}")
    if problems:
        print(f"\n{problems} problem(s) in {len(found)} pair(s)")
        return 1
    if not found:
        print(f"no bilingual pairs found under {root}")
        return 1
    print(f"heading outlines match ({len(found)} pairs)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
