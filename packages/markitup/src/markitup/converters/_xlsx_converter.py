"""
XLSX converter for markitup
"""
from typing import Any, Optional
from .._base import MarkItUpConverter, MarkItUpConverterResult
from .._exceptions import MissingDependencyException, MISSING_DEPENDENCY_MESSAGE

_dependency_exc: Optional[Exception] = None
try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.cell.text import InlineFont
    from openpyxl.cell.rich_text import CellRichText, TextBlock
except ImportError as e:
    _dependency_exc = e
    openpyxl = None


class XlsxConverter(MarkItUpConverter):
    """Convert Markdown tables to Excel (XLSX)."""

    SUPPORTED_FORMATS = ["xlsx"]

    # Pre-built inline fonts for reuse
    FONT_PLAIN = InlineFont()
    FONT_BOLD = InlineFont(b=True)
    FONT_ITALIC = InlineFont(i=True)
    FONT_BOLD_ITALIC = InlineFont(b=True, i=True)
    FONT_CODE = InlineFont(color="CC0000")

    def convert(
        self,
        markdown_text: str,
        **kwargs: Any,
    ) -> MarkItUpConverterResult:
        if openpyxl is None:
            raise MissingDependencyException(
                MISSING_DEPENDENCY_MESSAGE.format(
                    converter="XlsxConverter",
                    extension=".xlsx",
                    feature="xlsx",
                )
            ) from _dependency_exc

        wb = openpyxl.Workbook()
        if "Sheet" in wb.sheetnames:
            wb.remove(wb["Sheet"])

        tables = self._extract_tables(markdown_text)

        # Always create a "Content" sheet with full markdown (rich text)
        ws = wb.create_sheet(title="Content")
        self._write_full_content(ws, markdown_text)

        # Create one sheet per table
        if tables:
            for idx, table_data in enumerate(tables):
                sheet_name = f"Table_{idx + 1}"
                ws = wb.create_sheet(title=sheet_name[:31])
                self._write_table_to_sheet(ws, table_data)

        import io
        buf = io.BytesIO()
        wb.save(buf)
        buf.seek(0)
        xlsx_bytes = buf.read()

        return MarkItUpConverterResult(
            content=xlsx_bytes,
            text=markdown_text,
        )

    def _extract_tables(self, markdown: str) -> list:
        """Extract all Markdown tables from text."""
        import re
        tables = []
        lines = markdown.strip().split("\n")
        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if "|" in line and not line.startswith("|"):
                i += 1
                continue
            if "|" in line and line.startswith("|"):
                if i + 1 < len(lines) and re.match(r"^\|[\s\-\|:]+\|$", lines[i + 1].strip()):
                    table_rows = []
                    j = i
                    while j < len(lines) and "|" in lines[j]:
                        if not re.match(r"^\|[\s\-\|:]+\|$", lines[j].strip()):
                            row = [c.strip() for c in lines[j].split("|") if c.strip() != ""]
                            if row:
                                table_rows.append(row)
                        j += 1
                    if table_rows:
                        tables.append(table_rows)
                    i = j
                    continue
            i += 1
        return tables

    def _write_table_to_sheet(self, ws, table_rows: list):
        """Write a table to a worksheet with rich text (bold/italic/code)."""
        if not table_rows:
            return

        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        thin_border = Border(
            left=Side(style="thin"), right=Side(style="thin"),
            top=Side(style="thin"), bottom=Side(style="thin"),
        )
        center = Alignment(horizontal="center", vertical="center")

        for row_idx, row in enumerate(table_rows):
            for col_idx, cell_value in enumerate(row):
                cell = ws.cell(row=row_idx + 1, column=col_idx + 1)
                cell.value = self._make_rich_text(cell_value)
                cell.border = thin_border
                cell.alignment = center
                if row_idx == 0:
                    cell.fill = header_fill
                    cell.font = Font(bold=True, color="FFFFFF")
                elif row_idx % 2 == 0:
                    cell.fill = PatternFill(
                        start_color="D9E2F3", end_color="D9E2F3", fill_type="solid"
                    )

        # Auto-adjust column widths
        for col in ws.columns:
            max_length = 0
            col_letter = col[0].column_letter
            for cell in col:
                try:
                    val = cell.value
                    if val:
                        text = "".join(
                            t.text if isinstance(t, TextBlock) else str(t)
                            for t in val
                        ) if isinstance(val, CellRichText) else str(val)
                        max_length = max(max_length, len(text))
                except Exception:
                    pass
            ws.column_dimensions[col_letter].width = min(max_length + 2, 50)

    def _write_full_content(self, ws, markdown: str):
        """Write all content as rows if no tables found, with rich text."""
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")

        ws.cell(row=1, column=1, value="Line #").font = header_font
        ws.cell(row=1, column=1).fill = header_fill
        ws.cell(row=1, column=2, value="Content").font = header_font
        ws.cell(row=1, column=2).fill = header_fill
        ws.column_dimensions["A"].width = 8
        ws.column_dimensions["B"].width = 80

        lines = markdown.strip().split("\n")
        for idx, line in enumerate(lines):
            ws.cell(row=idx + 2, column=1, value=idx + 1)
            ws.cell(row=idx + 2, column=2, value=self._make_rich_text(line))

    def _make_rich_text(self, text: str) -> CellRichText:
        """
        Parse Markdown inline syntax and return openpyxl CellRichText.
        Handles: **bold**, __bold__, *italic*, _italic_, `code`, ~~strikethrough~~
        """
        import re

        if not text:
            return CellRichText("")

        pattern = re.compile(
            r"(\*\*\*(.+?)\*\*\*)|"   # ***bold+italic***
            r"(\*\*(.+?)\*\*)|"        # **bold**
            r"__(.+?)__|"              # __bold__
            r"(\*(.+?)\*)|"            # *italic*
            r"_(.+?)_|"                # _italic_
            r"(~~(.+?)~~)|"            # ~~strikethrough~~
            r"(`[^`]+`)"               # `code`
        )

        parts = []
        last_end = 0

        for match in pattern.finditer(text):
            if match.start() > last_end:
                parts.append(text[last_end : match.start()])

            bold = italic = code = False
            content = ""

            if match.group(1):       # ***bold+italic***
                bold, italic = True, True
                content = match.group(2)
            elif match.group(3):     # **bold**
                bold = True
                content = match.group(4)
            elif match.group(5):     # __bold__
                bold = True
                content = match.group(5)
            elif match.group(6):     # *italic*
                italic = True
                content = match.group(7)
            elif match.group(8):     # _italic_
                italic = True
                content = match.group(8)
            elif match.group(9):     # ~~strikethrough~~
                content = match.group(10)
            elif match.group(11):    # `code`
                code = True
                content = match.group(11)[1:-1]

            if content:
                if code:
                    font = self.FONT_CODE
                elif bold and italic:
                    font = self.FONT_BOLD_ITALIC
                elif bold:
                    font = self.FONT_BOLD
                elif italic:
                    font = self.FONT_ITALIC
                else:
                    font = self.FONT_PLAIN
                parts.append(TextBlock(font, content))

            last_end = match.end()

        if last_end < len(text):
            parts.append(text[last_end:])

        return CellRichText(parts) if parts else CellRichText("")
