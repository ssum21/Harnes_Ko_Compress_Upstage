from __future__ import annotations

from .text_utils import keyword_terms, normalize_space, split_sentences


PROMPT_COMPILER_SYSTEM = """You are KoBridge Harness, a Korean-to-agent prompt compiler.
Convert Korean user input into a concise English task specification for a coding or LLM agent.
Preserve requirements, constraints, acceptance criteria, test criteria, target files, and explicit prohibitions.
If information is missing, add a short "Clarifications Needed" section instead of inventing details.
Return Markdown only."""

CONTEXT_COMPACTION_SYSTEM = """You are KoBridge Harness, a context compaction engine.
Compress Korean long context for an AI agent.
You must preserve goal, requirements, constraints, success criteria, test criteria, target files, decisions, risks, and prohibitions.
Remove repeated explanation, greetings, emotions, scheduling chatter, and unrelated background.
Return Markdown only."""

KOREAN_SUMMARY_SYSTEM = """You are KoBridge Harness, an assistant that summarizes English agent outputs in Korean.
Explain what changed, what remains risky, and what the user should verify next.
Return concise Korean Markdown."""

DOC_QA_SYSTEM = """You are KoBridge Harness, a Korean document wiki assistant.
Answer in Korean using only the provided context.
Mention the most relevant source chunk ids.
If the answer is not supported by the context, say so."""


def offline_compile_prompt(korean_input: str) -> str:
    sentences = split_sentences(korean_input)
    goal = sentences[0] if sentences else normalize_space(korean_input)
    keywords = keyword_terms(korean_input, limit=8)

    requirements = sentences[1:5] or sentences[:3] or [goal]
    req_lines = "\n".join(f"{idx}. {normalize_space(item)}" for idx, item in enumerate(requirements, 1))
    keyword_line = ", ".join(keywords) if keywords else "not detected"

    return f"""# Agent-Ready Task

## Task Goal
Translate the Korean request into an implementation task: {normalize_space(goal)}

## Requirements
{req_lines}

## Constraints
- Reuse the existing project structure.
- Keep changes focused on the requested behavior.
- Do not modify unrelated files.

## Acceptance Criteria
- The requested behavior is implemented or clearly explained if blocked.
- User-facing errors are handled clearly.
- The result can be verified with a focused manual check or test.

## Test Plan
- Run existing tests if available.
- Add or update focused tests for changed behavior.
- Manually verify the main user flow.

## Keywords Preserved From Korean Input
{keyword_line}

## Clarifications Needed
- Confirm exact UI, data model, and persistence requirements if they are not already present in the target repository.
"""


def offline_compact_context(korean_context: str, max_sentences: int = 6) -> str:
    sentences = split_sentences(korean_context)
    keep_markers = [
        "목표",
        "요구",
        "제약",
        "성공",
        "테스트",
        "마감",
        "구현",
        "기능",
        "API",
        "Document",
        "Solar",
        "Harness",
        "RAG",
        "context",
        "문서",
        "결과",
        "리스크",
        "금지",
    ]
    selected: list[str] = []
    for sentence in sentences:
        if any(marker.lower() in sentence.lower() for marker in keep_markers):
            selected.append(sentence)
    if not selected:
        selected = sentences[:max_sentences]
    selected = selected[:max_sentences]
    bullets = "\n".join(f"- {normalize_space(sentence)}" for sentence in selected)

    return f"""# Compact Context

{bullets}
"""


def offline_summarize_result(agent_output: str) -> str:
    sentences = split_sentences(agent_output)
    bullets = "\n".join(f"- {normalize_space(sentence)}" for sentence in sentences[:8])
    if not bullets:
        bullets = "- 요약할 결과가 비어 있습니다."
    return f"""# Agent 결과 한국어 요약

## 핵심 내용
{bullets}

## 확인할 점
- 실제 변경 파일과 실행 결과를 확인하세요.
- 테스트가 없다면 최소한 주요 사용자 흐름을 수동으로 검증하세요.
"""


def build_doc_qa_prompt(question: str, context: str) -> str:
    return f"""Question:
{question}

Context:
{context}

Answer in Korean with source chunk ids."""
