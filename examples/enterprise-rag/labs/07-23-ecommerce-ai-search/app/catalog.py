"""Small product catalog used by the search lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from __future__ import annotations

from .schemas import Product
from .text import tokenize


class ProductCatalog:
    """Return searchable product records."""

    def __init__(self) -> None:
        self.products = [
            Product(
                product_id="p_laptop_1",
                title="Lightweight Python Developer Laptop",
                category="laptops",
                description="Portable laptop with 32GB memory, long battery, and Linux support.",
                price_cents=149900,
                in_stock=True,
                tags={"developer", "python", "portable"},
            ),
            Product(
                product_id="p_laptop_2",
                title="Gaming Laptop",
                category="laptops",
                description="High performance graphics laptop for games and rendering.",
                price_cents=189900,
                in_stock=False,
                tags={"gaming", "graphics"},
            ),
            Product(
                product_id="p_headphones_1",
                title="Noise Cancelling Headphones",
                category="audio",
                description="Wireless headphones with long battery life and travel case.",
                price_cents=29900,
                in_stock=True,
                tags={"travel", "wireless", "noise"},
            ),
            Product(
                product_id="p_keyboard_1",
                title="Mechanical Keyboard",
                category="accessories",
                description="Compact keyboard with quiet switches for coding.",
                price_cents=12900,
                in_stock=True,
                tags={"developer", "keyboard", "quiet"},
            ),
        ]

    def searchable_terms(self, product: Product) -> set[str]:
        """Return title, description, category, and tags as retrieval terms."""

        return tokenize(f"{product.title} {product.description} {product.category}") | set(product.tags)
