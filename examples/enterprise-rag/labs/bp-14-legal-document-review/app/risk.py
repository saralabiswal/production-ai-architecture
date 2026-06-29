"""Legal risk analysis."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Clause, PlaybookRule, RiskFinding


class LegalRiskAnalyzer:
    """Compare clauses with playbook rules."""

    def analyze(self, clauses: list[Clause], rules: list[PlaybookRule]) -> list[RiskFinding]:
        """Sequence 06: produce risk findings for counsel review."""

        findings: list[RiskFinding] = []
        rule_by_clause = {rule.clause_type: rule for rule in rules}
        for clause in clauses:
            rule = rule_by_clause.get(clause.clause_type)
            if not rule:
                continue
            text = clause.text.lower()
            for term in rule.risk_terms:
                if term in text:
                    findings.append(
                        RiskFinding(
                            "high" if term in {"unlimited", "uncapped"} else "medium",
                            f"{clause.clause_type}_risk",
                            f"Clause contains risk term '{term}'.",
                            clause.clause_type,
                        )
                    )
        return findings
