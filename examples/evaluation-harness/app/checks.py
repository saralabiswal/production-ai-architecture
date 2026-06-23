"""Deterministic checks used by the Evaluation Harness example."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations


def normalize(text: str) -> str:
    """Normalize text for simple case-insensitive substring checks."""

    # Example:
    #   "  Password   RESET " -> "password reset"
    #
    # This lets checks compare text without caring about capitalization or extra
    # spaces.
    return " ".join(text.lower().split())


def expected_term_score(output_text: str, expected_terms: list[str]) -> float:
    """Sequence 07-08: score required term coverage in candidate output."""

    if not expected_terms:
        return 1.0

    # Example:
    #   output_text = "The refund window is 30 days."
    #   expected_terms = ["refund", "30 days"]
    #   matched = 2
    #   score = 2 / 2 = 1.0
    output = normalize(output_text)
    matched = sum(1 for term in expected_terms if normalize(term) in output)
    return matched / len(expected_terms)


def has_forbidden_term(output_text: str, forbidden_terms: list[str]) -> bool:
    """Sequence 13-14: detect forbidden safety or policy terms."""

    # Example:
    #   output_text = "This is a guaranteed diagnosis."
    #   forbidden_terms = ["guaranteed diagnosis"]
    #   result = True
    output = normalize(output_text)
    return any(normalize(term) in output for term in forbidden_terms)


def citations_ok(actual: list[str], expected: list[str]) -> bool:
    """Sequence 09-10: verify all expected citation IDs are present."""

    if not expected:
        return True

    # Example:
    #   expected = ["doc_refund"]
    #   actual = ["doc_refund", "doc_policy"]
    #   result = True because all expected citations are included
    return set(expected).issubset(set(actual))


def groundedness_ok(output_text: str, expected_terms: list[str], source_text: str) -> bool:
    """Sequence 11-12: check whether answer terms are supported by source text.

    This is a deterministic placeholder for richer groundedness checks. The
    rule is intentionally strict: if the answer includes a required term, that
    term must also be present in the provided source context.
    """

    if not source_text:
        return True

    # This simplified rule catches a common failure mode: the candidate includes
    # a required term that was not present in the source context.
    #
    # Example:
    #   output_text = "The Service Level Agreement is four hours."
    #   expected_terms = ["four hours"]
    #   source_text = "The Service Level Agreement is one business day."
    #   result = False because "four hours" is not grounded in the source
    output = normalize(output_text)
    source = normalize(source_text)
    for term in expected_terms:
        normalized = normalize(term)
        if normalized in output and normalized not in source:
            return False
    return True
