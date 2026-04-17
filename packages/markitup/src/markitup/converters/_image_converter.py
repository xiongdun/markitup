"""
Image converter for markitup
"""
from typing import Any, Optional
from .._base import MarkItUpConverter, MarkItUpConverterResult
from .._exceptions import MissingDependencyException, MISSING_DEPENDENCY_MESSAGE

_dependency_exc: Optional[Exception] = None
try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError as e:
    _dependency_exc = e
    Image = None


class ImageConverter(MarkItUpConverter):
    """Convert Markdown to image (PNG/JPG)."""

    SUPPORTED_FORMATS = ["png", "jpg", "jpeg"]

    def convert(
        self,
        markdown_text: str,
        **kwargs: Any,
    ) -> MarkItUpConverterResult:
        if Image is None:
            raise MissingDependencyException(
                MISSING_DEPENDENCY_MESSAGE.format(
                    converter="ImageConverter",
                    extension=".png/.jpg",
                    feature="image",
                )
            ) from _dependency_exc

        # Parse output format
        output_format = kwargs.get("format", "png").lower()
        if output_format not in ("png", "jpg", "jpeg"):
            output_format = "png"

        # Convert to HTML first, then render as image
        from ._html_converter import HtmlConverter
        html_conv = HtmlConverter()
        html_result = html_conv.convert(markdown_text, **kwargs)

        # Render HTML to image using Pillow
        img = self._render_markdown_as_image(markdown_text, **kwargs)

        # Save to bytes
        import io
        buf = io.BytesIO()
        if output_format == "png":
            img.save(buf, format="PNG")
        else:
            img = img.convert("RGB")
            img.save(buf, format="JPEG", quality=kwargs.get("quality", 90))
        buf.seek(0)
        img_bytes = buf.read()

        return MarkItUpConverterResult(
            content=img_bytes,
            text=markdown_text,
            title=html_result.title,
        )

    def _render_markdown_as_image(self, markdown: str, **kwargs) -> Any:
        """Render Markdown as a Pillow image."""
        # Get settings
        width = int(kwargs.get("width", 1200))
        font_size = float(kwargs.get("font_size", 18))
        padding = int(kwargs.get("padding", 40))
        bg_color = kwargs.get("bg_color", "white")
        text_color = kwargs.get("text_color", "black")

        # Try to load a nice font
        font = self._load_font(font_size)
        code_font = self._load_font(font_size - 2)

        # Parse lines
        lines = self._parse_for_rendering(markdown)
        line_height = font_size * 1.8

        # Calculate image height
        total_height = padding * 2 + len(lines) * line_height

        # Create image
        img = Image.new("RGB", (int(width), max(int(total_height), 200)), color=bg_color)
        draw = ImageDraw.Draw(img)

        # Draw each line
        y = padding
        in_code = False

        for line_data in lines:
            line_type = line_data.get("type", "text")
            text = line_data.get("text", "")

            if line_type == "h1":
                draw.text((padding, y), text, font=self._load_font(font_size + 10), fill=text_color)
                y += line_height * 1.5
            elif line_type == "h2":
                draw.text((padding, y), text, font=self._load_font(font_size + 6), fill=text_color)
                y += line_height * 1.3
            elif line_type == "h3":
                draw.text((padding, y), text, font=self._load_font(font_size + 4), fill=text_color)
                y += line_height * 1.2
            elif line_type == "code":
                # Draw code block background
                code_height = line_height * 1.1
                draw.rectangle(
                    [padding - 10, y - 5, width - padding + 10, y + code_height],
                    fill="#1e1e1e"
                )
                draw.text((padding, y), text, font=code_font, fill="#d4d4d4")
                y += code_height + 5
            elif line_type == "quote":
                draw.rectangle([padding - 5, y, padding - 2, y + line_height], fill="#4caf50")
                draw.text((padding + 10, y), text, font=font, fill="#555")
                y += line_height
            elif line_type == "empty":
                y += line_height * 0.3
            else:
                draw.text((padding, y), text, font=font, fill=text_color)
                y += line_height

        # Crop to content
        img = img.crop((0, 0, width, y + padding))

        return img

    def _load_font(self, size: int) -> Any:
        """Try to load a TTF font, fall back to default."""
        import os
        try:
            # Try common system fonts
            font_paths = [
                "C:/Windows/Fonts/msyh.ttc",   # Microsoft YaHei
                "C:/Windows/Fonts/simhei.ttf",  # SimHei
                "C:/Windows/Fonts/arial.ttf",   # Arial
                "C:/Windows/Fonts/Courier_New.ttf",
            ]
            for fp in font_paths:
                if os.path.exists(fp):
                    return ImageFont.truetype(fp, size)
            return ImageFont.load_default(size=size)
        except Exception:
            return ImageFont.load_default(size=size)

    def _parse_for_rendering(self, markdown: str) -> list:
        """Parse Markdown into renderable lines."""
        import re
        lines = []
        raw_lines = markdown.strip().split("\n")
        i = 0

        while i < len(raw_lines):
            line = raw_lines[i]
            stripped = line.strip()

            # Code block
            if stripped.startswith("```"):
                code_lines = []
                i += 1
                while i < len(raw_lines) and not raw_lines[i].strip().startswith("```"):
                    code_lines.append(raw_lines[i])
                    i += 1
                lines.append({"type": "code", "text": "\n".join(code_lines)})
                i += 1
                continue

            # Headers
            h1 = re.match(r"^#\s+(.+)$", stripped)
            if h1:
                lines.append({"type": "h1", "text": h1.group(1)})
                i += 1
                continue

            h2 = re.match(r"^##\s+(.+)$", stripped)
            if h2:
                lines.append({"type": "h2", "text": h2.group(1)})
                i += 1
                continue

            h3 = re.match(r"^###\s+(.+)$", stripped)
            if h3:
                lines.append({"type": "h3", "text": h3.group(1)})
                i += 1
                continue

            # Quote
            if stripped.startswith(">"):
                lines.append({"type": "quote", "text": stripped.lstrip(">").strip()})
                i += 1
                continue

            # Empty
            if not stripped:
                lines.append({"type": "empty"})
                i += 1
                continue

            # Strip formatting for display
            clean = self._inline(stripped)
            lines.append({"type": "text", "text": clean})
            i += 1

        return lines

    def _inline(self, text: str) -> str:
        import re
        text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
        text = re.sub(r"\*(.+?)\*", r"\1", text)
        text = re.sub(r"~~(.+?)~~", r"\1", text)
        text = re.sub(r"`(.+?)`", r"\1", text)
        text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)
        return text
