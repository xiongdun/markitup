# MarkItUp

[English](README.md) | [中文](README.zh-CN.md)

![PyPI](https://img.shields.io/pypi/v/markitup.svg)
![PyPI - Downloads](https://img.shields.io/pypi/dd/markitup)

> MarkItUp 是 [microsoft/markitdown](https://github.com/microsoft/markitdown) 的**反向工具**。
> markitdown 将各种文件格式*转换为* Markdown，而 MarkItUp 将 Markdown*转换为*各种文档格式。

MarkItUp 是一个轻量级的 Python 工具，用于将 Markdown 转换为：

- HTML
- PDF（通过 Playwright/Chromium）
- Word (DOCX)
- PowerPoint (PPTX)
- Excel (XLSX)
- 图片 (PNG, JPEG)

## 安装

```bash
# 安装所有格式
pip install markitup[all]

# 仅安装特定格式
pip install markitup[html]
pip install markitup[pdf]
pip install markitup[docx,pptx,xlsx,image]
```

## 命令行使用

```bash
# 转换为 HTML
markitup readme.md -f html -o readme.html

# 转换为 PDF
markitup readme.md -f pdf -o readme.pdf

# 转换为 DOCX
markitup readme.md -f docx -o readme.docx

# 转换为 PPTX
markitup readme.md -f pptx -o readme.pptx

# 转换为 XLSX
markitup readme.md -f xlsx -o readme.xlsx

# 转换为 PNG 图片
markitup readme.md -f png -o readme.png

# 管道输入
echo "# Hello" | markitup -f html
```

## Python API

```python
from markitup import MarkItUp

mu = MarkItUp()

# 从字符串转换
result = mu.convert("# Hello\n\nWorld!", "html")
print(result.content)

# 从文件转换
result = mu.convert_file("readme.md", "readme.html", "html")

# 可用格式
print(mu.available_formats)
# ['html', 'pdf', 'docx', 'pptx', 'xlsx', 'png', 'jpg', 'jpeg']
```

## 支持的 Markdown 元素

| 元素 | HTML | PDF | DOCX | PPTX | XLSX | 图片 |
|---------|------|-----|------|------|------|-------|
| 标题 | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| 粗体/斜体 | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| 链接 | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| 列表 | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| 表格 | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| 代码块 | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| 引用 | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| 图片 | ✅ | ✅ | ✅ | ✅ | - | ✅ |
| 分隔线 | ✅ | ✅ | ✅ | ✅ | - | ✅ |

## 架构

MarkItUp 遵循与 markitdown 相同的架构：

```
MarkItUp (核心引擎)
  └── _markitup.py         — 注册 + 分发
  └── _base.py             — MarkItUpConverter 抽象基类
  └── converters/
        ├── _html_converter.py
        ├── _pdf_converter.py
        ├── _docx_converter.py
        ├── _pptx_converter.py
        ├── _xlsx_converter.py
        └── _image_converter.py
```

每个转换器都扩展了 `MarkItUpConverter` 并实现：
- `SUPPORTED_FORMATS`: 格式别名列表
- `accepts_format()`: 格式检测
- `convert()`: Markdown → 目标格式

## 许可证

MIT
