# KoBridge Harness

KoBridge Harness는 한국어 입력, 긴 회의록과 로그, 한국어 문서를 AI Agent가 바로 활용하기 좋은 형태로 변환하는 Harness Engineering 프로토타입입니다.

이 프로젝트는 완전한 자율 개발 Agent를 만드는 것이 아니라, OpenCode, Hermes, OpenClaw, Codex 같은 Agent 앞단에서 입력과 context를 정제하는 도구 모음을 만드는 것을 목표로 합니다.

## 프로젝트 목적

한국어 사용자가 영어 중심 AI Agent를 사용할 때 다음 문제가 반복됩니다.

- 한국어 자연어 요청이 모호해서 Agent가 임의로 해석할 수 있음
- 긴 회의록, 에러 로그, 배경 설명이 그대로 들어가 token 낭비와 context 오염이 발생함
- 한국어 PDF나 프로젝트 문서를 매번 다시 읽혀야 해서 재사용성이 낮음
- Agent가 처리하기 쉬운 요구사항, 제약조건, 성공 기준, 테스트 기준이 명확히 분리되지 않음

KoBridge Harness는 이 문제를 해결하기 위해 한국어 입력과 문서를 Agent-ready context로 변환합니다.

## 핵심 기능

1. Korean Input Optimizer / Prompt Compiler
   - 한국어 요청을 영어 기반 Agent-ready prompt로 변환합니다.
   - Goal, Requirements, Constraints, Acceptance Criteria, Test Plan 구조를 생성합니다.

2. Context Compaction Engine
   - 긴 한국어 회의록, 로그, 배경 설명에서 핵심 정보만 남깁니다.
   - 목표, 요구사항, 제약조건, 성공 기준, 테스트 기준은 보존하고 잡음은 줄입니다.

3. Korean Document Wiki / RAG Context Builder
   - PDF나 문서 텍스트를 Markdown KB와 chunk 구조로 변환합니다.
   - 질문에 맞는 관련 chunk를 검색해 근거 기반 답변 흐름을 구성합니다.

4. Agent 결과 한국어 요약
   - 영어 중심 Agent 결과를 한국어로 요약해 팀원이 빠르게 이해할 수 있게 합니다.

5. Token 및 품질 비교 리포트
   - 원문, compact context, agent-ready prompt의 token 추정량과 품질 지표를 비교합니다.

## 현재 구현 상태

- Python CLI 구현 완료
- Upstage Solar Chat API 연동 모듈 구현
- Upstage Document Parse 연동 모듈 구현
- API 없이 실행 가능한 offline fallback 구현
- 공개 데이터셋 기반 실험 러너 구현
- 한국어 보고용 Word 문서 생성 완료
- 단위 테스트 구성 완료

## 설치

Python 3.10 이상을 권장합니다.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## API 키 설정

API 키는 절대 코드나 README에 직접 저장하지 않습니다.

PowerShell에서 다음처럼 현재 세션 환경변수로만 설정합니다.

```powershell
$env:UPSTAGE_API_KEY="up_..."
```

Kaggle API를 사용할 경우에도 토큰 파일을 저장소에 넣지 않고 환경변수로만 사용합니다.

```powershell
$env:KAGGLE_API_TOKEN="KGAT_..."
```

`.gitignore`에는 `.env`, `kaggle.json`, `*.key`, `*.pem`, `*_token*`, `*_api_key*`, `data/`, `reports/` 등 민감 정보와 대용량 실험 산출물이 들어가지 않도록 설정되어 있습니다.

## CLI 사용법

한국어 요청을 Agent-ready prompt로 변환합니다.

```powershell
python -m kobridge_harness.cli compile --input samples/korean_request.txt --output outputs/agent_prompt.md --offline
```

긴 한국어 context를 압축합니다.

```powershell
python -m kobridge_harness.cli compact --input samples/context_note.txt --output outputs/compact_context.md --offline
```

PDF를 Markdown KB로 변환합니다.

```powershell
python -m kobridge_harness.cli parse-doc "C:\path\to\document.pdf" --kb-dir kb --offline
```

KB에 대해 질문합니다.

```powershell
python -m kobridge_harness.cli ask-doc --kb-dir kb --question "이 문서에서 Context Compaction이 왜 필요한지 설명해줘." --offline
```

비교 리포트를 생성합니다.

```powershell
python -m kobridge_harness.cli compile --input samples/context_note.txt --output outputs/context_agent_prompt.md --offline
python -m kobridge_harness.cli report --raw samples/context_note.txt --compact outputs/compact_context.md --prompt outputs/context_agent_prompt.md --output reports/demo_report.md
```

## 공개 데이터셋 실험

실제 공개 데이터셋 기반 실험은 다음 명령으로 실행합니다.

```powershell
python scripts/run_public_dataset_experiments.py --prompt-samples 500 --compaction-samples 200 --rag-samples 500 --rag-corpus-contexts 1000 --report-dir reports\experiments_full
```

실험에 사용한 데이터는 다음과 같습니다.

- Korean Chatbot Data: Prompt Compiler와 Context Compaction noise 실험
- KorQuAD v1.0 dev: Document Wiki/RAG retrieval 실험
- Kaggle 데이터셋 일부: 파일 크기, 스키마, 라이선스 audit

주요 결과는 다음과 같습니다.

| 실험 | 데이터 | 결과 |
| --- | --- | ---: |
| Prompt Compiler | Korean Chatbot Data 500 samples | 필수 섹션 생성률 100.0% |
| Context Compaction | 요구사항과 한국어 대화 noise 200 samples | 평균 token 58.7% 감소 |
| Context Compaction | 요구사항과 한국어 대화 noise 200 samples | 요구사항 보존 100.0% |
| RAG Retrieval | KorQuAD 500 QA samples | Recall@1 68.6% |
| RAG Retrieval | KorQuAD 500 QA samples | Recall@3 78.2% |

## 주요 문서

- `docs/HARNESS_GUIDE.md`: 처음 Harness를 사용하는 사람을 위한 실행 가이드
- `docs/DEMO_SCENARIO.md`: 시연 흐름 정리
- `docs/DATASET_FEASIBILITY_BLOG.md`: 공개 데이터셋 가능성 조사와 블로그 초안
- `docs/PUBLIC_DATASET_EXPERIMENT_RESULTS.md`: 실제 공개 데이터셋 실험 결과
- `docs/EXPERIMENT_RUNBOOK.md`: 실험 재실행 절차
- `artifacts/team_report/KoBridge_Harness_실험_진행_보고서.docx`: 팀 공유용 Word 보고서

## 테스트

```powershell
python -m unittest discover -s tests -v
```

현재 테스트는 text utility, offline prompt compile, offline compaction, KB build/retrieval 동작을 확인합니다.

## 팀 작업 제안

- Prompt Compiler 담당: 한국어 요청을 Agent-ready prompt로 변환하고 Solar API 결과와 비교
- Context Compaction 담당: 회의록, 로그, 채팅 noise를 압축하고 token 절감률 평가
- Document Wiki/RAG 담당: PDF와 KorQuAD 문서를 chunk화하고 retrieval 품질 개선
- 평가/보고 담당: JSONL 결과, Markdown 리포트, Word 보고서를 발표 자료로 정리

## 다음 개선 방향

1. Solar API로 고정 샘플 20-30개를 재실행해 offline fallback과 품질 비교
2. BM25 또는 character n-gram 기반 retrieval 추가
3. KorQuAD 실패 사례를 수동 분석해 RAG 개선점 도출
4. Upstage Document Parse로 실제 PDF 문서 처리 결과 평가
5. 발표용 장표와 데모 영상 제작
