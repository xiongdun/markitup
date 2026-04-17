"""
DOCX converter for markitup
"""
from typing import Any, Optional
from .._base import MarkItUpConverter, MarkItUpConverterResult
from .._exceptions import MissingDependencyException, MISSING_DEPENDENCY_MESSAGE

_dependency_exc: Optional[Exception] = None
try:
    from docx import Document
    import docx
except ImportError as e:
    _dependency_exc = e
    Document = None


class DocxConverter(MarkItUpConverter):
    """Convert Markdown to Word (DOCX)."""

    SUPPORTED_FORMATS = ["docx"]

    def convert(
        self,
        markdown_text: str,
        **kwargs: Any,
    ) -> MarkItUpConverterResult:
        if Document is None:
            raise MissingDependencyException(
                MISSING_DEPENDENCY_MESSAGE.format(
                    converter="DocxConverter",
                    extension=".docx",
                    feature="docx",
                )
            ) from _dependency_exc

        doc = Document()
        self._parse_markdown_to_docx(doc, markdown_text)

        # Save to bytes
        import io
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        docx_bytes = buf.read()

        return MarkItUpConverterResult(
            content=docx_bytes,
            text=markdown_text,
        )

    def _parse_markdown_to_docx(self, doc, markdown: str):
        """Parse Markdown text and add content to a python-docx Document."""
        import re

        lines = markdown.strip().split("\n")
        i = 0
        in_code_block = False
        code_buffer = []

        while i < len(lines):
            line = lines[i]

            # Code blocks
            if line.strip().startswith("```"):
                if not in_code_block:
                    in_code_block = True
                    code_buffer = []
                else:
                    # End of code block
                    code_text = "\n".join(code_buffer)
                    para = doc.add_paragraph()
                    para.style = doc.styles["Code"] if "Code" in doc.styles else None
                    run = para.add_run(code_text)
                    from docx.shared import Pt
                    run.font.name = "Courier New"
                    run.font.size = Pt(10)
                    in_code_block = False
                    code_buffer = []
                i += 1
                continue

            if in_code_block:
                code_buffer.append(line)
                i += 1
                continue

            # Skip empty lines
            if not line.strip():
                try:
                    doc.add_paragraph()
                except Exception:
                    pass
                i += 1
                continue

            # Tables
            if "|" in line and line.strip().startswith("|"):
                # Collect table rows
                table_rows = []
                while i < len(lines) and "|" in lines[i] and lines[i].strip().startswith("|"):
                    table_rows.append(lines[i])
                    i += 1
                if len(table_rows) >= 2:
                    self._add_table(doc, table_rows)
                continue

            # Headers
            header_match = re.match(r"^(#{1,6})\s+(.+)$", line)
            if header_match:
                level = len(header_match.group(1))
                heading_text = header_match.group(2)
                para = doc.add_heading("", level=level)
                self._add_formatted_runs(para, heading_text)
                i += 1
                continue

            # Horizontal rule
            if re.match(r"^[-*_]{3,}$", line.strip()):
                doc.add_paragraph()
                i += 1
                continue

            # Blockquotes
            if line.strip().startswith(">"):
                quote_text = line.lstrip(">").strip()
                para = doc.add_paragraph()
                self._add_formatted_runs(para, quote_text)
                para_format = para.paragraph_format
                from docx.shared import Pt
                para_format.left_indent = Pt(20)
                para_format.space_before = Pt(6)
                para_format.space_after = Pt(6)
                i += 1
                continue

            # Bullet list
            bullet_match = re.match(r"^[-*+]\s+(.+)$", line)
            if bullet_match:
                bullet_items = []
                while i < len(lines) and re.match(r"^[-*+]\s+(.+)$", lines[i]):
                    bullet_items.append(re.match(r"^[-*+]\s+(.+)$", lines[i]).group(1))
                    i += 1
                for item in bullet_items:
                    para = doc.add_paragraph(style="List Bullet")
                    self._add_formatted_runs(para, item)
                continue

            # Numbered list
            numbered_match = re.match(r"^\d+\.\s+(.+)$", line)
            if numbered_match:
                numbered_items = []
                while i < len(lines) and re.match(r"^\d+\.\s+(.+)$", lines[i]):
                    numbered_items.append(re.match(r"^\d+\.\s+(.+)$", lines[i]).group(1))
                    i += 1
                for item in numbered_items:
                    para = doc.add_paragraph(style="List Number")
                    self._add_formatted_runs(para, item)
                continue

            # Regular paragraph (apply inline formatting)
            para = doc.add_paragraph()
            self._add_formatted_runs(para, line)
            i += 1

    def _add_table(self, doc, table_rows: list):
        """Add a table from Markdown table rows."""
        # Parse header
        header_cells = [c.strip() for c in table_rows[0].split("|") if c.strip()]
        num_cols = len(header_cells)

        table = doc.add_table(rows=0, cols=num_cols)
        table.style = "Table Grid"

        # Header row
        hdr_row = table.add_row()
        for j, cell_text in enumerate(header_cells):
            cell = hdr_row.cells[j]
            para = cell.paragraphs[0]
            self._add_formatted_runs(para, cell_text, default_bold=True)

        # Data rows
        for row_text in table_rows[2:]:  # Skip separator row
            cells = [c.strip() for c in row_text.split("|") if c.strip()]
            if len(cells) == num_cols:
                data_row = table.add_row()
                for j, cell_text in enumerate(cells):
                    para = data_row.cells[j].paragraphs[0]
                    self._add_formatted_runs(para, cell_text)

    def _add_formatted_runs(self, para, text: str, default_bold: bool = False):
        """
        Parse inline Markdown formatting and add runs to a paragraph.
        Handles: **bold**, __bold__, *italic*, _italic_, `code`, ~~strikethrough~~, [text](url)
        """
        import re
        from docx.shared import Pt
        from docx.oxml.ns import qn
        from docx.oxml import OxmlElement

        if not text:
            return

        # Tokenize: find all inline markers in order
        # Pattern matches: **bold**, __bold__, *italic*, _italic_, `code`, ~~del~~
        # Also handles mixed: **bold and *italic***
        pattern = re.compile(
            r"(\*\*\*(.+?)\*\*\*)|"   # ***bold+italic***
            r"(\*\*(.+?)\*\*)|"        # **bold**
            r"__(.+?)__|"              # __bold__
            r"(\*(.+?)\*)|"            # *italic*
            r"_(.+?)_|"                # _italic_
            r"(~~(.+?)~~)|"            # ~~strikethrough~~
            r"(`[^`]+`)"               # `code`
        )

        last_end = 0
        for match in pattern.finditer(text):
            # Text before this match
            if match.start() > last_end:
                run = para.add_run(text[last_end : match.start()])
                if default_bold:
                    run.bold = True

            # Determine formatting
            bold = False
            italic = False
            code = False
            strike = False
            run_text = ""

            if match.group(1):  # ***bold+italic***
                bold = True
                italic = True
                run_text = match.group(2)
            elif match.group(3):  # **bold**
                bold = True
                run_text = match.group(4)
            elif match.group(5):  # __bold__
                bold = True
                run_text = match.group(5)
            elif match.group(6):  # *italic*
                italic = True
                run_text = match.group(7)
            elif match.group(8):  # _italic_
                italic = True
                run_text = match.group(8)
            elif match.group(9):  # ~~strikethrough~~
                strike = True
                run_text = match.group(10)
            elif match.group(11):  # `code`
                code = True
                run_text = match.group(11)[1:-1]  # strip backticks

            if run_text:
                run = para.add_run(run_text)
                run.bold = True if bold or default_bold else False
                run.italic = italic
                if code:
                    run.font.name = "Courier New"
                    run.font.size = Pt(10)
                if strike:
                    # Strikethrough via XML
                    run_xml = run._r
                    strike_elem = OxmlElement("w:strike")
                    run_xml.rPr.append(strike_elem)

            last_end = match.end()

        # Remaining text
        if last_end < len(text):
            run = para.add_run(text[last_end:])
            if default_bold:
                run.bold = True
