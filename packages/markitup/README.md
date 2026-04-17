# MarkItUp

[English](README.md) | [中文](README.zh-CN.md)

![PyPI](https://img.shields.io/pypi/v/markitup.svg)
![PyPI - Downloads](https://img.shields.io/pypi/dd/markitup)

> MarkItUp is the **reverse of [microsoft/markitdown](https://github.com/microsoft/markitdown)**.
> Where markitdown converts various file formats *to* Markdown, MarkItUp converts Markdown *to* various document formats.

MarkItUp is a lightweight Python utility for converting Markdown to:

- HTML
- PDF (via Playwright/Chromium)
- Word (DOCX)
- PowerPoint (PPTX)
- Excel (XLSX)
- Images (PNG, JPEG)

## Installation

```bash
# Install all formats
pip install markitup[all]

# Install specific formats only
pip install markitup[html]
pip install markitup[pdf]
pip install markitup[docx,pptx,xlsx,image]
```

## CLI Usage

```bash
# Convert to HTML
markitup readme.md -f html -o readme.html

# Convert to PDF
markitup readme.md -f pdf -o readme.pdf

# Convert to DOCX
markitup readme.md -f docx -o readme.docx

# Convert to PPTX
markitup readme.md -f pptx -o readme.pptx

# Convert to XLSX
markitup readme.md -f xlsx -o readme.xlsx

# Convert to PNG image
markitup readme.md -f png -o readme.png

# Pipe input
echo "# Hello" | markitup -f html
```

## Python API

```python
from markitup import MarkItUp

mu = MarkItUp()

# From string
result = mu.convert("# Hello\n\nWorld!", "html")
print(result.content)

# From file
result = mu.convert_file("readme.md", "readme.html", "html")

# Available formats
print(mu.available_formats)
# ['html', 'pdf', 'docx', 'pptx', 'xlsx', 'png', 'jpg', 'jpeg']
```

## Supported Markdown Elements

| Element | HTML | PDF | DOCX | PPTX | XLSX | Image |
|---------|------|-----|------|------|------|-------|
| Headers | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| Bold/Italic | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| Links | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| Lists | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| Tables | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Code blocks | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| Blockquotes | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| Images | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| Horizontal rules | ✅ | ✅ | ✅ | ✅ | - | ✅ |

## Architecture

MarkItUp follows the same architecture as markitdown:

```
MarkItUp (core engine)
  └── _markitup.py         — registration + dispatch
  └── _base.py             — MarkItUpConverter abstract base
  └── converters/
        ├── _html_converter.py
        ├── _pdf_converter.py
        ├── _docx_converter.py
        ├── _pptx_converter.py
        ├── _xlsx_converter.py
        └── _image_converter.py
```

Each converter extends `MarkItUpConverter` and implements:
- `SUPPORTED_FORMATS`: List of format aliases
- `accepts_format()`: Format detection
- `convert()`: Markdown → target format

## License

MIT
