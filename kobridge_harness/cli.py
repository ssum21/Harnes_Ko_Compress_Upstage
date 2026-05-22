from __future__ import annotations

import argparse
import json
from pathlib import Path

from .kb import build_kb, chunks_to_context, retrieve_chunks
from .local_pdf import extract_pdf_text
from .prompts import (
    CONTEXT_COMPACTION_SYSTEM,
    DOC_QA_SYSTEM,
    KOREAN_SUMMARY_SYSTEM,
    PROMPT_COMPILER_SYSTEM,
    build_doc_qa_prompt,
    offline_compile_prompt,
    offline_compact_context,
    offline_summarize_result,
)
from .reporting import write_report
from .text_utils import read_text_input, write_or_print
from .upstage import UpstageClient, extract_document_text


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kobridge", description="KoBridge Harness CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    compile_parser = _add_text_io(subparsers.add_parser("compile", help="Compile Korean input to an agent-ready English prompt"))
    compile_parser.add_argument("--offline", action="store_true", help="Use deterministic local fallback")

    compact_parser = _add_text_io(subparsers.add_parser("compact", help="Compact long Korean context"))
    compact_parser.add_argument("--offline", action="store_true", help="Use deterministic local fallback")

    summary_parser = _add_text_io(subparsers.add_parser("summarize-result", help="Summarize English agent output in Korean"))
    summary_parser.add_argument("--offline", action="store_true", help="Use deterministic local fallback")

    doc_parser = subparsers.add_parser("parse-doc", help="Parse a document and build Markdown KB")
    doc_parser.add_argument("document")
    doc_parser.add_argument("--kb-dir", default="kb")
    doc_parser.add_argument("--ocr", default="auto", choices=["auto", "force"])
    doc_parser.add_argument("--offline", action="store_true", help="Use local PDF text extraction instead of Upstage Document Parse")
    doc_parser.add_argument("--raw-json", help="Optional path to save raw Document Parse JSON")

    ask_parser = subparsers.add_parser("ask-doc", help="Ask a Korean question against a Markdown KB")
    ask_parser.add_argument("--kb-dir", default="kb")
    ask_parser.add_argument("--question", required=True)
    ask_parser.add_argument("--top-k", type=int, default=4)
    ask_parser.add_argument("--output")
    ask_parser.add_argument("--offline", action="store_true")

    report_parser = subparsers.add_parser("report", help="Create a token and quality comparison report")
    report_parser.add_argument("--raw", required=True)
    report_parser.add_argument("--compact", required=True)
    report_parser.add_argument("--prompt", required=True)
    report_parser.add_argument("--output", required=True)

    args = parser.parse_args(argv)

    if args.command == "compile":
        source = read_text_input(args.text, args.input)
        result = offline_compile_prompt(source) if args.offline else UpstageClient().chat(PROMPT_COMPILER_SYSTEM, source)
        write_or_print(result, args.output)
        return 0

    if args.command == "compact":
        source = read_text_input(args.text, args.input)
        result = offline_compact_context(source) if args.offline else UpstageClient().chat(CONTEXT_COMPACTION_SYSTEM, source)
        write_or_print(result, args.output)
        return 0

    if args.command == "summarize-result":
        source = read_text_input(args.text, args.input)
        result = offline_summarize_result(source) if args.offline else UpstageClient().chat(KOREAN_SUMMARY_SYSTEM, source)
        write_or_print(result, args.output)
        return 0

    if args.command == "parse-doc":
        doc_path = Path(args.document)
        if args.offline:
            markdown = extract_pdf_text(doc_path)
        else:
            response = UpstageClient().document_parse(doc_path, ocr=args.ocr)
            if args.raw_json:
                raw_path = Path(args.raw_json)
                raw_path.parent.mkdir(parents=True, exist_ok=True)
                raw_path.write_text(json.dumps(response, ensure_ascii=False, indent=2), encoding="utf-8")
            markdown = extract_document_text(response)
        chunks = build_kb(markdown, doc_path.name, args.kb_dir)
        print(f"Built KB at {args.kb_dir} with {len(chunks)} chunks")
        return 0

    if args.command == "ask-doc":
        chunks = retrieve_chunks(args.kb_dir, args.question, top_k=args.top_k)
        context = chunks_to_context(chunks)
        if args.offline:
            result = f"# 문서 기반 답변 초안\n\n관련 chunk를 찾았습니다.\n\n{context}\n"
        else:
            prompt = build_doc_qa_prompt(args.question, context)
            result = UpstageClient().chat(DOC_QA_SYSTEM, prompt)
        write_or_print(result, args.output)
        return 0

    if args.command == "report":
        write_report(args.raw, args.compact, args.prompt, args.output)
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


def _add_text_io(parser: argparse.ArgumentParser) -> argparse.ArgumentParser:
    parser.add_argument("--input", help="UTF-8 text file input")
    parser.add_argument("--text", help="Inline text input")
    parser.add_argument("--output", help="Output file path")
    return parser


if __name__ == "__main__":
    raise SystemExit(main())
