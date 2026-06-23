"""Chunking and tokenization helpers for Enterprise Retrieval-Augmented Generation."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import Chunk, Document

TOKEN_RE = re.compile(r"[a-z0-9]+")
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+")


def tokenize(text: str) -> set[str]:
    """Create deterministic lowercase tokens for simple retrieval scoring."""

    # Example:
    #   text = "Password reset requires identity verification."
    #   tokens = {"password", "reset", "requires", "identity", "verification"}
    #
    # The retrieval index later compares these chunk tokens with query tokens.
    return set(TOKEN_RE.findall(text.lower()))


def chunk_document(document: Document) -> list[Chunk]:
    """Sequence 03-04: split a document into reviewable chunks.

    Production systems usually tune chunk size by document type. This MVP
    (minimum viable product) uses sentence-like chunks so permission, citation,
    and conflict behavior are easy to verify in tests.
    """

    # Split the document into sentence-like chunks.
    #
    # Example:
    #   "First sentence. Second sentence."
    #   -> ["First sentence.", "Second sentence."]
    #
    # Sentence-like chunks make citations readable and let tests validate source
    # filtering without a vector database.
    sentences = [part.strip() for part in SENTENCE_RE.split(document.text) if part.strip()]

    # If the document text has no sentence separator, keep the whole text as one
    # chunk. This avoids returning an empty chunk list for short documents.
    if not sentences:
        sentences = [document.text.strip()]

    # Each chunk inherits Access Control List groups, metadata, freshness, and
    # source Uniform Resource Identifier from the document so retrieval can
    # enforce source controls later.
    #
    # Example:
    #   document.doc_id = "refund"
    #   first sentence -> chunk_id "refund_chunk_01"
    #   document.metadata {"department": "support"} is copied to the chunk
    return [
        Chunk(
            chunk_id=f"{document.doc_id}_chunk_{index:02d}",
            doc_id=document.doc_id,
            title=document.title,
            text=sentence,
            acl_groups=list(document.acl_groups),
            metadata=dict(document.metadata),
            updated_at=document.updated_at,
            source_uri=document.source_uri,
            tokens=tokenize(sentence),
        )
        for index, sentence in enumerate(sentences, start=1)
    ]
