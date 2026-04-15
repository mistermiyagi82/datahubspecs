from pathlib import Path

import chardet


def detect_encoding(file_path: Path) -> str:
    """Detect file encoding using chardet, with sensible fallbacks.

    Reads the first 100KB and uses chardet to detect encoding.
    Tries UTF-8 decode first; falls back to latin-1 if chardet
    confidence is low and UTF-8 fails.
    """
    raw = file_path.read_bytes()[:102400]  # 100KB

    # Try UTF-8 first — it's the most common encoding
    try:
        raw.decode("utf-8")
        return "utf-8"
    except UnicodeDecodeError:
        pass

    result = chardet.detect(raw)
    encoding = result.get("encoding") or "latin-1"
    confidence = result.get("confidence") or 0.0

    if confidence < 0.5:
        return "latin-1"

    return encoding.lower()
