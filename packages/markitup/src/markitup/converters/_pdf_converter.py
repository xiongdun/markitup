"""
PDF converter for markitup using Playwright
"""
from typing import Any, Optional
from .._base import MarkItUpConverter, MarkItUpConverterResult
from .._exceptions import MissingDependencyException, MISSING_DEPENDENCY_MESSAGE

_dependency_exc: Optional[Exception] = None
try:
    from playwright.sync_api import sync_playwright
except ImportError as e:
    _dependency_exc = e
    sync_playwright = None


class PdfConverter(MarkItUpConverter):
    """Convert Markdown to PDF via HTML + Playwright (Chromium)."""

    SUPPORTED_FORMATS = ["pdf"]

    def convert(
        self,
        markdown_text: str,
        **kwargs: Any,
    ) -> MarkItUpConverterResult:
        if sync_playwright is None:
            raise MissingDependencyException(
                MISSING_DEPENDENCY_MESSAGE.format(
                    converter="PdfConverter",
                    extension=".pdf",
                    feature="pdf",
                )
            ) from _dependency_exc

        # First convert to HTML
        from ._html_converter import HtmlConverter

        html_conv = HtmlConverter()
        html_result = html_conv.convert(markdown_text, **kwargs)
        html_content = html_result.content

        # Convert HTML to PDF via Playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.set_content(html_content, wait_until="networkidle")
            pdf_bytes = page.pdf(
                print_background=True,
                margin={"top": "20mm", "bottom": "20mm", "left": "15mm", "right": "15mm"},
            )
            browser.close()

        return MarkItUpConverterResult(
            content=pdf_bytes,
            text=html_result.text,
            title=html_result.title,
        )
