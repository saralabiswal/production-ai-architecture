"""Tenant-branded response composer."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import ChatRequest, KnowledgeArticle, TenantConfig


class TenantResponder:
    """Compose a response using tenant config and tenant-scoped articles."""

    def compose(self, request: ChatRequest, config: TenantConfig, articles: list[KnowledgeArticle]) -> str:
        """Sequence 06: answer without crossing tenant boundaries."""

        if not articles:
            return f"{config.display_name}: I do not have tenant-approved knowledge for '{request.message}'."
        snippets = "; ".join(article.body for article in articles[:2])
        return f"{config.display_name}: {snippets}"
