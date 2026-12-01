import base64
import re
from html import unescape

def _decode_base64url(data: str) -> str:
    if not data:
        return ""
    # Add padding if missing
    padded = data + "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(padded).decode("utf-8", errors="replace")

def _html_to_text(html_content: str) -> str:
    # Strip style/script blocks and tags for a readable plain-text fallback
    cleaned = re.sub(r"<(style|script)[^>]*>.*?</\1>", "", html_content, flags=re.S | re.I)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = unescape(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()

def extract_email_body(payload: dict) -> str:
    plain_parts: list[str] = []
    html_parts: list[str] = []

    def _walk(part: dict) -> None:
        mime_type = part.get("mimeType", "")
        body_data = part.get("body", {}).get("data")

        if mime_type == "text/plain" and body_data:
            plain_parts.append(_decode_base64url(body_data))
        elif mime_type == "text/html" and body_data:
            html_parts.append(_decode_base64url(body_data))

        for child in part.get("parts", []):
            _walk(child)

    _walk(payload or {})

    if plain_parts:
        return "\n".join(plain_parts).strip()
    if html_parts:
        return _html_to_text("\n".join(html_parts))
    return ""