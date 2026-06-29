"""Text helpers for deterministic retrieval and claim extraction."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

STOPWORDS = {"a", "an", "and", "is", "of", "the", "to", "what", "when"}


def tokenize(text: str) -> set[str]:
    """Normalize text into terms for testable retrieval."""

    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if token not in STOPWORDS}


def extract_claim(text: str) -> str:
    """Extract the value after `answer:` as a simple claim.

    Production systems would use structured extraction or model-assisted claim
    parsing. The lab uses a marker so conflict behavior is easy to inspect.
    """

    marker = "answer:"
    lower = text.lower()
    if marker not in lower:
        return text.strip()
    start = lower.index(marker) + len(marker)
    return text[start:].strip(" .")
