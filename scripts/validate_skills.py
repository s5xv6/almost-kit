#!/usr/bin/env python3
"""Validate every skill in this repo.

Checks, per skill folder under skills/:
  - SKILL.md exists, starts with YAML frontmatter containing name + description
  - frontmatter name matches the folder name
  - examples/example.md exists and is non-trivial (> 800 chars)
  - SKILL.md links to examples/example.md
  - no obvious secret patterns (tokens, private keys, webhooks) in any .md
  - relative Markdown links inside SKILL.md / example.md resolve to real files

Exit code 1 with a readable report if anything fails. No dependencies.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"

SECRET_PATTERNS = [
    (re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"), "GitHub token"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "API key (sk-...)"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS access key"),
    (re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"), "Slack token"),
    (re.compile(r"discord(?:app)?\.com/api/webhooks/\d+/[\w-]+"), "Discord webhook"),
    (re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"), "private key"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}\."), "JWT"),
]

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def check_links(md_file: Path, errors: list[str]) -> None:
    text = md_file.read_text(encoding="utf-8", errors="replace")
    for target in LINK_RE.findall(text):
        target = target.strip().split("#")[0].split(" ")[0]
        if not target or target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        if not (md_file.parent / target).resolve().exists():
            errors.append(f"{md_file.relative_to(ROOT)}: broken relative link -> {target}")


def main() -> int:
    errors: list[str] = []
    skill_dirs = sorted(p for p in SKILLS.iterdir() if p.is_dir())
    if not skill_dirs:
        print("No skills found under skills/")
        return 1

    for skill in skill_dirs:
        skill_md = skill / "SKILL.md"
        example_md = skill / "examples" / "example.md"
        if not skill_md.exists():
            errors.append(f"{skill.name}: missing SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8", errors="replace")

        fm = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
        if not fm:
            errors.append(f"{skill.name}: SKILL.md has no YAML frontmatter")
        else:
            name = re.search(r"^name:\s*(\S+)", fm.group(1), re.MULTILINE)
            desc = re.search(r"^description:\s*(.+)", fm.group(1), re.MULTILINE)
            if not name:
                errors.append(f"{skill.name}: frontmatter missing name")
            elif name.group(1) != skill.name:
                errors.append(
                    f"{skill.name}: frontmatter name '{name.group(1)}' != folder name"
                )
            if not desc or len(desc.group(1).strip()) < 20:
                errors.append(f"{skill.name}: frontmatter description missing/too short")
            elif ": " in desc.group(1) and not desc.group(1).strip().startswith(("'", '"')):
                # An unquoted ": " inside a plain YAML scalar is a parse
                # error; skills CLIs silently skip such skills (this hid
                # social-first-comment-automation from `npx skills add`).
                errors.append(
                    f"{skill.name}: description contains unquoted ': ' "
                    "(invalid YAML; quote it or reword)")

        if "examples/example.md" not in text:
            errors.append(f"{skill.name}: SKILL.md does not link examples/example.md")
        if not example_md.exists():
            errors.append(f"{skill.name}: missing examples/example.md")
        elif len(example_md.read_text(encoding="utf-8", errors="replace")) < 800:
            errors.append(f"{skill.name}: examples/example.md is too thin (<800 chars)")

        for md in skill.rglob("*.md"):
            body = md.read_text(encoding="utf-8", errors="replace")
            for pattern, label in SECRET_PATTERNS:
                if pattern.search(body):
                    errors.append(f"{md.relative_to(ROOT)}: possible {label} found")
            check_links(md, errors)

    check_links(ROOT / "README.md", errors)

    if errors:
        print(f"FAIL — {len(errors)} problem(s) across {len(skill_dirs)} skills:\n")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK — {len(skill_dirs)} skills validated: frontmatter, examples, links, secret scan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
