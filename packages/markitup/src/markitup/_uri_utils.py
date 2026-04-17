# SPDX-FileCopyrightText: 2024-present WorkBuddy
#
# SPDX-License-Identifier: MIT
"""
URI utilities for markitup.
Provides helpers for data URIs, file URIs, and URL encoding/decoding.
"""
import base64
import os
from typing import Dict, Tuple
from urllib.parse import quote, unquote, urlparse, quote_from_bytes
from urllib.request import url2pathname


def data_uri_to_bytes(data_uri: str) -> Tuple[str, Dict[str, str], bytes]:
    """
    Parse a data URI into (mime_type, attributes, content_bytes).

    Args:
        data_uri: A string like 'data:image/png;base64,AAAA...'

    Returns:
        A tuple of (mime_type, attributes_dict, content_bytes)
    """
    if not data_uri.startswith("data:"):
        raise ValueError("Not a data URI")

    header, _, data = data_uri.partition(",")
    if not _:
        raise ValueError("Malformed data URI, missing ',' separator")

    meta = header[5:]
    parts = meta.split(";")

    is_base64 = False
    if parts[-1] == "base64":
        parts.pop()
        is_base64 = True

    mime_type = None
    if parts and len(parts[0]) > 0:
        mime_type = parts.pop(0)

    attributes: Dict[str, str] = {}
    for part in parts:
        if "=" in part:
            key, value = part.split("=", 1)
            attributes[key] = value
        elif part:
            attributes[part] = ""

    content = base64.b64decode(data) if is_base64 else data.encode("utf-8")
    return mime_type or "text/plain", attributes, content


def bytes_to_data_uri(content: bytes, mime_type: str = "application/octet-stream") -> str:
    """
    Encode bytes as a base64 data URI.

    Args:
        content: Binary content
        mime_type: MIME type string

    Returns:
        A data URI string
    """
    b64 = base64.b64encode(content).decode("ascii")
    return f"data:{mime_type};base64,{b64}"


def make_absolute_url(url: str, base_url: str) -> str:
    """
    Resolve a possibly-relative URL against a base URL.

    Args:
        url: The URL (may be relative)
        base_url: The base URL to resolve against

    Returns:
        An absolute URL string
    """
    from urllib.parse import urljoin
    return urljoin(base_url, url)
