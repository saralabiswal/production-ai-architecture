"""Approved legal playbook retrieval."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import PlaybookRule


class LegalPlaybook:
    """Return approved review guidance for clause types."""

    def rules_for(self, clause_types: list[str]) -> list[PlaybookRule]:
        """Sequence 05: retrieve playbook rules for extracted clauses."""

        rules = [
            PlaybookRule("liability_cap_rule", "liability_cap", "Flag unlimited or excessive liability.", ["unlimited", "uncapped"]),
            PlaybookRule("termination_rule", "termination", "Flag termination periods shorter than 30 days.", ["immediate", "for convenience"]),
            PlaybookRule("law_rule", "governing_law", "Flag unsupported governing law jurisdictions.", ["unknown"]),
            PlaybookRule("data_rule", "data_processing", "Flag missing data processing safeguards.", ["no security", "no audit"]),
        ]
        wanted = set(clause_types)
        return [rule for rule in rules if rule.clause_type in wanted]
