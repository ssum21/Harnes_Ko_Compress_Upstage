from __future__ import annotations

from pathlib import Path


def extract_pdf_text(path: str | Path) -> str:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError("Install pypdf or run without --offline to use Upstage Document Parse.") from exc

    reader = PdfReader(str(path))
    pages: list[str] = []
    for idx, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        pages.append(f"# Page {idx}\n\n{text.strip()}")
    return "\n\n".join(pages).strip()
