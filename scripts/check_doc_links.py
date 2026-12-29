#!/usr/bin/env python3
"""Check documentation links resolve to real files and headings.

Covers README.md, docs/*.md, and the top-level guides (CONTRIBUTING,
SECURITY, CHANGELOG). For each relative Markdown link (and <img src>):
  - the target file must exist, resolved from the linking file
  - a #anchor must match a heading slug in the target file
External http(s) and mailto links are skipped (no network, no guessing).

Exit code 1 with a readable report if anything fails. No dependencies.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
IMG_RE = re.compile(r"""<img[^>]+src=["']([^"']+)["']""")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*?)\s*#*\s*$", re.MULTILINE)
CODE_FENCE_RE = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)


def slug(heading: str) -> str:
    """GitHub-style heading anchor: lowercase, drop punctuation, spaces to -."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"[`*_~]", "", text).strip().lower()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s+", "-", text)


def anchors(md_file: Path) -> set:
    text = md_file.read_text(encoding="utf-8", errors="replace")
    return {slug(h) for h in HEADING_RE.findall(text)}


def check(md_file: Path, errors: list) -> int:
    text = CODE_FENCE_RE.sub("", md_file.read_text(encoding="utf-8", errors="replace"))
    targets = LINK_RE.findall(text) + IMG_RE.findall(text)
    checked = 0
    for raw in targets:
        target = raw.strip().split(" ")[0].strip("<>")
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        checked += 1
        path_part, _, anchor = target.partition("#")
        dest = md_file if not path_part else (md_file.parent / path_part).resolve()
        if not dest.exists():
            errors.append(f"{md_file.relative_to(ROOT)}: broken link -> {target}")
        elif anchor and dest.suffix == ".md" and anchor not in anchors(dest):
            errors.append(f"{md_file.relative_to(ROOT)}: broken anchor -> {target}")
    return checked


def main() -> int:
    files = [ROOT / "README.md", ROOT / "CONTRIBUTING.md",
             ROOT / "SECURITY.md", ROOT / "CHANGELOG.md"]
    files += sorted((ROOT / "docs").glob("*.md"))
    errors, total = [], 0
    for md_file in files:
        if md_file.exists():
            total += check(md_file, errors)
    if errors:
        print(f"FAIL - {len(errors)} broken documentation link(s):\n")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK - {total} documentation links checked across "
          f"{len(files)} files: files and anchors resolve.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
