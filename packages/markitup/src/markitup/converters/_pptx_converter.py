"""
PPTX converter for markitup
"""
from typing import Any, Optional
from .._base import MarkItUpConverter, MarkItUpConverterResult
from .._exceptions import MissingDependencyException, MISSING_DEPENDENCY_MESSAGE

_dependency_exc: Optional[Exception] = None
try:
    from pptx import Presentation
    from pptx.util import Pt, Inches
    from pptx.dml.color import RGBColor
except ImportError as e:
    _dependency_exc = e
    Presentation = None


class PptxConverter(MarkItUpConverter):
    """Convert Markdown to PowerPoint (PPTX)."""

    SUPPORTED_FORMATS = ["pptx"]

    def convert(
        self,
        markdown_text: str,
        **kwargs: Any,
    ) -> MarkItUpConverterResult:
        if Presentation is None:
            raise MissingDependencyException(
                MISSING_DEPENDENCY_MESSAGE.format(
                    converter="PptxConverter",
                    extension=".pptx",
                    feature="pptx",
                )
            ) from _dependency_exc

        prs = Presentation()
        # Use widescreen layout
        try:
            slide_layout = prs.slide_layouts[6]  # Blank layout
        except IndexError:
            slide_layout = prs.slide_layouts[0]

        self._parse_markdown_to_pptx(prs, slide_layout, markdown_text)

        # Save to bytes
        import io
        buf = io.BytesIO()
        prs.save(buf)
        buf.seek(0)
        pptx_bytes = buf.read()

        return MarkItUpConverterResult(
            content=pptx_bytes,
            text=markdown_text,
        )

    def _parse_markdown_to_pptx(self, prs, slide_layout, markdown: str):
        """Parse Markdown and add slides to a Presentation."""
        import re

        lines = markdown.strip().split("\n")
        i = 0

        current_slide = None

        while i < len(lines):
            line = lines[i].strip()

            # H1 -> new slide
            h1_match = re.match(r"^#\s+(.+)$", line)
            if h1_match:
                title = h1_match.group(1).strip()
                slide = prs.slides.add_slide(slide_layout)
                self._add_formatted_title(slide, title)
                current_slide = slide
                i += 1
                continue

            # H2 -> subtitle on current slide
            h2_match = re.match(r"^##\s+(.+)$", line)
            if h2_match:
                subtitle = h2_match.group(1).strip()
                if current_slide is not None:
                    self._add_formatted_subtitle(current_slide, subtitle)
                i += 1
                continue

            # H3/H4 -> bullet
            hx_match = re.match(r"^#{3,6}\s+(.+)$", line)
            if hx_match:
                text = hx_match.group(1).strip()
                if current_slide is not None:
                    self._add_formatted_bullets(current_slide, [text])
                i += 1
                continue

            # Code block -> add as code slide
            if line.startswith("```"):
                code_lines = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("```"):
                    code_lines.append(lines[i])
                    i += 1
                if code_lines:
                    self._add_code_slide(prs, slide_layout, code_lines)
                i += 1
                continue

            # Bullet list -> add to current slide
            if line.startswith("- ") or line.startswith("* ") or line.startswith("+ "):
                bullets = []
                while i < len(lines) and re.match(r"^[-*+]\s+(.+)$", lines[i].strip()):
                    text = re.match(r"^[-*+]\s+(.+)$", lines[i].strip()).group(1)
                    bullets.append(text)
                    i += 1
                if bullets and current_slide is not None:
                    self._add_formatted_bullets(current_slide, bullets)
                continue

            # Numbered list
            if re.match(r"^\d+\.\s+", line):
                items = []
                while i < len(lines) and re.match(r"^\d+\.\s+(.+)$", lines[i].strip()):
                    items.append(re.match(r"^\d+\.\s+(.+)$", lines[i].strip()).group(1))
                    i += 1
                if items and current_slide is not None:
                    self._add_formatted_bullets(current_slide, items)
                continue

            # Blank or non-heading -> skip
            i += 1

    def _add_formatted_title(self, slide, title: str):
        """Add a title with full inline formatting support."""
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(0.3), Inches(9), Inches(1.2)
        )
        tf = title_box.text_frame
        # Clear default paragraph
        tf.paragraphs[0].text = ""
        self._apply_inline_runs(tf.paragraphs[0], title, font_size=Pt(44), bold=True,
                                color=RGBColor(0x1a, 0x1a, 0x1a))

    def _add_formatted_subtitle(self, slide, subtitle: str):
        """Add a subtitle."""
        # Find or create subtitle area
        sub_box = None
        for shape in slide.shapes:
            if shape.has_text_frame and shape.top >= Inches(1.2):
                sub_box = shape
                break

        if sub_box is None:
            sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(9), Inches(0.8))

        tf = sub_box.text_frame
        tf.paragraphs[0].text = ""
        self._apply_inline_runs(tf.paragraphs[0], subtitle, font_size=Pt(28), bold=False,
                                color=RGBColor(0x55, 0x55, 0x55))

    def _add_formatted_bullets(self, slide, items: list):
        """Add bullet points with full inline formatting."""
        # Find or create content box
        content_box = None
        for shape in slide.shapes:
            if shape.has_text_frame and shape.top > Inches(1.5):
                content_box = shape
                break

        if content_box is None:
            content_box = slide.shapes.add_textbox(
                Inches(0.5), Inches(1.8), Inches(9), Inches(5.5)
            )

        tf = content_box.text_frame
        tf.word_wrap = True

        for j, item in enumerate(items):
            if j == 0:
                p = tf.paragraphs[0]
                p.text = ""
            else:
                p = tf.add_paragraph()
                p.text = ""
            self._apply_inline_runs(p, item, font_size=Pt(22), bold=False)

    def _apply_inline_runs(self, paragraph, text: str, font_size: Pt = None,
                           bold: bool = False, color=None):
        """
        Parse inline Markdown and add formatted runs to a paragraph.
        Handles: **bold**, __bold__, *italic*, _italic_, `code`, ~~strikethrough~~
        """
        import re

        if not text:
            return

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
            # Text before match
            if match.start() > last_end:
                self._add_run(paragraph, text[last_end:match.start()],
                              bold=bold, italic=False, code=False,
                              font_size=font_size, color=color)

            run_bold = bold
            run_italic = False
            run_code = False
            run_text = ""

            if match.group(1):       # ***bold+italic***
                run_bold = True
                run_italic = True
                run_text = match.group(2)
            elif match.group(3):     # **bold**
                run_bold = True
                run_text = match.group(4)
            elif match.group(5):     # __bold__
                run_bold = True
                run_text = match.group(5)
            elif match.group(6):     # *italic*
                run_italic = True
                run_text = match.group(7)
            elif match.group(8):     # _italic_
                run_italic = True
                run_text = match.group(8)
            elif match.group(9):     # ~~strikethrough~~
                run_text = match.group(10)
                # Strikethrough: use italic+underline as visual indicator in PPTX
                run_italic = True
            elif match.group(11):    # `code`
                run_code = True
                run_text = match.group(11)[1:-1]

            if run_text:
                self._add_run(paragraph, run_text,
                              bold=run_bold, italic=run_italic, code=run_code,
                              font_size=font_size, color=color)

            last_end = match.end()

        # Remaining text
        if last_end < len(text):
            self._add_run(paragraph, text[last_end:],
                          bold=bold, italic=False, code=False,
                          font_size=font_size, color=color)

    def _add_run(self, paragraph, text: str, bold: bool, italic: bool,
                 code: bool, font_size, color):
        """Add a single run with formatting to a paragraph."""
        if not text:
            return
        run = paragraph.add_run()
        run.text = text
        run.font.bold = bold
        run.font.italic = italic
        if font_size:
            run.font.size = font_size
        if color:
            run.font.color.rgb = color
        if code:
            run.font.name = "Courier New"
            if font_size:
                run.font.size = Pt(font_size.pt * 0.85)

    def _add_code_slide(self, prs, slide_layout, code_lines: list):
        """Add a code slide."""
        slide = prs.slides.add_slide(slide_layout)

        # Title
        title_box = slide.shapes.add_textbox(Inches(0.3), Inches(0.2), Inches(9), Inches(0.6))
        title_tf = title_box.text_frame
        p = title_tf.paragraphs[0]
        p.text = "Code"
        p.font.size = Pt(28)
        p.font.bold = True

        # Code content
        code_box = slide.shapes.add_textbox(Inches(0.3), Inches(0.9), Inches(9.4), Inches(6))
        code_tf = code_box.text_frame
        code_tf.word_wrap = True
        for j, line in enumerate(code_lines):
            if j == 0:
                p = code_tf.paragraphs[0]
            else:
                p = code_tf.add_paragraph()
            p.text = line
            p.font.size = Pt(13)
            p.font.name = "Courier New"
