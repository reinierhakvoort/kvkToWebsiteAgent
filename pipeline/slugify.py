from __future__ import annotations

"""Slug generation for company identifiers."""

import re
import unicodedata


def generate_slug(company_name: str, city: str | None = None, max_length: int = 60) -> str:
    """
    Derive a URL-safe slug from company name and optional city.

    Example: "STOER Bikes", "Aalsmeer" → "stoer-bikes-aalsmeer"
    """
    text = company_name
    if city:
        text = f"{text} {city}"

    # Normalize unicode → ASCII (strips accents)
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    text = text.strip("-")
    # Collapse multiple hyphens
    text = re.sub(r"-{2,}", "-", text)

    if len(text) > max_length:
        text = text[:max_length].rstrip("-")

    return text or "unknown"
