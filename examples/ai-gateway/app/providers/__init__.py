"""Provider adapters exposed to the gateway service.

Purpose: keep provider imports stable so `service.py` can depend on the package
interface instead of individual module paths.
"""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from .base import ModelProvider, ProviderError
from .mock import MockProvider

__all__ = ["ModelProvider", "MockProvider", "ProviderError"]
