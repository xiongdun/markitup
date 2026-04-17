# MarkItUp

[English](README.md) | [中文](README.zh-CN.md)

> Markdown to HTML / PDF / DOCX / PPTX / XLSX / Images

Inspired by [microsoft/markitdown](https://github.com/microsoft/markitdown) — this is the reverse tool.

## Installation

```bash
# All formats
pip install 'markitup[all]'

# Individual formats
pip install 'markitup[html]'
pip install 'markitup[pdf]'
pip install 'markitup[docx]'
pip install 'markitup[pptx]'
pip install 'markitup[xlsx]'
pip install 'markitup[image]'
```

## Usage

### CLI

```bash
markitup input.md -f html -o output.html
markitup input.md -f pdf -o output.pdf
markitup input.md -f docx -o output.docx
markitup input.md -f pptx -o output.pptx
markitup input.md -f xlsx -o output.xlsx
markitup input.md -f png -o output.png

# From stdin
echo "# Hello" | markitup -f html
```

### Python API

```python
from markitup import MarkItUp

mu = MarkItUp()

# Markdown -> HTML
result = mu.convert("# Hello\n\nWorld!", "html")
print(result.content)

# Markdown -> DOCX (bytes)
result = mu.convert_file("input.md", "output.docx", "docx")

# Markdown -> PDF
result = mu.convert_file("input.md", "output.pdf", "pdf")
```

## Supported Formats

| Format     | Extension | Description          |
| ---------- | --------- | -------------------- |
| HTML       | .html     | Webpage              |
| PDF        | .pdf      | PDF document         |
| Word       | .docx     | Microsoft Word       |
| PowerPoint | .pptx     | Microsoft PowerPoint |
| Excel      | .xlsx     | Microsoft Excel      |
| Image      | .png/.jpg | PNG/JPEG image       |

## Architecture

```
markitup/
├── _markitup.py        # Core engine (inspired by markitdown's MarkItDown)
├── _base.py           # Base converter class & result type
├── _exceptions.py     # Custom exceptions
└── converters/
    ├── _html_converter.py   # Markdown -> HTML
    ├── _pdf_converter.py    # Markdown -> PDF (via Playwright/Chromium)
    ├── _docx_converter.py   # Markdown -> DOCX (via python-docx)
    ├── _pptx_converter.py   # Markdown -> PPTX (via python-pptx)
    ├── _xlsx_converter.py   # Markdown tables -> XLSX (via openpyxl)
    └── _image_converter.py   # Markdown -> PNG/JPG (via Pillow)
```

