#!/usr/bin/env python3
"""Compare heading-level outlines of bilingual document pairs.

Headings inside fenced code blocks are ignored. The check compares
heading levels only, because the two copies are different languages.

The default file is English. A Chinese copy uses the same name with
`_cn` before the extension (`guide.md` / `guide_cn.md`,
`rule.mdc` / `rule_cn.mdc`).

Exit codes:
    0  every pair has the same heading-level outline
    1  at least one pair differs
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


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


def pairs(root: Path) -> list[tuple[Path, Path]]:
    found: list[tuple[Path, Path]] = []
    seen: set[Path] = set()
    for chinese in sorted(root.rglob("*_cn.md")) + sorted(root.rglob("*_cn.mdc")):
        if chinese in seen or any(part.startswith(".") for part in chinese.parts):
            continue
        seen.add(chinese)
        name = chinese.name
        if name.endswith("_cn.md"):
            english_name = name[: -len("_cn.md")] + ".md"
        elif name.endswith("_cn.mdc"):
            english_name = name[: -len("_cn.mdc")] + ".mdc"
        else:
            continue
        english = chinese.with_name(english_name)
        if english.is_file():
            found.append((chinese, english))
    return found


def main(argv: list[str]) -> int:
    root = Path(argv[1]).resolve() if len(argv) > 1 else ROOT
    found = pairs(root)
    mismatches = 0
    for chinese, english in found:
        left, right = heading_levels(chinese), heading_levels(english)
        if left == right:
            continue
        mismatches += 1
        print(
            f"heading outline differs: {chinese.relative_to(root)} ({len(left)})"
            f" vs {english.relative_to(root)} ({len(right)})"
        )
        print(f"  zh: {left}")
        print(f"  en: {right}")
    if mismatches:
        print(f"\n{mismatches} pair(s) differ")
        return 1
    print(f"heading outlines match ({len(found)} pairs)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
