"""
HTML converter for markitup
"""
import re
from typing import Any, Optional

from .._base import MarkItUpConverter, MarkItUpConverterResult


class HtmlConverter(MarkItUpConverter):
    """Convert Markdown to HTML."""

    SUPPORTED_FORMATS = ["html", "htm"]

    DEFAULT_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <style>
        {css}
    </style>
</head>
<body>
{content}
</body>
</html>"""

    DEFAULT_CSS = """
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            max-width: 900px;
            margin: 0 auto;
            padding: 2rem;
            line-height: 1.7;
            color: #333;
        }
        h1, h2, h3, h4, h5, h6 {
            margin-top: 1.5em;
            margin-bottom: 0.5em;
            line-height: 1.3;
            color: #222;
        }
        h1 { font-size: 2.2em; border-bottom: 2px solid #e0e0e0; padding-bottom: 0.3em; }
        h2 { font-size: 1.8em; border-bottom: 1px solid #e0e0e0; padding-bottom: 0.2em; }
        h3 { font-size: 1.4em; }
        code {
            background: #f5f5f5;
            padding: 0.15em 0.4em;
            border-radius: 3px;
            font-family: "Consolas", "Monaco", monospace;
            font-size: 0.9em;
        }
        pre {
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 1em;
            border-radius: 6px;
            overflow-x: auto;
        }
        pre code {
            background: transparent;
            padding: 0;
            color: #d4d4d4;
        }
        blockquote {
            border-left: 4px solid #4caf50;
            margin: 1em 0;
            padding: 0.5em 1em;
            background: #f9f9f9;
            color: #555;
        }
        table {
            border-collapse: collapse;
            width: 100%;
            margin: 1em 0;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 0.6em 1em;
            text-align: left;
        }
        th { background: #f5f5f5; font-weight: bold; }
        img { max-width: 100%; height: auto; }
        a { color: #4caf50; }
        hr { border: none; border-top: 1px solid #ddd; margin: 2em 0; }
        strong, b { font-weight: 700; color: #111; }
        em, i { font-style: italic; }
        del { text-decoration: line-through; color: #888; }
        mark { background: #ff0; padding: 0 2px; }
        code { background: #f5f5f5; padding: 0.15em 0.4em; border-radius: 3px;
               font-family: "Consolas", "Monaco", monospace; font-size: 0.9em; }
    """

    def convert(
        self,
        markdown_text: str,
        **kwargs: Any,
    ) -> MarkItUpConverterResult:
        """
        Convert Markdown to HTML.

        Options:
            template: Custom HTML template (default uses DEFAULT_TEMPLATE)
            css: Custom CSS styles (default uses DEFAULT_CSS)
            title: Document title (auto-extracted if not provided)
        """
        import mistune

        # Extract title from first H1 if not provided
        title = kwargs.get("title")
        if title is None:
            match = re.search(r"^#\s+(.+)$", markdown_text, re.MULTILINE)
            if match:
                title = match.group(1).strip()

        # Convert Markdown to HTML
        html_content = self._markdown_to_html(markdown_text)

        # Wrap in template
        template = kwargs.get("template", self.DEFAULT_TEMPLATE)
        css = kwargs.get("css", self.DEFAULT_CSS)

        full_html = template.format(
            title=title or "MarkItUp Document",
            css=css,
            content=html_content,
        )

        return MarkItUpConverterResult(
            content=full_html,
            text=html_content,
            title=title,
        )

    def _markdown_to_html(self, markdown: str) -> str:
        """Convert Markdown to HTML using mistune."""
        import mistune

        markdown = markdown.strip()

        # Use mistune with its own HTML renderer
        # Custom renderer for better output
        renderer = mistune.create_markdown(
            renderer="html",
            plugins=[
                "strikethrough",
                "table",
                "url",
                "task_lists",
                "def_list",
                "mark",
                "spoiler",
            ],
        )
        return renderer(markdown)
