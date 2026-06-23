# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal

from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIAGRAM_ROOT = ROOT / "docs" / "diagrams"


def check_diagram_viewer(path: Path) -> list[str]:
    """Return mandatory diagram-viewer requirements missing from one file."""

    html = path.read_text(encoding="utf-8")
    missing: list[str] = []

    if 'id="about"' not in html:
        missing.append('about section with id="about"')
    if 'data-tab="about"' not in html and 'data-target="about"' not in html:
        missing.append("About tab button")
    if "About This Architecture" not in html:
        missing.append("About tab heading")

    for label in ("Logical", "Physical", "Runtime", "Code"):
        if label not in html:
            missing.append(f"{label} tab or heading")

    return missing


def main() -> int:
    failures: list[tuple[Path, list[str]]] = []

    for path in sorted(DIAGRAM_ROOT.glob("*/diagrams.html")):
        missing = check_diagram_viewer(path)
        if missing:
            failures.append((path.relative_to(ROOT), missing))

    if failures:
        print("Diagram package check failed:")
        for path, missing in failures:
            print(f"- {path}")
            for item in missing:
                print(f"  - missing {item}")
        return 1

    print("Diagram package check passed: every diagrams.html includes the mandatory tabs, including About.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
