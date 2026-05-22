from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .text_utils import estimate_tokens, keyword_terms, normalize_space


@dataclass(frozen=True)
class Chunk:
    chunk_id: str
    source: str
    text: str
    tokens: int
    keywords: list[str]


def chunk_text(text: str, source: str, target_chars: int = 1400, overlap_chars: int = 180) -> list[Chunk]:
    clean = re.sub(r"\n{3,}", "\n\n", text).strip()
    if not clean:
        return []

    chunks: list[Chunk] = []
    start = 0
    index = 1
    while start < len(clean):
        end = min(len(clean), start + target_chars)
        if end < len(clean):
            paragraph_break = clean.rfind("\n\n", start, end)
            sentence_break = max(clean.rfind(". ", start, end), clean.rfind("다. ", start, end))
            split_at = paragraph_break if paragraph_break > start + 400 else sentence_break
            if split_at > start + 400:
                end = split_at + 1

        text_part = clean[start:end].strip()
        if text_part:
            chunk_id = f"{Path(source).stem}-{index:03d}"
            chunks.append(
                Chunk(
                    chunk_id=chunk_id,
                    source=source,
                    text=text_part,
                    tokens=estimate_tokens(text_part),
                    keywords=keyword_terms(text_part, limit=10),
                )
            )
            index += 1
        if end >= len(clean):
            break
        start = max(end - overlap_chars, start + 1)
    return chunks


def build_kb(markdown_text: str, source_name: str, kb_dir: str | Path) -> list[Chunk]:
    root = Path(kb_dir)
    chunks_dir = root / "chunks"
    concepts_dir = root / "concepts"
    root.mkdir(parents=True, exist_ok=True)
    chunks_dir.mkdir(parents=True, exist_ok=True)
    concepts_dir.mkdir(parents=True, exist_ok=True)

    chunks = chunk_text(markdown_text, source_name)
    source_slug = Path(source_name).stem
    source_md = root / f"{source_slug}.md"
    source_md.write_text(markdown_text, encoding="utf-8")

    for chunk in chunks:
        chunk_path = chunks_dir / f"{chunk.chunk_id}.md"
        chunk_path.write_text(
            f"---\nchunk_id: {chunk.chunk_id}\nsource: {chunk.source}\ntokens: {chunk.tokens}\n"
            f"keywords: {', '.join(chunk.keywords)}\n---\n\n{chunk.text}\n",
            encoding="utf-8",
        )

    index_lines = [
        "# KoBridge Markdown KB",
        "",
        f"- Source: `{source_name}`",
        f"- Chunks: {len(chunks)}",
        f"- Estimated tokens: {sum(chunk.tokens for chunk in chunks)}",
        "",
        "## Chunks",
    ]
    for chunk in chunks:
        index_lines.append(f"- [{chunk.chunk_id}](chunks/{chunk.chunk_id}.md): {', '.join(chunk.keywords[:5])}")
    (root / "index.md").write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    schema = """# KB Schema

- `index.md`: source summary and chunk list
- `<source>.md`: parsed source document in Markdown
- `chunks/*.md`: retrieval units with metadata front matter
- `concepts/*.md`: optional manually curated concept notes
"""
    (root / "SCHEMA.md").write_text(schema, encoding="utf-8")
    append_log(root, f"Built KB from {source_name} with {len(chunks)} chunks.")
    return chunks


def append_log(kb_dir: str | Path, message: str) -> None:
    path = Path(kb_dir) / "log.md"
    existing = path.read_text(encoding="utf-8") if path.exists() else "# KB Log\n\n"
    path.write_text(existing + f"- {message}\n", encoding="utf-8")


def load_chunks(kb_dir: str | Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    for path in sorted((Path(kb_dir) / "chunks").glob("*.md")):
        text = path.read_text(encoding="utf-8")
        metadata, body = _split_front_matter(text)
        chunks.append(
            Chunk(
                chunk_id=metadata.get("chunk_id", path.stem),
                source=metadata.get("source", "unknown"),
                text=body.strip(),
                tokens=int(metadata.get("tokens", estimate_tokens(body))),
                keywords=[item.strip() for item in metadata.get("keywords", "").split(",") if item.strip()],
            )
        )
    return chunks


def retrieve_chunks(kb_dir: str | Path, question: str, top_k: int = 4) -> list[Chunk]:
    question_terms = set(keyword_terms(question, limit=24))
    chunks = load_chunks(kb_dir)

    def score(chunk: Chunk) -> tuple[int, int]:
        chunk_terms = set(chunk.keywords) | set(keyword_terms(chunk.text, limit=24))
        overlap = len(question_terms & chunk_terms)
        exact_hits = sum(1 for term in question_terms if term and term in chunk.text.lower())
        return (overlap + exact_hits, -chunk.tokens)

    ranked = sorted(chunks, key=score, reverse=True)
    return [chunk for chunk in ranked[:top_k] if score(chunk)[0] > 0] or ranked[:top_k]


def chunks_to_context(chunks: list[Chunk]) -> str:
    return "\n\n".join(
        f"[{chunk.chunk_id}] source={chunk.source}, tokens={chunk.tokens}\n{normalize_space(chunk.text)}"
        for chunk in chunks
    )


def dump_chunks_json(chunks: list[Chunk], output_path: str | Path) -> None:
    payload = [chunk.__dict__ for chunk in chunks]
    Path(output_path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def _split_front_matter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    metadata: dict[str, str] = {}
    for line in parts[1].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            metadata[key.strip()] = value.strip()
    return metadata, parts[2]
