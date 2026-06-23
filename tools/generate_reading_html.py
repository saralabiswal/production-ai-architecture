#!/usr/bin/env python3
"""Generate local HTML reading copies for Markdown files."""

# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

import argparse
import html
import os
import re
from pathlib import Path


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

FENCE_RE = re.compile(r"^\s*```(.*)$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
ORDERED_LIST_RE = re.compile(r"^\s*\d+[.)]\s+(.+)$")
UNORDERED_LIST_RE = re.compile(r"^\s*[-*+]\s+(.+)$")
TABLE_DIVIDER_RE = re.compile(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$")
LINK_RE = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
INLINE_CODE_RE = re.compile(r"`([^`]+)`")
AUTHOR_NAME = "Sarala Biswal"
AUTHOR_LINKEDIN = "https://www.linkedin.com/in/saralabiswal"
AUTHOR_GITHUB = "https://github.com/saralabiswal"


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate .html files for Markdown reading."
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="Markdown files or directories to render. Defaults to the repository root.",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=Path.cwd(),
        help="Repository root used for relative titles and link rewriting.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        help="Directory for generated HTML. Defaults to sibling .html files.",
    )
    parser.add_argument(
        "--index-from",
        type=Path,
        help="Optional newline-delimited Markdown file list used to order index.html.",
    )
    args = parser.parse_args()

    root = args.root.resolve()
    inputs = args.paths or [root]
    markdown_files = collect_markdown_files(root, inputs)
    output_dir = args.output_dir.resolve() if args.output_dir else None
    if output_dir:
        output_dir.mkdir(parents=True, exist_ok=True)

    for markdown_path in markdown_files:
        html_path = html_output_path(markdown_path, root, output_dir)
        html_path.parent.mkdir(parents=True, exist_ok=True)
        html_path.write_text(render_document(markdown_path, root), encoding="utf-8")

    if output_dir:
        index_entries = ordered_index_entries(root, markdown_files, args.index_from)
        index_path = output_dir / "index.html"
        index_path.write_text(
            render_index(index_entries, root, output_dir, index_path),
            encoding="utf-8",
        )
        print(f"Generated {len(markdown_files)} HTML reading files in {output_dir}.")
    else:
        print(f"Generated {len(markdown_files)} HTML reading files.")
    return 0


def html_output_path(markdown_path: Path, root: Path, output_dir: Path | None) -> Path:
    if not output_dir:
        return markdown_path.with_suffix(".html")

    try:
        rel_path = markdown_path.relative_to(root)
    except ValueError as exc:
        raise SystemExit(f"{markdown_path} is not inside --root {root}") from exc

    return output_dir / rel_path.with_suffix(".html")


def collect_markdown_files(root: Path, inputs: list[Path]) -> list[Path]:
    files: list[Path] = []
    for input_path in inputs:
        path = (root / input_path).resolve() if not input_path.is_absolute() else input_path
        if path.is_file() and path.suffix.lower() == ".md":
            files.append(path)
        elif path.is_dir():
            files.extend(walk_markdown(path))
    return sorted(set(files))


def walk_markdown(root: Path) -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [name for name in dirnames if name not in SKIP_DIRS]
        for filename in filenames:
            path = Path(dirpath) / filename
            if path.suffix.lower() == ".md":
                files.append(path.resolve())
    return files


def ordered_index_entries(
    root: Path, markdown_files: list[Path], index_from: Path | None
) -> list[Path]:
    markdown_set = set(markdown_files)
    ordered: list[Path] = []

    if index_from:
        for line in index_from.read_text(encoding="utf-8").splitlines():
            entry = line.strip()
            if not entry or entry.startswith("#"):
                continue
            path = resolve_index_entry(root, Path(entry))
            if path in markdown_set and path not in ordered:
                ordered.append(path)

    for markdown_path in markdown_files:
        if markdown_path not in ordered:
            ordered.append(markdown_path)

    return ordered


def resolve_index_entry(root: Path, entry: Path) -> Path:
    if entry.is_absolute():
        return entry.resolve()

    cwd_candidate = (Path.cwd() / entry).resolve()
    if cwd_candidate.exists():
        return cwd_candidate

    return (root / entry).resolve()


def render_index(
    markdown_files: list[Path], root: Path, output_dir: Path, index_path: Path
) -> str:
    items: list[str] = []
    for markdown_path in markdown_files:
        html_path = html_output_path(markdown_path, root, output_dir)
        href = os.path.relpath(html_path, start=index_path.parent)
        rel_path = markdown_path.relative_to(root)
        title = extract_title(markdown_path) or str(rel_path)
        items.append(
            "<li>"
            f'<a href="{html.escape(href, quote=True)}">{html.escape(title)}</a>'
            f'<span>{html.escape(str(rel_path))}</span>'
            "</li>"
        )
    items_html = "\n".join(items)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="{html.escape(AUTHOR_NAME)}">
<title>Reading HTML Index</title>
<style>
:root {{
  color-scheme: light;
  --bg: #f8fafc;
  --fg: #0f172a;
  --muted: #475569;
  --border: #cbd5e1;
  --link: #0f766e;
}}
body {{
  margin: 0;
  background: var(--bg);
  color: var(--fg);
  font: 16px/1.65 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}}
main {{
  max-width: 980px;
  margin: 0 auto;
  padding: 40px 24px 72px;
}}
h1 {{
  font-size: 2.3rem;
  line-height: 1.2;
  margin: 0 0 0.5rem;
}}
p {{
  color: var(--muted);
  margin: 0 0 2rem;
}}
ol {{
  border-top: 1px solid var(--border);
  list-style-position: inside;
  margin: 0;
  padding: 0;
}}
li {{
  border-bottom: 1px solid var(--border);
  padding: 0.85rem 0;
}}
a {{
  color: var(--link);
  font-weight: 650;
  text-decoration-thickness: 0.08em;
  text-underline-offset: 0.18em;
}}
span {{
  color: var(--muted);
  display: block;
  font-size: 0.9rem;
  margin-top: 0.15rem;
}}
@media (max-width: 680px) {{
  main {{
    padding: 24px 16px 56px;
  }}
  h1 {{
    font-size: 1.85rem;
  }}
}}
</style>
</head>
<body>
<main>
<h1>Reading HTML Index</h1>
<p>Generated local reading copies from Markdown source.</p>
<ol>
{items_html}
</ol>
</main>
</body>
</html>
"""


def extract_title(markdown_path: Path) -> str:
    for line in markdown_path.read_text(encoding="utf-8").splitlines():
        heading_match = HEADING_RE.match(line)
        if heading_match and len(heading_match.group(1)) == 1:
            return strip_markdown(heading_match.group(2))
    return ""


def render_document(markdown_path: Path, root: Path) -> str:
    markdown = markdown_path.read_text(encoding="utf-8")
    body, title, has_mermaid = render_markdown(markdown, markdown_path, root)
    rel_path = markdown_path.relative_to(root)
    page_title = title or str(rel_path)
    mermaid_script = ""
    if has_mermaid:
        mermaid_script = """
<script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
<script>
if (window.mermaid) {
  mermaid.initialize({ startOnLoad: true, securityLevel: "loose" });
}
</script>"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="{html.escape(AUTHOR_NAME)}">
<title>{html.escape(page_title)}</title>
<style>
:root {{
  color-scheme: light;
  --bg: #f8fafc;
  --fg: #0f172a;
  --muted: #475569;
  --border: #cbd5e1;
  --soft: #e2e8f0;
  --code-bg: #0f172a;
  --code-fg: #e2e8f0;
  --link: #0f766e;
}}
body {{
  margin: 0;
  background: var(--bg);
  color: var(--fg);
  font: 16px/1.65 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}}
main {{
  max-width: 980px;
  margin: 0 auto;
  padding: 40px 24px 72px;
}}
.source {{
  color: var(--muted);
  font-size: 0.9rem;
  margin-bottom: 28px;
}}
h1, h2, h3, h4, h5, h6 {{
  line-height: 1.25;
  margin: 1.8em 0 0.6em;
}}
h1 {{
  margin-top: 0;
  font-size: 2.3rem;
}}
h2 {{
  border-bottom: 1px solid var(--border);
  padding-bottom: 0.25rem;
}}
p, ul, ol, blockquote, table, pre {{
  margin: 0 0 1rem;
}}
ul, ol {{
  padding-left: 1.6rem;
}}
a {{
  color: var(--link);
  text-decoration-thickness: 0.08em;
  text-underline-offset: 0.18em;
}}
blockquote {{
  border-left: 4px solid var(--border);
  color: var(--muted);
  padding-left: 1rem;
}}
code {{
  background: var(--soft);
  border-radius: 4px;
  font: 0.92em ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  padding: 0.1rem 0.25rem;
}}
pre {{
  background: var(--code-bg);
  border-radius: 8px;
  color: var(--code-fg);
  overflow-x: auto;
  padding: 1rem;
}}
pre code {{
  background: transparent;
  color: inherit;
  padding: 0;
}}
pre.mermaid {{
  background: #ffffff;
  border: 1px solid var(--border);
  color: var(--fg);
}}
table {{
  border-collapse: collapse;
  display: block;
  overflow-x: auto;
  width: 100%;
}}
th, td {{
  border: 1px solid var(--border);
  padding: 0.45rem 0.65rem;
  text-align: left;
  vertical-align: top;
}}
th {{
  background: var(--soft);
}}
hr {{
  border: 0;
  border-top: 1px solid var(--border);
  margin: 2rem 0;
}}
img {{
  height: auto;
  max-width: 100%;
}}
@media (max-width: 680px) {{
  main {{
    padding: 24px 16px 56px;
  }}
  h1 {{
    font-size: 1.85rem;
  }}
}}
</style>
</head>
<body>
<main>
<div class="source">Generated local reading copy from {html.escape(str(rel_path))}</div>
{body}
</main>
{mermaid_script}
</body>
</html>
"""


def render_markdown(markdown: str, markdown_path: Path, root: Path) -> tuple[str, str, bool]:
    lines = markdown.splitlines()
    output: list[str] = []
    paragraph: list[str] = []
    quote: list[str] = []
    list_type: str | None = None
    title = ""
    has_mermaid = False
    i = 0

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            text = " ".join(line.strip() for line in paragraph)
            output.append(f"<p>{render_inline(text, markdown_path, root)}</p>")
            paragraph = []

    def flush_quote() -> None:
        nonlocal quote
        if quote:
            text = " ".join(line.strip() for line in quote)
            output.append(f"<blockquote><p>{render_inline(text, markdown_path, root)}</p></blockquote>")
            quote = []

    def close_list() -> None:
        nonlocal list_type
        if list_type:
            output.append(f"</{list_type}>")
            list_type = None

    while i < len(lines):
        line = lines[i]

        fence_match = FENCE_RE.match(line)
        if fence_match:
            flush_paragraph()
            flush_quote()
            close_list()
            language = fence_match.group(1).strip().split()[0] if fence_match.group(1).strip() else ""
            code_lines: list[str] = []
            i += 1
            while i < len(lines) and not lines[i].lstrip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            code = html.escape("\n".join(code_lines))
            if language.lower() == "mermaid":
                has_mermaid = True
                output.append(f'<pre class="mermaid">{code}</pre>')
            else:
                class_name = f' class="language-{html.escape(language)}"' if language else ""
                output.append(f"<pre><code{class_name}>{code}</code></pre>")
            i += 1
            continue

        if is_table_start(lines, i):
            flush_paragraph()
            flush_quote()
            close_list()
            table_html, i = render_table(lines, i, markdown_path, root)
            output.append(table_html)
            continue

        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            flush_quote()
            close_list()
            i += 1
            continue

        heading_match = HEADING_RE.match(line)
        if heading_match:
            flush_paragraph()
            flush_quote()
            close_list()
            level = len(heading_match.group(1))
            raw_heading = heading_match.group(2)
            if level == 1 and not title:
                title = strip_markdown(raw_heading)
            anchor = slugify(strip_markdown(raw_heading))
            output.append(
                f'<h{level} id="{anchor}">{render_inline(raw_heading, markdown_path, root)}</h{level}>'
            )
            i += 1
            continue

        if stripped in {"---", "***", "___"}:
            flush_paragraph()
            flush_quote()
            close_list()
            output.append("<hr>")
            i += 1
            continue

        if stripped.startswith(">"):
            flush_paragraph()
            close_list()
            quote.append(stripped.lstrip(">").strip())
            i += 1
            continue

        unordered_match = UNORDERED_LIST_RE.match(line)
        ordered_match = ORDERED_LIST_RE.match(line)
        if unordered_match or ordered_match:
            flush_paragraph()
            flush_quote()
            wanted_list_type = "ul" if unordered_match else "ol"
            if list_type != wanted_list_type:
                close_list()
                list_type = wanted_list_type
                output.append(f"<{list_type}>")
            item = unordered_match.group(1) if unordered_match else ordered_match.group(1)
            output.append(f"<li>{render_inline(item, markdown_path, root)}</li>")
            i += 1
            continue

        paragraph.append(line)
        i += 1

    flush_paragraph()
    flush_quote()
    close_list()
    return "\n".join(output), title, has_mermaid


def is_table_start(lines: list[str], index: int) -> bool:
    if index + 1 >= len(lines):
        return False
    return "|" in lines[index] and bool(TABLE_DIVIDER_RE.match(lines[index + 1]))


def render_table(lines: list[str], index: int, markdown_path: Path, root: Path) -> tuple[str, int]:
    headers = split_table_row(lines[index])
    index += 2
    rows: list[list[str]] = []
    while index < len(lines) and "|" in lines[index] and lines[index].strip():
        rows.append(split_table_row(lines[index]))
        index += 1

    html_rows = ["<table>", "<thead>", "<tr>"]
    for header in headers:
        html_rows.append(f"<th>{render_inline(header, markdown_path, root)}</th>")
    html_rows.extend(["</tr>", "</thead>", "<tbody>"])
    for row in rows:
        html_rows.append("<tr>")
        for cell in row:
            html_rows.append(f"<td>{render_inline(cell, markdown_path, root)}</td>")
        html_rows.append("</tr>")
    html_rows.extend(["</tbody>", "</table>"])
    return "\n".join(html_rows), index


def split_table_row(row: str) -> list[str]:
    row = row.strip()
    if row.startswith("|"):
        row = row[1:]
    if row.endswith("|"):
        row = row[:-1]
    return [cell.strip() for cell in row.split("|")]


def render_inline(text: str, markdown_path: Path, root: Path) -> str:
    parts = INLINE_CODE_RE.split(text)
    rendered: list[str] = []
    for index, part in enumerate(parts):
        if index % 2:
            rendered.append(f"<code>{html.escape(part)}</code>")
        else:
            rendered.append(render_links_and_emphasis(part, markdown_path, root))
    return "".join(rendered)


def render_links_and_emphasis(text: str, markdown_path: Path, root: Path) -> str:
    rendered: list[str] = []
    cursor = 0
    for match in LINK_RE.finditer(text):
        rendered.append(render_emphasis(text[cursor : match.start()]))
        is_image, label, href = match.groups()
        rewritten_href = rewrite_href(href, markdown_path, root)
        if is_image:
            rendered.append(
                f'<img src="{html.escape(rewritten_href, quote=True)}" alt="{html.escape(label, quote=True)}">'
            )
        else:
            # Keep link labels literal so filenames such as `oci_generative_ai.py`
            # are not treated as emphasis by the lightweight renderer.
            rendered_label = html.escape(label)
            rendered.append(
                f'<a href="{html.escape(rewritten_href, quote=True)}">{rendered_label}</a>'
            )
        cursor = match.end()
    rendered.append(render_emphasis(text[cursor:]))
    return "".join(rendered)


def render_emphasis(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"__([^_]+)__", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    escaped = re.sub(r"(?<!_)_([^_]+)_(?!_)", r"<em>\1</em>", escaped)
    return escaped


def rewrite_href(href: str, markdown_path: Path, root: Path) -> str:
    if is_external_href(href):
        return href

    path_part, fragment = split_fragment(href)
    if not path_part:
        return href

    if path_part.endswith(".md"):
        path_part = path_part[:-3] + ".html"
    else:
        candidate = (markdown_path.parent / path_part).resolve()
        if candidate.is_dir() and (candidate / "README.md").exists():
            path_part = path_part.rstrip("/") + "/README.html"

    return path_part + fragment


def split_fragment(href: str) -> tuple[str, str]:
    if "#" not in href:
        return href, ""
    path_part, fragment = href.split("#", 1)
    return path_part, "#" + fragment


def is_external_href(href: str) -> bool:
    return (
        href.startswith("#")
        or href.startswith("http://")
        or href.startswith("https://")
        or href.startswith("mailto:")
        or href.startswith("tel:")
    )


def strip_markdown(text: str) -> str:
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"[*_#]", "", text)
    return text.strip()


def slugify(text: str) -> str:
    slug = text.lower()
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug.strip())
    return slug or "section"


if __name__ == "__main__":
    raise SystemExit(main())
