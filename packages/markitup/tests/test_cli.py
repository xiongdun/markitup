# SPDX-FileCopyrightText: 2024-present WorkBuddy
#
# SPDX-License-Identifier: MIT
"""Tests for markitup CLI interface."""
import subprocess
import sys
import pytest
from pathlib import Path

from ._test_vectors import MINIMAL_MD, STANDARD_MD


class TestCLIHelp:
    """Test CLI --help output."""

    def test_help_flag(self):
        result = subprocess.run(
            [sys.executable, "-m", "markitup", "--help"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0
        assert "html" in result.stdout
        assert "pdf" in result.stdout

    def test_version_flag(self):
        result = subprocess.run(
            [sys.executable, "-m", "markitup", "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0
        assert "0.1" in result.stdout


class TestCLIHtml:
    """Test CLI HTML output."""

    def test_html_to_file(self, tmp_path):
        input_file = tmp_path / "input.md"
        output_file = tmp_path / "output.html"
        input_file.write_text("# Test\n\nHello", encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "-m", "markitup", str(input_file),
             "-f", "html", "-o", str(output_file)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0, result.stderr
        assert output_file.exists()
        content = output_file.read_text(encoding="utf-8")
        assert "<h1" in content
        assert "Test" in content

    def test_html_stdin(self, tmp_path):
        result = subprocess.run(
            [sys.executable, "-m", "markitup", "-f", "html"],
            input="# Stdin Test\n\nContent",
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0
        assert "<h1" in result.stdout

    def test_html_unsupported_format_error(self, tmp_path):
        input_file = tmp_path / "input.md"
        input_file.write_text("# Test", encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "-m", "markitup", str(input_file),
             "-f", "not_a_format"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode != 0

    def test_missing_input_file_error(self, tmp_path):
        result = subprocess.run(
            [sys.executable, "-m", "markitup",
             str(tmp_path / "nonexistent.md"), "-f", "html"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode != 0


class TestCLIBinaryFormats:
    """Test CLI binary format outputs."""

    def test_docx_output(self, tmp_path):
        input_file = tmp_path / "input.md"
        output_file = tmp_path / "output.docx"
        input_file.write_text("# Doc Test\n\nBody text", encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "-m", "markitup", str(input_file),
             "-f", "docx", "-o", str(output_file)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0, result.stderr
        assert output_file.exists()
        assert output_file.stat().st_size > 1000

    def test_pptx_output(self, tmp_path):
        input_file = tmp_path / "input.md"
        output_file = tmp_path / "output.pptx"
        input_file.write_text("# PPT Test\n\n- Bullet 1\n- Bullet 2", encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "-m", "markitup", str(input_file),
             "-f", "pptx", "-o", str(output_file)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0, result.stderr
        assert output_file.exists()
        assert output_file.stat().st_size > 1000

    def test_xlsx_output(self, tmp_path):
        input_file = tmp_path / "input.md"
        output_file = tmp_path / "output.xlsx"
        input_file.write_text(STANDARD_MD, encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "-m", "markitup", str(input_file),
             "-f", "xlsx", "-o", str(output_file)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0, result.stderr
        assert output_file.exists()

    def test_png_output(self, tmp_path):
        input_file = tmp_path / "input.md"
        output_file = tmp_path / "output.png"
        input_file.write_text("# Image Test\n\nContent", encoding="utf-8")

        result = subprocess.run(
            [sys.executable, "-m", "markitup", str(input_file),
             "-f", "png", "-o", str(output_file)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        assert result.returncode == 0, result.stderr
        assert output_file.exists()
        assert output_file.stat().st_size > 100
