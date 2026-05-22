from __future__ import annotations

from pathlib import Path

from .text_utils import TokenComparison, estimate_tokens


def build_report(raw_text: str, compact_text: str, prompt_text: str) -> str:
    comparison = TokenComparison(
        raw_tokens=estimate_tokens(raw_text),
        compact_tokens=estimate_tokens(compact_text),
        prompt_tokens=estimate_tokens(prompt_text),
    )
    return f"""# KoBridge Harness Evaluation Report

## Token Estimate

| Input | Estimated tokens |
| --- | ---: |
| Raw Korean context | {comparison.raw_tokens} |
| Compact context | {comparison.compact_tokens} |
| Agent-ready prompt | {comparison.prompt_tokens} |

## Token Change Vs Raw

Positive means smaller than the raw context. Negative means the structured output is longer but may be clearer for an agent.

| Output | Reduction vs raw |
| --- | ---: |
| Compact context | {comparison.compact_reduction_percent:.1f}% |
| Agent-ready prompt | {comparison.prompt_reduction_percent:.1f}% |

## Quality Checklist

- [ ] Goal is preserved
- [ ] Requirements are preserved
- [ ] Constraints are preserved
- [ ] Acceptance criteria are explicit
- [ ] Test criteria are explicit
- [ ] Prohibitions and out-of-scope items are preserved
- [ ] Agent can act without reading the full raw context

## Notes

This report uses a dependency-free token estimate. For final evaluation, compare it with actual API usage metadata when available.
"""


def write_report(raw_path: str, compact_path: str, prompt_path: str, output_path: str) -> None:
    raw = Path(raw_path).read_text(encoding="utf-8")
    compact = Path(compact_path).read_text(encoding="utf-8")
    prompt = Path(prompt_path).read_text(encoding="utf-8")
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(build_report(raw, compact, prompt), encoding="utf-8")
    print(f"Wrote {path}")
