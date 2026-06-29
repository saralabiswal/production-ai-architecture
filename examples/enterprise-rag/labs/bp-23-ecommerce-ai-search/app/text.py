"""Tokenization helpers for deterministic product search."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

STOPWORDS = {"a", "an", "and", "for", "i", "need", "of", "the", "to", "with"}


def tokenize(text: str) -> set[str]:
    """Normalize text into comparable search terms."""

    return {token for token in re.findall(r"[a-z0-9]+", text.lower()) if token not in STOPWORDS}
