"""Clause extraction for legal documents."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

import re

from .schemas import Clause, LegalDocument


class ClauseExtractor:
    """Extract known clause types from contract text."""

    def extract(self, document: LegalDocument) -> list[Clause]:
        """Sequence 04: extract reviewable clauses with evidence."""

        patterns = {
            "liability_cap": r"Liability Cap:\s*([^.;]+)",
            "termination": r"Termination:\s*([^.;]+)",
            "governing_law": r"Governing Law:\s*([^.;]+)",
            "data_processing": r"Data Processing:\s*([^.;]+)",
        }
        clauses: list[Clause] = []
        for clause_type, pattern in patterns.items():
            match = re.search(pattern, document.body, flags=re.IGNORECASE)
            if match:
                clauses.append(Clause(clause_type, match.group(1).strip(), 0.9))
        return clauses
