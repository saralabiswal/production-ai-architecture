"""Product retrieval for e-commerce search."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .catalog import ProductCatalog
from .schemas import SearchHit, SearchRequest
from .text import tokenize


class ProductRetriever:
    """Find products whose catalog terms overlap the user query."""

    def __init__(self, catalog: ProductCatalog) -> None:
        self.catalog = catalog

    def retrieve(self, request: SearchRequest) -> list[SearchHit]:
        """Sequence 03: retrieve candidate products with simple lexical scoring."""

        query_terms = tokenize(request.query)
        hits: list[SearchHit] = []
        for product in self.catalog.products:
            if request.category_filter and product.category != request.category_filter:
                continue
            product_terms = self.catalog.searchable_terms(product)
            overlap = query_terms & product_terms
            if not overlap:
                continue
            hits.append(SearchHit(product=product, score=len(overlap), reason_codes=[f"matched:{term}" for term in sorted(overlap)]))
        return hits
