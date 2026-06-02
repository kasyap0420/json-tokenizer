import json
import re
from typing import Any, Optional, Tuple


def normalize_spaces(text: Optional[str]) -> str:
    """
    Collapse repeated whitespace into single spaces.
    """
    return re.sub(r"\s+", " ", (text or "")).strip()


def dedupe_preserve_order(items):
    """
    Remove duplicates while preserving original order.
    """
    seen = set()
    result = []

    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)

    return result


def utf8_size(text: Any) -> int:
    """
    Return UTF-8 byte size.
    """
    return len(str(text).encode("utf-8"))


def safe_json_dumps(data: Any, indent: int = 4) -> str:
    """
    Safe JSON serialization with Unicode preservation.
    """
    return json.dumps(
        data,
        indent=indent,
        ensure_ascii=False
    )


def preview_text(text: Optional[str], max_chars: int = 5000) -> str:
    """
    Generate preview for very large text.
    """
    text = text or ""

    if len(text) <= max_chars:
        return text

    return text[:max_chars] + "\n...\n[Preview Truncated]"


def read_uploaded_text(uploaded_file) -> Tuple[Optional[str], int, Optional[str]]:
    """
    Read uploaded file safely.

    Returns:
        (content, file_size, encoding)
    """
    if uploaded_file is None:
        return None, 0, None

    file_bytes = uploaded_file.getvalue()

    encodings = [
        "utf-8-sig",
        "utf-8",
        "utf-16",
        "utf-16-le",
        "utf-16-be"
    ]

    for encoding in encodings:
        try:
            return (
                file_bytes.decode(encoding),
                len(file_bytes),
                encoding
            )
        except UnicodeDecodeError:
            pass

    return None, len(file_bytes), None


def strip_code_blocks(text: Optional[str]) -> str:
    """
    Remove Markdown fenced code blocks.
    """
    text = text or ""

    lines = text.splitlines()

    result = []
    inside_code_block = False

    for line in lines:
        if line.strip().startswith("```"):
            inside_code_block = not inside_code_block
            continue

        if not inside_code_block:
            result.append(line)

    return "\n".join(result)


def is_valid_json(text: str) -> bool:
    """
    Check whether text is valid JSON.
    """
    try:
        json.loads(text)
        return True
    except Exception:
        return False


def json_size_bytes(data: Any) -> int:
    """
    Calculate JSON byte size.
    """
    return len(
        json.dumps(
            data,
            ensure_ascii=False,
            separators=(",", ":")
        ).encode("utf-8")
    )