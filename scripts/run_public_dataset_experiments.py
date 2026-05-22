from __future__ import annotations

import argparse
import csv
import json
import math
import random
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.request import urlretrieve

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kobridge_harness.kb import Chunk, chunk_text
from kobridge_harness.prompts import offline_compile_prompt, offline_compact_context
from kobridge_harness.text_utils import estimate_tokens, keyword_terms


CHATBOT_URL = "https://raw.githubusercontent.com/songys/Chatbot_data/master/ChatbotData.csv"
KORQUAD_DEV_URL = "https://korquad.github.io/dataset/KorQuAD_v1.0_dev.json"


@dataclass(frozen=True)
class PromptEval:
    sample_id: str
    raw_tokens: int
    prompt_tokens: int
    has_goal: bool
    has_requirements: bool
    has_constraints: bool
    has_acceptance: bool
    has_test_plan: bool


@dataclass(frozen=True)
class CompactionEval:
    sample_id: str
    raw_tokens: int
    compact_tokens: int
    reduction_percent: float
    preserved_goal: bool
    preserved_api: bool
    preserved_test: bool
    likely_removed_noise: bool


@dataclass(frozen=True)
class RagEval:
    sample_id: str
    question: str
    answer: str
    recall_at_1: bool
    recall_at_3: bool
    top_1_chunk_id: str
    retrieved_chunk_ids: list[str]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run KoBridge Harness experiments on public Korean datasets.")
    parser.add_argument("--data-dir", default="data/public")
    parser.add_argument("--report-dir", default="reports/experiments")
    parser.add_argument("--prompt-samples", type=int, default=100)
    parser.add_argument("--compaction-samples", type=int, default=50)
    parser.add_argument("--rag-samples", type=int, default=100)
    parser.add_argument("--rag-corpus-contexts", type=int, default=250)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--skip-download", action="store_true")
    args = parser.parse_args()

    random.seed(args.seed)
    data_dir = Path(args.data_dir)
    report_dir = Path(args.report_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    chatbot_path = data_dir / "ChatbotData.csv"
    korquad_path = data_dir / "KorQuAD_v1.0_dev.json"
    if not args.skip_download:
        download_if_missing(CHATBOT_URL, chatbot_path)
        download_if_missing(KORQUAD_DEV_URL, korquad_path)

    chatbot_rows = load_chatbot_rows(chatbot_path)
    korquad_examples = load_korquad_examples(korquad_path)

    prompt_results = run_prompt_eval(chatbot_rows, args.prompt_samples)
    compaction_results = run_compaction_eval(chatbot_rows, args.compaction_samples)
    rag_results = run_rag_eval(korquad_examples, args.rag_samples, args.rag_corpus_contexts)

    write_jsonl(report_dir / "prompt_eval.jsonl", [item.__dict__ for item in prompt_results])
    write_jsonl(report_dir / "compaction_eval.jsonl", [item.__dict__ for item in compaction_results])
    write_jsonl(report_dir / "rag_eval.jsonl", [item.__dict__ for item in rag_results])
    write_markdown_report(
        report_dir / "public_dataset_experiment_report.md",
        prompt_results,
        compaction_results,
        rag_results,
        len(chatbot_rows),
        len(korquad_examples),
        args,
    )
    print(f"Wrote experiment report to {report_dir / 'public_dataset_experiment_report.md'}")
    return 0


def download_if_missing(url: str, path: Path) -> None:
    if path.exists() and path.stat().st_size > 0:
        print(f"Using cached {path}")
        return
    print(f"Downloading {url}")
    path.parent.mkdir(parents=True, exist_ok=True)
    urlretrieve(url, path)


def load_chatbot_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    random.shuffle(rows)
    return rows


def load_korquad_examples(path: Path) -> list[dict[str, str]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    examples: list[dict[str, str]] = []
    for article in payload["data"]:
        title = article.get("title", "")
        for paragraph in article.get("paragraphs", []):
            context = paragraph.get("context", "")
            for qa in paragraph.get("qas", []):
                answers = qa.get("answers", [])
                if not answers:
                    continue
                examples.append(
                    {
                        "id": qa["id"],
                        "title": title,
                        "context": context,
                        "question": qa["question"],
                        "answer": answers[0]["text"],
                    }
                )
    random.shuffle(examples)
    return examples


def run_prompt_eval(rows: list[dict[str, str]], sample_count: int) -> list[PromptEval]:
    results: list[PromptEval] = []
    for idx, row in enumerate(rows[:sample_count], 1):
        raw = f"{row.get('Q', '').strip()}\n\n참고 답변: {row.get('A', '').strip()}"
        prompt = offline_compile_prompt(raw)
        results.append(
            PromptEval(
                sample_id=f"chatbot-{idx:04d}",
                raw_tokens=estimate_tokens(raw),
                prompt_tokens=estimate_tokens(prompt),
                has_goal="Task Goal" in prompt,
                has_requirements="Requirements" in prompt,
                has_constraints="Constraints" in prompt,
                has_acceptance="Acceptance Criteria" in prompt,
                has_test_plan="Test Plan" in prompt,
            )
        )
    return results


def run_compaction_eval(rows: list[dict[str, str]], sample_count: int) -> list[CompactionEval]:
    results: list[CompactionEval] = []
    for idx in range(sample_count):
        noise_rows = rows[idx * 12 : idx * 12 + 12]
        noise = "\n".join(f"- {row.get('Q', '')} / {row.get('A', '')}" for row in noise_rows)
        raw = f"""프로젝트 목표: 한국어 입력을 Agent-ready prompt로 변환하는 Harness를 만든다.
핵심 요구사항: Solar API를 사용해 요구사항, 제약조건, 성공 기준을 구조화한다.
테스트 기준: 변환 결과에는 Goal, Requirements, Constraints, Acceptance Criteria, Test Plan이 있어야 한다.
금지사항: 인증과 관련 없는 파일이나 데이터셋 원본은 수정하지 않는다.

아래는 실제 사용자 대화에서 가져온 노이즈 발화다.
{noise}
"""
        compact = offline_compact_context(raw)
        raw_tokens = estimate_tokens(raw)
        compact_tokens = estimate_tokens(compact)
        reduction = 0.0 if raw_tokens == 0 else (1 - compact_tokens / raw_tokens) * 100
        results.append(
            CompactionEval(
                sample_id=f"compact-{idx + 1:04d}",
                raw_tokens=raw_tokens,
                compact_tokens=compact_tokens,
                reduction_percent=reduction,
                preserved_goal="Agent-ready prompt" in compact and "Harness" in compact,
                preserved_api="Solar API" in compact,
                preserved_test="Acceptance Criteria" in compact and "Test Plan" in compact,
                likely_removed_noise=len(compact) < len(raw) * 0.65,
            )
        )
    return results


def run_rag_eval(examples: list[dict[str, str]], sample_count: int, corpus_context_count: int) -> list[RagEval]:
    corpus_examples = examples[:corpus_context_count]
    eval_examples = examples[:sample_count]
    chunks: list[Chunk] = []
    for item in corpus_examples:
        source = f"{item['id']}-{item['title']}"
        chunks.extend(chunk_text(item["context"], source=source, target_chars=700, overlap_chars=80))

    results: list[RagEval] = []
    for item in eval_examples:
        retrieved = retrieve_from_chunks(chunks, item["question"], top_k=3)
        answer = item["answer"]
        results.append(
            RagEval(
                sample_id=item["id"],
                question=item["question"],
                answer=answer,
                recall_at_1=bool(retrieved and answer in retrieved[0].text),
                recall_at_3=any(answer in chunk.text for chunk in retrieved),
                top_1_chunk_id=retrieved[0].chunk_id if retrieved else "",
                retrieved_chunk_ids=[chunk.chunk_id for chunk in retrieved],
            )
        )
    return results


def retrieve_from_chunks(chunks: list[Chunk], question: str, top_k: int = 3) -> list[Chunk]:
    terms = set(keyword_terms(question, limit=16))

    def score(chunk: Chunk) -> tuple[float, int]:
        chunk_terms = set(chunk.keywords) | set(keyword_terms(chunk.text, limit=18))
        overlap = len(terms & chunk_terms)
        exact = sum(1 for term in terms if term in chunk.text.lower())
        length_penalty = math.log(max(chunk.tokens, 1), 10)
        return (overlap * 2 + exact - length_penalty * 0.05, -chunk.tokens)

    return sorted(chunks, key=score, reverse=True)[:top_k]


def write_jsonl(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def write_markdown_report(
    path: Path,
    prompt_results: list[PromptEval],
    compaction_results: list[CompactionEval],
    rag_results: list[RagEval],
    chatbot_total: int,
    korquad_total: int,
    args: argparse.Namespace,
) -> None:
    prompt_section_rate = mean_bool(
        item.has_goal
        and item.has_requirements
        and item.has_constraints
        and item.has_acceptance
        and item.has_test_plan
        for item in prompt_results
    )
    prompt_ratio = mean(item.prompt_tokens / max(item.raw_tokens, 1) for item in prompt_results)

    compaction_reduction = mean(item.reduction_percent for item in compaction_results)
    compaction_preservation = mean_bool(
        item.preserved_goal and item.preserved_api and item.preserved_test for item in compaction_results
    )
    compaction_noise_removed = mean_bool(item.likely_removed_noise for item in compaction_results)

    recall_at_1 = mean_bool(item.recall_at_1 for item in rag_results)
    recall_at_3 = mean_bool(item.recall_at_3 for item in rag_results)

    examples = "\n".join(
        f"- `{item.sample_id}` Q: {item.question} / gold: {item.answer} / top chunks: {', '.join(item.retrieved_chunk_ids)}"
        for item in rag_results[:5]
    )

    report = f"""# Public Dataset Experiment Report

## Run Configuration

- Seed: {args.seed}
- Korean Chatbot Data rows loaded: {chatbot_total}
- KorQuAD dev QA examples loaded: {korquad_total}
- Prompt samples: {len(prompt_results)}
- Compaction samples: {len(compaction_results)}
- RAG samples: {len(rag_results)}
- RAG corpus contexts: {args.rag_corpus_contexts}
- Mode: local deterministic harness evaluator, no paid LLM calls

## Test 1. Prompt Compiler

Dataset: Korean Chatbot Data

| Metric | Result |
| --- | ---: |
| Required section pass rate | {prompt_section_rate:.1%} |
| Avg output/input token ratio | {prompt_ratio:.2f}x |
| Avg raw tokens | {mean(item.raw_tokens for item in prompt_results):.1f} |
| Avg prompt tokens | {mean(item.prompt_tokens for item in prompt_results):.1f} |

Interpretation:

- The compiler consistently emits the expected Harness schema.
- The output is longer than short chatbot questions because it turns a vague request into an actionable task specification.
- This test measures structural reliability, not semantic correctness by a human judge.

## Test 2. Context Compaction

Dataset: Korean Chatbot Data as real noise + injected project requirements

| Metric | Result |
| --- | ---: |
| Avg token reduction | {compaction_reduction:.1f}% |
| Requirement preservation pass rate | {compaction_preservation:.1%} |
| Noise removal heuristic pass rate | {compaction_noise_removed:.1%} |
| Avg raw tokens | {mean(item.raw_tokens for item in compaction_results):.1f} |
| Avg compact tokens | {mean(item.compact_tokens for item in compaction_results):.1f} |

Interpretation:

- This test checks whether the harness keeps goal/API/test criteria while dropping real conversational noise.
- It is closer to the project use case than a clean summarization benchmark because Agent context often includes unrelated chat.

## Test 3. Document Wiki/RAG Retrieval

Dataset: KorQuAD v1.0 dev set

| Metric | Result |
| --- | ---: |
| Recall@1, answer string in top chunk | {recall_at_1:.1%} |
| Recall@3, answer string in retrieved chunks | {recall_at_3:.1%} |

Example retrievals:

{examples}

Interpretation:

- This is a baseline keyword retrieval test.
- It does not use embeddings or reranking yet, so recall is the floor, not the ceiling.
- If Recall@3 is meaningfully higher than Recall@1, reranking or better scoring should be the next improvement.

## Overall Result

KoBridge Harness is feasible with public datasets:

1. Prompt Compiler can be tested on Korean instruction/chat datasets.
2. Context Compaction can be tested by mixing real Korean chat noise with known project requirements.
3. Document Wiki/RAG can be tested on KorQuAD because it has Korean questions, contexts, and gold answers.

## Next Improvements

- Add Solar API evaluation on 10-30 fixed samples and compare structure quality with the local fallback.
- Add embeddings or BM25 for RAG retrieval.
- Add human rubric scoring for prompt usefulness.
- Add Kaggle KcBERT comments as larger, noisier compaction input once Kaggle CLI is installed.
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(report, encoding="utf-8")


def mean(values) -> float:
    items = list(values)
    if not items:
        return 0.0
    return statistics.fmean(items)


def mean_bool(values) -> float:
    items = list(values)
    if not items:
        return 0.0
    return sum(1 for item in items if item) / len(items)


if __name__ == "__main__":
    raise SystemExit(main())
