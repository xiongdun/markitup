# SPDX-FileCopyrightText: 2024-present WorkBuddy
#
# SPDX-License-Identifier: MIT
"""Shared test fixtures and vectors for markitup tests."""
import pytest
import os
from pathlib import Path

# Path to test data files
TESTS_DIR = Path(__file__).parent
TEST_FILES_DIR = TESTS_DIR / "test_files"


# ─── Sample Markdown strings ────────────────────────────────────────────────

MINIMAL_MD = """# Hello World

This is a **test** document.
"""

STANDARD_MD = """# Project Title

> A brief description of the project.

## Features

- Feature A
- Feature B

## Code Example

```python
def hello():
    print("Hello, World!")
```

## Table

| Name  | Value |
|-------|-------|
| Foo   | 100   |
| Bar   | 200   |

[Link Text](https://example.com)
"""

COMPLEX_MD = """# Complex Document

## Headers

# H1
## H2
### H3
#### H4

## Formatting

**Bold**, *italic*, ~~strikethrough~~, `inline code`.

## Lists

1. Numbered item 1
2. Numbered item 2

- Bullet item A
- Bullet item B

## Blockquote

> This is a blockquote.

## Code Block

```javascript
const x = 10;
console.log(x);
```

## Table

| Col A | Col B | Col C |
|-------|-------|-------|
| 1     | 2     | 3     |
| a     | b     | c     |

## Links & Images

[Visit Example](https://example.com)
"""


@pytest.fixture
def minimal_md():
    return MINIMAL_MD


@pytest.fixture
def standard_md():
    return STANDARD_MD


@pytest.fixture
def complex_md():
    return COMPLEX_MD


@pytest.fixture
def sample_md_file(tmp_path, standard_md):
    """Create a temporary markdown file."""
    f = tmp_path / "sample.md"
    f.write_text(standard_md, encoding="utf-8")
    return f
