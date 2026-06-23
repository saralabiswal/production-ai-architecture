"""Optional cloud document AI adapters for the extraction lab."""
# Author: Sarala Biswal
# LinkedIn: https://www.linkedin.com/in/saralabiswal
# GitHub: https://github.com/saralabiswal


from .aws_textract import AwsTextractDocumentParser, TextractDocumentConfig
from .oci_document_understanding import OciDocumentUnderstandingParser, OciDocumentUnderstandingConfig

__all__ = [
    "AwsTextractDocumentParser",
    "TextractDocumentConfig",
    "OciDocumentUnderstandingParser",
    "OciDocumentUnderstandingConfig",
]
