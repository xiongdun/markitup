"""
markitup core engine
"""
import os
import sys
import io
import traceback
from dataclasses import dataclass
from typing import Any, List, Optional, Union, BinaryIO
from pathlib import Path

from ._base import MarkItUpConverterResult
from ._exceptions import UnsupportedFormatException, MISSING_DEPENDENCY_MESSAGE


# Supported output formats
OUTPUT_FORMATS = {
    "html": "HTML",
    "pdf": "PDF",
    "docx": "Word (DOCX)",
    "pptx": "PowerPoint (PPTX)",
    "xlsx": "Excel (XLSX)",
    "png": "Image (PNG)",
    "jpg": "Image (JPG)",
    "jpeg": "Image (JPEG)",
}


class MarkItUp:
    """
    MarkItUp: Convert Markdown to various document formats.
    Inspired by microsoft/markitdown architecture.
    """

    def __init__(self, **kwargs):
        self._converters: List[Any] = []
        self._html_converter = None
        self._pdf_converter = None
        self._docx_converter = None
        self._pptx_converter = None
        self._xlsx_converter = None
        self._image_converter = None

        # Enable built-in converters
        self.enable_builtins(**kwargs)

    def enable_builtins(self, **kwargs):
        """Register all built-in output converters."""
        # HTML
        try:
            from .converters._html_converter import HtmlConverter
            self._html_converter = HtmlConverter()
            self._converters.append(self._html_converter)
        except ImportError:
            pass

        # PDF
        try:
            from .converters._pdf_converter import PdfConverter
            self._pdf_converter = PdfConverter()
            self._converters.append(self._pdf_converter)
        except ImportError:
            pass

        # DOCX
        try:
            from .converters._docx_converter import DocxConverter
            self._docx_converter = DocxConverter()
            self._converters.append(self._docx_converter)
        except ImportError:
            pass

        # PPTX
        try:
            from .converters._pptx_converter import PptxConverter
            self._pptx_converter = PptxConverter()
            self._converters.append(self._pptx_converter)
        except ImportError:
            pass

        # XLSX
        try:
            from .converters._xlsx_converter import XlsxConverter
            self._xlsx_converter = XlsxConverter()
            self._converters.append(self._xlsx_converter)
        except ImportError:
            pass

        # Image
        try:
            from .converters._image_converter import ImageConverter
            self._image_converter = ImageConverter()
            self._converters.append(self._image_converter)
        except ImportError:
            pass

    def convert(
        self,
        source: Union[str, Path, BinaryIO],
        output_format: str,
        **kwargs,
    ) -> MarkItUpConverterResult:
        """
        Convert Markdown to the specified output format.

        Args:
            source: Markdown text (str/Path) or a file-like object
            output_format: Target format (html, pdf, docx, pptx, xlsx, png, jpg)
            **kwargs: Additional options passed to the converter

        Returns:
            MarkItUpConverterResult: Contains the converted output
        """
        # Read Markdown content
        if isinstance(source, (str, Path)):
            if os.path.isfile(source):
                with open(source, "r", encoding="utf-8") as f:
                    markdown_text = f.read()
                kwargs.setdefault("source_path", str(source))
            else:
                markdown_text = str(source)
        elif hasattr(source, "read"):
            markdown_text = source.read()
            if isinstance(markdown_text, bytes):
                markdown_text = markdown_text.decode("utf-8")
        else:
            raise TypeError(
                f"Invalid source type: {type(source)}. "
                "Expected str, Path, or file-like object."
            )

        # Find the right converter
        converter = self._find_converter(output_format)
        if converter is None:
            available = ", ".join(sorted(OUTPUT_FORMATS.keys()))
            raise UnsupportedFormatException(
                f"Unsupported output format: '{output_format}'. "
                f"Available formats: {available}"
            )

        return converter.convert(markdown_text, **kwargs)

    def convert_file(
        self,
        input_path: Union[str, Path],
        output_path: Union[str, Path],
        output_format: Optional[str] = None,
        **kwargs,
    ) -> MarkItUpConverterResult:
        """
        Convert a Markdown file to the specified output format and save to file.

        Args:
            input_path: Path to the input Markdown file
            output_path: Path to save the output file
            output_format: Target format (auto-detected from output_path if not provided)
            **kwargs: Additional options

        Returns:
            MarkItUpConverterResult
        """
        if output_format is None:
            output_format = os.path.splitext(str(output_path))[-1].lstrip(".")

        result = self.convert(input_path, output_format, **kwargs)

        # Save to file
        if output_format in ("html", "md", "txt"):
            # Text output - write directly
            mode = "w"
            encoding = "utf-8"
            content = result.text if hasattr(result, "text") else result.content.decode("utf-8") if isinstance(result.content, bytes) else result.content
            if isinstance(content, bytes):
                content = content.decode("utf-8")
        else:
            # Binary output
            mode = "wb"
            encoding = None
            content = result.content

        with open(output_path, mode, encoding=encoding) as f:
            f.write(content)

        return result

    def _find_converter(self, output_format: str):
        """Find the converter for the given output format."""
        output_format = output_format.lower().strip()
        for converter in self._converters:
            if converter.accepts_format(output_format):
                return converter
        return None

    @property
    def available_formats(self) -> List[str]:
        """Return list of available output formats."""
        return list(OUTPUT_FORMATS.keys())
