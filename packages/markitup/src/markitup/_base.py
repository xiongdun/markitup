"""
markitup base converter
"""
from dataclasses import dataclass
from typing import Any, Optional, Union, BinaryIO
from abc import ABC, abstractmethod


@dataclass
class MarkItUpConverterResult:
    """The result of converting Markdown to a document format."""

    content: Union[bytes, str]
    """The converted document content (bytes for binary formats, str for text formats)."""

    text: Optional[str] = None
    """Text representation (if applicable)."""

    title: Optional[str] = None
    """Document title (if extracted from Markdown)."""

    def __init__(
        self,
        content: Union[bytes, str],
        *,
        text: Optional[str] = None,
        title: Optional[str] = None,
    ):
        self.content = content
        self.text = text if text is not None else str(content)
        self.title = title


class MarkItUpConverter(ABC):
    """Abstract base class for all MarkItUp converters."""

    # Subclasses should set this to the formats they support
    SUPPORTED_FORMATS: list[str] = []

    @classmethod
    def accepts_format(cls, output_format: str) -> bool:
        """
        Check if this converter supports the given output format.

        Args:
            output_format: The target format (e.g., 'html', 'pdf')

        Returns:
            True if this converter can handle the format
        """
        return output_format.lower() in [f.lower() for f in cls.SUPPORTED_FORMATS]

    def convert(
        self,
        markdown_text: str,
        **kwargs: Any,
    ) -> MarkItUpConverterResult:
        """
        Convert Markdown text to the target format.

        Args:
            markdown_text: The Markdown source text
            **kwargs: Additional converter-specific options

        Returns:
            MarkItUpConverterResult containing the converted content
        """
        raise NotImplementedError("Subclasses must implement convert()")
