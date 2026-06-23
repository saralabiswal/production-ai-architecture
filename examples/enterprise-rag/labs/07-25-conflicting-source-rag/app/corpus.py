"""Small source corpus with intentional agreement and conflict."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import SourceDocument


class SourceCorpus:
    """Return source documents for the lab."""

    def __init__(self) -> None:
        self.documents = [
            SourceDocument(
                document_id="doc_policy_current",
                title="Current Refund Policy",
                authority="policy",
                updated_day=30,
                text="Refund window answer: 30 days for standard orders.",
                access_groups={"support"},
            ),
            SourceDocument(
                document_id="doc_policy_legacy",
                title="Legacy Refund FAQ",
                authority="faq",
                updated_day=10,
                text="Refund window answer: 14 days for standard orders.",
                access_groups={"support"},
            ),
            SourceDocument(
                document_id="doc_shipping",
                title="Shipping Policy",
                authority="policy",
                updated_day=25,
                text="Shipping speed answer: 2 business days for express shipping.",
                access_groups={"support"},
            ),
            SourceDocument(
                document_id="doc_legal_only",
                title="Legal Hold Memo",
                authority="legal",
                updated_day=40,
                text="Refund window answer: refunds paused during legal hold.",
                access_groups={"legal"},
            ),
        ]
