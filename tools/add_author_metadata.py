#!/usr/bin/env python3
"""Add consistent author metadata to Markdown, Python, and standalone HTML files."""

# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import argparse
import os
import re
from pathlib import Path


AUTHOR_NAME = "Sarala Biswal"
AUTHOR_LINKEDIN = "https://www.linkedin.com/in/saralabiswal"
AUTHOR_GITHUB = "https://github.com/saralabiswal"

SKIP_DIRS = {
    ".cache",
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".venv",
    "__pycache__",
    "build",
    "dist",
    "node_modules",
    "site",
    "venv",
}

MARKDOWN_AUTHOR_BLOCK = f"""## Author

| Field | Value |
| --- | --- |
| Name | {AUTHOR_NAME} |
| Role | Author / Maintainer |
| LinkedIn | {AUTHOR_LINKEDIN} |
| GitHub | {AUTHOR_GITHUB} |
"""

PYTHON_AUTHOR_BLOCK = f"""# Author: {AUTHOR_NAME}
# LinkedIn: {AUTHOR_LINKEDIN}
# GitHub: {AUTHOR_GITHUB}
"""

HTML_AUTHOR_META = f'<meta name="author" content="{AUTHOR_NAME}">'
HTML_AUTHOR_FOOTER = f"""<footer class="author-attribution" style="border-top:1px solid #cbd5e1;color:#475569;font:14px/1.5 -apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;margin:48px auto 0;max-width:980px;padding:16px 24px 32px;">
Author: <a href="{AUTHOR_LINKEDIN}">{AUTHOR_NAME}</a> | <a href="{AUTHOR_GITHUB}">GitHub</a>
</footer>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Repository root. Defaults to the current working directory.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Report files that would change without writing them.",
    )
    args = parser.parse_args()

    root = args.root.resolve()
    changed: list[Path] = []
    missing: list[Path] = []

    for path in collect_target_files(root):
        original = path.read_text(encoding="utf-8")
        updated = add_author_metadata(path, original)
        if updated != original:
            if args.check:
                missing.append(path.relative_to(root))
            else:
                path.write_text(updated, encoding="utf-8")
                changed.append(path.relative_to(root))

    if args.check:
        if missing:
            print("Files missing author metadata:")
            for path in missing:
                print(f"- {path}")
            return 1
        print("All Markdown, Python, and standalone HTML files include author metadata.")
        return 0

    print(f"Updated {len(changed)} files with author metadata.")
    return 0


def collect_target_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
        for filename in filenames:
            path = Path(dirpath) / filename
            if path.suffix.lower() in {".md", ".py", ".html"}:
                files.append(path.resolve())
    return sorted(files)


def add_author_metadata(path: Path, text: str) -> str:
    suffix = path.suffix.lower()
    if suffix == ".md":
        return add_markdown_author(text)
    if suffix == ".py":
        return add_python_author(text)
    if suffix == ".html":
        return add_html_author(path, text)
    return text


def add_markdown_author(text: str) -> str:
    if has_author_metadata(text):
        return text

    lines = text.splitlines()
    if not lines:
        return MARKDOWN_AUTHOR_BLOCK + "\n"

    insert_at = find_markdown_insert_index(lines)
    before = "\n".join(lines[:insert_at]).rstrip()
    after = "\n".join(lines[insert_at:]).lstrip("\n")

    if before and after:
        return f"{before}\n\n{MARKDOWN_AUTHOR_BLOCK}\n{after}\n"
    if before:
        return f"{before}\n\n{MARKDOWN_AUTHOR_BLOCK}\n"
    return f"{MARKDOWN_AUTHOR_BLOCK}\n{after}\n"


def find_markdown_insert_index(lines: list[str]) -> int:
    if lines and lines[0].strip() == "---":
        for index, line in enumerate(lines[1:], start=1):
            if line.strip() == "---":
                return index + 1

    for index, line in enumerate(lines):
        if line.startswith("# "):
            return index + 1

    return 0


def add_python_author(text: str) -> str:
    if has_author_metadata(text):
        return text

    lines = text.splitlines()
    newline = "\n" if text.endswith("\n") else ""
    insert_at = find_python_insert_index(lines)
    updated_lines = lines[:insert_at] + PYTHON_AUTHOR_BLOCK.rstrip("\n").splitlines() + [""] + lines[insert_at:]
    return "\n".join(updated_lines).rstrip("\n") + newline


def find_python_insert_index(lines: list[str]) -> int:
    index = 0
    if lines and lines[0].startswith("#!"):
        index = 1

    if index < len(lines) and re.match(r"#.*coding[:=]\s*[-\w.]+", lines[index]):
        index += 1

    if index < len(lines) and starts_triple_quote(lines[index]):
        quote = lines[index].lstrip()[:3]
        if lines[index].count(quote) >= 2 and len(lines[index].strip()) > 3:
            return index + 1
        for end_index in range(index + 1, len(lines)):
            if quote in lines[end_index]:
                return end_index + 1

    return index


def add_html_author(path: Path, text: str) -> str:
    text = text.replace(" \u00b7 ", " | ")

    # Reading-copy HTML files are generated from sibling Markdown. Keep their
    # visible author block in Markdown and let the generator write meta tags.
    if path.with_suffix(".md").exists():
        return text

    updated = text
    if HTML_AUTHOR_META not in updated:
        updated = re.sub(r"(<head[^>]*>)", rf"\1\n{HTML_AUTHOR_META}", updated, count=1, flags=re.IGNORECASE)

    if "author-attribution" not in updated:
        if re.search(r"</body\s*>", updated, flags=re.IGNORECASE):
            updated = re.sub(r"</body\s*>", HTML_AUTHOR_FOOTER + "</body>", updated, count=1, flags=re.IGNORECASE)
        else:
            updated = updated.rstrip() + "\n" + HTML_AUTHOR_FOOTER

    return updated


def starts_triple_quote(line: str) -> bool:
    stripped = line.lstrip()
    return stripped.startswith('"""') or stripped.startswith("'''")


def has_author_metadata(text: str) -> bool:
    return AUTHOR_NAME in text or 'name="author"' in text or "author-attribution" in text


if __name__ == "__main__":
    raise SystemExit(main())
