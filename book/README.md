# Book Publishing Workflow

The manuscript source lives in Markdown. Publishing outputs are generated from the same source files:

- EPUB for Kindle eBook upload.
- Print-ready PDF for paperback and hardcover interiors.

## Source Order

The file order is defined in:

```text
book/book-files.txt
```

Add new chapters to that file when they are ready to appear in generated outputs.

## Build

Install Pandoc and a TeX distribution that provides `xelatex`, then run:

```bash
make ebook
make print
```

Or generate both:

```bash
make proof
```

Outputs are written to:

```text
book/build/ebook/production-ai-architecture-blueprints.epub
book/build/print/production-ai-architecture-blueprints.pdf
```

## HTML Preview

Generate local browser reading copies without cluttering the source folders:

```bash
make book-html
```

The chapter index is written to:

```text
book/build/html/index.html
```

This HTML output is for local review. EPUB and print PDF remain the publishing outputs for Amazon KDP.

## Validation

Before uploading to Amazon KDP:

1. Validate the EPUB with Kindle Previewer.
2. Upload the print PDF to KDP Previewer and inspect trim, margins, tables, code blocks, and diagrams.
3. Order a physical proof before publication.

## Chapter Notes

Keep manuscript chapters focused on book content. Publishing metadata, copyright, author information, and output styling belong in `book/metadata.yaml`, `book/frontmatter/`, `book/backmatter/`, and `book/styles/`.
