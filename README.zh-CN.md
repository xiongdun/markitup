# MarkItUp

[English](README.md) | [中文](README.zh-CN.md)

> Markdown 转 HTML / PDF / DOCX / PPTX / XLSX / 图片

受 [microsoft/markitdown](https://github.com/microsoft/markitdown) 启发 — 这是一个反向工具。

## 安装

```bash
# 所有格式
pip install 'markitup[all]'

# 单独格式
pip install 'markitup[html]'
pip install 'markitup[pdf]'
pip install 'markitup[docx]'
pip install 'markitup[pptx]'
pip install 'markitup[xlsx]'
pip install 'markitup[image]'
```

## 使用方法

### 命令行界面 (CLI)

```bash
markitup input.md -f html -o output.html
markitup input.md -f pdf -o output.pdf
markitup input.md -f docx -o output.docx
markitup input.md -f pptx -o output.pptx
markitup input.md -f xlsx -o output.xlsx
markitup input.md -f png -o output.png

# 从标准输入读取
echo "# Hello" | markitup -f html
```

### Python API

```python
from markitup import MarkItUp

mu = MarkItUp()

# Markdown -> HTML
result = mu.convert("# Hello\n\nWorld!", "html")
print(result.content)

# Markdown -> DOCX (字节)
result = mu.convert_file("input.md", "output.docx", "docx")

# Markdown -> PDF
result = mu.convert_file("input.md", "output.pdf", "pdf")
```

## 支持的格式

| 格式 | 扩展名 | 描述 |
|--------|-----------|-------------|
| HTML | .html | 网页 |
| PDF | .pdf | PDF 文档 |
| Word | .docx | Microsoft Word |
| PowerPoint | .pptx | Microsoft PowerPoint |
| Excel | .xlsx | Microsoft Excel |
| 图片 | .png/.jpg | PNG/JPEG 图片 |

## 架构

```
markitup/
├── _markitup.py        # 核心引擎（受 markitdown 的 MarkItDown 启发）
├── _base.py           # 基础转换器类和结果类型
├── _exceptions.py     # 自定义异常
└── converters/
    ├── _html_converter.py   # Markdown -> HTML
    ├── _pdf_converter.py    # Markdown -> PDF (通过 Playwright/Chromium)
    ├── _docx_converter.py   # Markdown -> DOCX (通过 python-docx)
    ├── _pptx_converter.py   # Markdown -> PPTX (通过 python-pptx)
    ├── _xlsx_converter.py   # Markdown 表格 -> XLSX (通过 openpyxl)
    └── _image_converter.py   # Markdown -> PNG/JPG (通过 Pillow)
```
