# SPDX-FileCopyrightText: 2024-present WorkBuddy
#
# SPDX-License-Identifier: MIT
"""Tests for markitup core module (API + CLI)."""
import pytest
from pathlib import Path

from markitup import MarkItUp, __version__
from markitup._markitup import OUTPUT_FORMATS
from markitup._exceptions import UnsupportedFormatException

from ._test_vectors import MINIMAL_MD, STANDARD_MD, COMPLEX_MD


class TestMarkItUpCore:
    """Test the MarkItUp core class."""

    def test_version(self):
        assert __version__ is not None
        assert isinstance(__version__, str)

    def test_available_formats(self):
        mu = MarkItUp()
        formats = mu.available_formats
        assert isinstance(formats, list)
        assert "html" in formats
        assert "pdf" in formats
        assert "docx" in formats
        assert "pptx" in formats
        assert "xlsx" in formats
        assert "png" in formats

    def test_convert_html_minimal(self, minimal_md):
        mu = MarkItUp()
        result = mu.convert(minimal_md, "html")
        assert "<h1" in result.content
        assert "Hello World" in result.content
        assert "**test**" not in result.content  # bold should be rendered

    def test_convert_html_standard(self, standard_md):
        mu = MarkItUp()
        result = mu.convert(standard_md, "html")
        assert "<h1" in result.content
        assert "<blockquote>" in result.content
        assert "<table>" in result.content
        assert "Feature A" in result.content

    def test_convert_html_complex(self, complex_md):
        mu = MarkItUp()
        result = mu.convert(complex_md, "html")
        assert "<h1" in result.content
        assert "<h2" in result.content
        assert "<h3" in result.content
        assert "<h4" in result.content
        assert "<blockquote>" in result.content
        assert "<table>" in result.content
        assert "<code>" in result.content

    def test_convert_unsupported_format(self):
        mu = MarkItUp()
        with pytest.raises(UnsupportedFormatException):
            mu.convert("# Test", "unsupported_format")

    def test_convert_file_html(self, sample_md_file):
        mu = MarkItUp()
        output = sample_md_file.parent / "output.html"
        result = mu.convert_file(
            input_path=str(sample_md_file),
            output_path=str(output),
            output_format="html",
        )
        assert output.exists()
        content = output.read_text(encoding="utf-8")
        assert "<h1" in content

    def test_convert_docx_returns_bytes(self, minimal_md):
        mu = MarkItUp()
        result = mu.convert(minimal_md, "docx")
        assert isinstance(result.content, bytes)
        assert len(result.content) > 0

    def test_convert_pptx_returns_bytes(self, minimal_md):
        mu = MarkItUp()
        result = mu.convert(minimal_md, "pptx")
        assert isinstance(result.content, bytes)
        assert len(result.content) > 0

    def test_convert_xlsx_returns_bytes(self, standard_md):
        mu = MarkItUp()
        result = mu.convert(standard_md, "xlsx")
        assert isinstance(result.content, bytes)
        assert len(result.content) > 0

    def test_convert_png_returns_bytes(self, minimal_md):
        mu = MarkItUp()
        result = mu.convert(minimal_md, "png")
        assert isinstance(result.content, bytes)
        assert len(result.content) > 0

    def test_convert_jpg_returns_bytes(self, minimal_md):
        mu = MarkItUp()
        result = mu.convert(minimal_md, "jpg")
        assert isinstance(result.content, bytes)
        assert len(result.content) > 0

    def test_convert_format_case_insensitive(self, minimal_md):
        mu = MarkItUp()
        # Should work regardless of case
        result_upper = mu.convert(minimal_md, "HTML")
        result_lower = mu.convert(minimal_md, "html")
        assert result_upper.content == result_lower.content

    def test_convert_from_pathlib_path(self, sample_md_file):
        mu = MarkItUp()
        result = mu.convert(sample_md_file, "html")
        assert "<h1" in result.content


class TestMarkItUpResult:
    """Test MarkItUpConverterResult."""

    def test_result_has_content(self, minimal_md):
        mu = MarkItUp()
        result = mu.convert(minimal_md, "html")
        assert hasattr(result, "content")
        assert hasattr(result, "text")
        assert result.content is not None

    def test_result_title_detected(self):
        mu = MarkItUp()
        result = mu.convert("# My Title\n\nContent", "html")
        assert result.title == "My Title"
