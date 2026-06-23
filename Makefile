BOOK_TITLE := production-ai-architecture-blueprints
BOOK_FILES := $(shell grep -v '^[[:space:]]*$$' book/book-files.txt)
BOOK_METADATA := book/metadata.yaml
BOOK_BUILD := book/build
BOOK_HTML := $(BOOK_BUILD)/html
SITE_BUILD := site
EBOOK_OUT := $(BOOK_BUILD)/ebook/$(BOOK_TITLE).epub
PRINT_OUT := $(BOOK_BUILD)/print/$(BOOK_TITLE).pdf

.PHONY: book ebook print proof book-html docs-html html clean-book clean-html check-pandoc check-xelatex

book: ebook print

html: book-html docs-html

book-html:
	python3 tools/generate_reading_html.py --root book --output-dir $(BOOK_HTML) --index-from book/book-files.txt .

docs-html:
	python3 tools/generate_reading_html.py --output-dir $(SITE_BUILD) README.md docs examples

ebook: check-pandoc
	mkdir -p $(BOOK_BUILD)/ebook
	pandoc $(BOOK_FILES) \
		--metadata-file=$(BOOK_METADATA) \
		--toc \
		--css=book/styles/ebook.css \
		-o $(EBOOK_OUT)

print: check-pandoc check-xelatex
	mkdir -p $(BOOK_BUILD)/print
	pandoc $(BOOK_FILES) \
		--metadata-file=$(BOOK_METADATA) \
		--toc \
		--pdf-engine=xelatex \
		--template=book/styles/print.tex \
		-o $(PRINT_OUT)

proof: book
	@echo "Generated $(EBOOK_OUT)"
	@echo "Generated $(PRINT_OUT)"
	@echo "Next: validate EPUB with Kindle Previewer and inspect print PDF with KDP Previewer."

check-pandoc:
	@command -v pandoc >/dev/null || { echo "pandoc is required. Install Pandoc before building book outputs."; exit 1; }

check-xelatex:
	@command -v xelatex >/dev/null || { echo "xelatex is required for print PDF. Install a TeX distribution before running make print."; exit 1; }

clean-book:
	rm -rf $(BOOK_BUILD)

clean-html:
	rm -rf $(BOOK_HTML) $(SITE_BUILD)
