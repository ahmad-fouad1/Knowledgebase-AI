from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass
class PageText:
    page: int | None
    text: str


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_file(path: str | Path) -> list[PageText]:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("PDF support requires pypdf. Install requirements.txt.") from exc
        reader = PdfReader(str(path))
        pages = []
        for number, page in enumerate(reader.pages, start=1):
            text = normalize(page.extract_text() or "")
            if text:
                pages.append(PageText(number, text))
        return pages
    if suffix in {".txt", ".md"}:
        text = normalize(path.read_text(encoding="utf-8", errors="ignore"))
        return [PageText(None, text)] if text else []
    raise ValueError(f"Unsupported file type: {path.suffix}")


def split_text(text: str, chunk_size: int = 800, overlap: int = 120) -> list[str]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_size must be positive and overlap must be smaller than chunk_size")
    if not text:
        return []
    chunks: list[str] = []
    start = 0
    while start < len(text):
        end = min(len(text), start + chunk_size)
        if end < len(text):
            boundary = text.rfind(" ", start, end)
            if boundary > start + chunk_size // 2:
                end = boundary
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return chunks
