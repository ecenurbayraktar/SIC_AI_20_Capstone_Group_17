"""Decoding and checking uploaded photos.

The app sends an image as base64 text (optionally as a ``data:`` URL), which works the same
from Expo Go and the web build without multipart uploads. Only JPEG, PNG and WebP are kept,
recognised by their first bytes rather than by what the client claims.
"""

from __future__ import annotations

import base64
import binascii
import re

MAX_PHOTO_BYTES = 6 * 1024 * 1024
MAX_PHOTOS_PER_MEMORY = 6

_DATA_URL = re.compile(r"^data:[\w/+.-]*;base64,", re.IGNORECASE)


class PhotoError(ValueError):
    """The upload is not a usable image; the message is safe to return to the client."""


def sniff_content_type(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def decode_photo(image_base64: str) -> tuple[bytes, str]:
    """Return the image bytes and their content type, or raise PhotoError."""
    text = _DATA_URL.sub("", image_base64.strip(), count=1)
    if len(text) > (MAX_PHOTO_BYTES * 4) // 3 + 8:
        raise PhotoError(f"Photo is larger than {MAX_PHOTO_BYTES // (1024 * 1024)} MB.")
    try:
        data = base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise PhotoError("Photo is not valid base64.") from exc
    if not data:
        raise PhotoError("Photo is empty.")
    if len(data) > MAX_PHOTO_BYTES:
        raise PhotoError(f"Photo is larger than {MAX_PHOTO_BYTES // (1024 * 1024)} MB.")
    content_type = sniff_content_type(data)
    if content_type is None:
        raise PhotoError("Only JPEG, PNG and WebP photos are accepted.")
    return data, content_type
