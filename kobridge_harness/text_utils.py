from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


WORD_RE = re.compile(r"[A-Za-z0-9_]+|[가-힣]+")


def read_text_input(text: str | None, input_path: str | None) -> str:
    if text and input_path:
        raise ValueError("Use either --text or --input, not both.")
    if text:
        return text
    if input_path:
        return Path(input_path).read_text(encoding="utf-8")
    raise ValueError("Provide --text or --input.")


def write_or_print(content: str, output_path: str | None) -> None:
    if output_path:
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path}")
    else:
        print(content)


def normalize_space(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\r\n?", "\n", text)
    parts = re.split(r"(?<=[.!?。！？])\s+|\n+", cleaned)
    return [part.strip(" -\t") for part in parts if part.strip(" -\t")]


def estimate_tokens(text: str) -> int:
    """A dependency-free token estimate for comparison reports.

    This is not an official tokenizer. It is intentionally conservative for
    Korean text, where a short phrase can become several model tokens.
    """

    text = text.strip()
    if not text:
        return 0

    korean_chars = len(re.findall(r"[가-힣]", text))
    latin_words = len(re.findall(r"[A-Za-z0-9_]+", text))
    punctuation = len(re.findall(r"[^\w\s가-힣]", text))
    other_non_space = len(re.findall(r"[^\s]", text)) - korean_chars - punctuation
    return max(1, int(korean_chars * 0.75 + latin_words * 1.25 + punctuation * 0.25 + other_non_space * 0.5))


def keyword_terms(text: str, limit: int = 16) -> list[str]:
    stopwords = {
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "있는",
        "한다",
        "대한",
        "통해",
        "사용자",
        "서비스",
        "문서",
        "한국어",
    }
    words = [w.lower() for w in WORD_RE.findall(text) if len(w) > 1]
    counts = Counter(w for w in words if w not in stopwords)
    return [word for word, _ in counts.most_common(limit)]


@dataclass(frozen=True)
class TokenComparison:
    raw_tokens: int
    compact_tokens: int
    prompt_tokens: int

    @property
    def compact_reduction_percent(self) -> float:
        if self.raw_tokens == 0:
            return 0.0
        return (1 - self.compact_tokens / self.raw_tokens) * 100

    @property
    def prompt_reduction_percent(self) -> float:
        if self.raw_tokens == 0:
            return 0.0
        return (1 - self.prompt_tokens / self.raw_tokens) * 100
