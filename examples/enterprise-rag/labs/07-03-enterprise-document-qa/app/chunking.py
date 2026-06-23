"""Document chunking utilities for the Enterprise Document Q&A lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import DocumentChunk, EnterpriseDocument


TOKEN_RE = re.compile(r"[a-z0-9]+")
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


def tokenize(text: str) -> set[str]:
    """Sequence 03: convert text into normalized tokens.

    Purpose: the lab uses token overlap instead of embeddings so retrieval is
    deterministic and readable in tests.

    Example:
    - text = "Password reset requires approval."
    - result = {"password", "reset", "requires", "approval"}
    """

    return set(TOKEN_RE.findall(text.lower()))


def chunk_document(document: EnterpriseDocument) -> list[DocumentChunk]:
    """Sequence 02-04: split one document into searchable chunks.

    Purpose: each chunk carries the source document's Access Control List,
    classification, metadata, source Uniform Resource Identifier, and freshness.
    That is the key production lesson: source controls must travel with the
    text that enters retrieval.
    """

    chunks: list[DocumentChunk] = []

    # This sentence-like splitter is intentionally simple. Production chunking
    # usually accounts for headings, tables, page numbers, semantic boundaries,
    # and token limits.
    sentences = [part.strip() for part in SENTENCE_RE.split(document.body) if part.strip()]

    for index, sentence in enumerate(sentences, start=1):
        chunks.append(
            DocumentChunk(
                chunk_id=f"{document.doc_id}#chunk-{index}",
                doc_id=document.doc_id,
                title=document.title,
                text=sentence,
                acl_groups=list(document.acl_groups),
                source_uri=document.source_uri,
                updated_at=document.updated_at,
                classification=document.classification,
                metadata=dict(document.metadata),
                tokens=tokenize(sentence),
            )
        )

    return chunks
