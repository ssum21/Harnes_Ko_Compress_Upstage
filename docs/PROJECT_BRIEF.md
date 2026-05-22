# KoBridge Harness Project Brief

## Service

KoBridge Harness: 한국어 한계를 극복하는 Solar 기반 Agent Harness

## One-Line Description

Korean inputs and Korean documents are transformed into compact Agent-ready context using Solar and Upstage Document Parse.

## Problem

Korean users often lose efficiency when using English-centered AI agents because:

- Korean requests can be token-inefficient.
- Natural Korean requests often omit requirements, constraints, success criteria, and tests.
- Long meeting notes, logs, and background context pollute the agent prompt.
- Korean PDFs and project documents are difficult to reuse as structured agent memory.

## MVP Scope

1. Prompt compiler: Korean request to English Agent-ready prompt
2. Context compaction: long Korean context to compact context
3. Document wiki/RAG builder: PDF to Markdown KB and keyword retrieval
4. Korean result summary: English agent output to Korean summary
5. Evaluation report: token estimate, compression ratio, quality checklist

## Out Of Scope

- Fully autonomous development agent
- Production UI/UX
- Full Vector DB RAG
- Full support for scanned PDFs, HWP, and image-only documents

## Demo Success Criteria

- A Korean request becomes a clear English task specification.
- A long Korean context becomes a compact context that preserves requirements.
- A PDF becomes a Markdown KB with chunks and an index.
- A Korean question retrieves relevant chunks and produces a grounded answer.
- A report compares raw context, compact context, and agent-ready prompt.
