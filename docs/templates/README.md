# Authoring Templates

## Author

| Field | Value |
| --- | --- |
| Name | Sarala Biswal |
| Role | Author / Maintainer |
| LinkedIn | https://www.linkedin.com/in/saralabiswal |
| GitHub | https://github.com/saralabiswal |

Use these templates when adding new repository material.

| Template | Purpose |
| --- | --- |
| [Author Template](author-template.md) | Standard author, contributor, and citation blocks. |
| [Blueprint Template](blueprint-template.md) | Full architecture blueprint structure. |
| [Example Template](example-template.md) | Runnable example or lab structure. |
| [Diagram Package Template](diagram-package/) | Required diagram package files and quality bar. |

## Usage

- Start with the blueprint template for `docs/blueprints/`.
- Start with the example template for `examples/<example>/` or `examples/<example>/labs/<lab>/`.
- Use the author template when a page needs visible attribution.
- Copy the diagram package template when the architecture flow needs logical, physical, runtime, and code-calling views.
- For every lab diagram package, keep the `About` tab in `diagrams.html` and verify it with `python3 tools/check_diagram_packages.py`.
