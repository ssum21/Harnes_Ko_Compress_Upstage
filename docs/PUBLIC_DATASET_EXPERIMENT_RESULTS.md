# Public Dataset Experiment Results

작성일: 2026-05-22

## 결론

KoBridge Harness는 실제 공개 한국어 데이터셋으로 MVP 검증이 가능하다.

이번 실험은 데모 문장이 아니라 실제 공개 데이터셋을 다운로드해서 실행했다. 비용이 발생하는 LLM 호출은 제외하고, 현재 저장소에 구현된 deterministic harness evaluator 기준으로 전체 흐름을 자동 평가했다.

## 사용 데이터

| 데이터셋 | 출처 | 실제 사용 여부 | 용도 |
| --- | --- | --- | --- |
| Korean Chatbot Data | GitHub `songys/Chatbot_data` | 사용 | Prompt Compiler, Context Compaction noise |
| KorQuAD v1.0 dev | KorQuAD 공식 배포 | 사용 | Document Wiki/RAG retrieval |
| KcBERT Korean News Comments | Kaggle | 파일 크기 확인 후 제외 | 12.47GB라 MVP 실험에는 과함 |
| Korean Profanity Classification | Kaggle | 다운로드 후 제외 | Kaggle 파일이 실제 JSONL이 아니라 빈 Word 문서 구조로 확인됨 |
| Naver Dictionary Conversation of the Day | Kaggle | 다운로드 확인 | 한영 병렬 대화 데이터, Solar 번역 실험 확장 후보 |
| Korean Cuisine Chatbot | Kaggle | 다운로드 확인 | 한국 음식 도메인이나 입력이 영어 중심이라 본 실험에는 보조 후보 |

## Full Run Configuration

실행 명령:

```powershell
python scripts/run_public_dataset_experiments.py --skip-download --prompt-samples 500 --compaction-samples 200 --rag-samples 500 --rag-corpus-contexts 1000 --report-dir reports\experiments_full
```

로드된 데이터:

- Korean Chatbot Data: 11,823 rows
- KorQuAD dev QA examples: 5,774 examples
- Prompt Compiler samples: 500
- Context Compaction samples: 200
- RAG samples: 500
- RAG corpus contexts: 1,000

원본 결과 파일:

- `reports/experiments_full/public_dataset_experiment_report.md`
- `reports/experiments_full/prompt_eval.jsonl`
- `reports/experiments_full/compaction_eval.jsonl`
- `reports/experiments_full/rag_eval.jsonl`

## Test 1. Prompt Compiler

목표:

한국어 입력을 Agent가 쓰기 쉬운 명세 구조로 바꾸는지 확인한다.

데이터:

Korean Chatbot Data 500개 샘플

결과:

| Metric | Result |
| --- | ---: |
| Required section pass rate | 100.0% |
| Avg output/input token ratio | 27.89x |
| Avg raw tokens | 18.9 |
| Avg prompt tokens | 485.7 |

해석:

- 현재 compiler는 모든 샘플에서 `Task Goal`, `Requirements`, `Constraints`, `Acceptance Criteria`, `Test Plan` 섹션을 생성했다.
- 짧은 챗봇 문답을 Agent 명세로 확장하기 때문에 token 수는 크게 증가한다.
- 따라서 이 기능은 token 절감용이 아니라 “모호한 한국어 입력을 작업 가능한 구조로 바꾸는 기능”으로 설명해야 한다.

## Test 2. Context Compaction

목표:

실제 한국어 대화 noise가 섞인 긴 context에서 핵심 목표, API 요구사항, 테스트 기준을 보존하면서 길이를 줄이는지 확인한다.

데이터:

고정 프로젝트 요구사항 + Korean Chatbot Data noise 200개 샘플

결과:

| Metric | Result |
| --- | ---: |
| Avg token reduction | 58.7% |
| Requirement preservation pass rate | 100.0% |
| Noise removal heuristic pass rate | 100.0% |
| Avg raw tokens | 351.7 |
| Avg compact tokens | 144.9 |

해석:

- Context Compaction은 현재 MVP에서 가장 강한 결과가 나왔다.
- 실제 대화형 noise를 섞어도 핵심 요구사항과 테스트 기준이 보존됐다.
- 이 결과는 “한국어 회의록/채팅/에러 로그를 Agent context로 넣기 전에 압축한다”는 프로젝트 당위성을 잘 뒷받침한다.

## Test 3. Document Wiki/RAG Retrieval

목표:

한국어 질문이 들어왔을 때 KorQuAD 문서 chunk 중 정답이 포함된 chunk를 검색할 수 있는지 확인한다.

데이터:

KorQuAD v1.0 dev set

결과:

| Metric | Result |
| --- | ---: |
| Recall@1 | 68.6% |
| Recall@3 | 78.2% |

해석:

- keyword 기반 baseline만으로도 Recall@3 78.2%가 나왔다.
- 다만 오타가 있거나 질문 어휘와 문서 어휘가 다를 때 retrieval이 흔들린다.
- Vector DB 없이도 MVP는 가능하지만, embeddings/BM25/reranking을 붙이면 개선 여지가 크다.

## Kaggle Audit

Kaggle CLI를 설치하고 실제 파일 목록을 확인했다.

### KcBERT Korean News Comments

```text
20190101_20200611_v2.txt: 12,477,266,991 bytes
```

결론:

- 약 12.47GB라서 현재 MVP 실험에는 과하다.
- 최종 발표 전 대규모 noise stress test가 필요할 때만 별도 다운로드를 권장한다.

### Korean Profanity Classification

```text
message.jsonl: 12,732 bytes
```

실제 다운로드 후 확인 결과:

- 파일 확장자는 `.jsonl`이지만 내부는 ZIP/Word 문서 구조였다.
- `word/document.xml` 안에 유의미한 텍스트가 없었다.

결론:

- 현재 시점에서는 본 실험에 부적합하다.
- Kaggle description과 실제 API 파일 상태가 다를 수 있음을 보여주는 좋은 리스크 사례다.

### Naver Dictionary Conversation of the Day

파일:

```text
conversation_titles.csv: 298,935 bytes
conversations.csv: 644,428 bytes
```

필드:

```text
date, conversation_id, kor_sent, eng_sent, qna_id
```

결론:

- 한영 병렬 대화 데이터로 확인됐다.
- Solar 기반 한국어 → 영어 Agent prompt 변환의 reference 데이터로 확장 가능하다.

### Korean Cuisine Chatbot

파일:

```text
korean_cuisine_chatbot_real_1k.json: 263,989 bytes
```

결론:

- 라이선스는 MIT로 가볍다.
- 다만 `user_input`이 영어 중심이라 KoBridge의 “한국어 입력 최적화” 실험에는 직접 적합하지 않다.

## 프로젝트 관점의 해석

이번 실험에서 가장 중요한 발견은 기능마다 평가 관점이 다르다는 점이다.

Prompt Compiler는 token을 줄이는 기능이 아니다. 짧고 모호한 한국어 입력을 더 길지만 실행 가능한 Agent 명세로 바꾸는 기능이다.

Context Compaction은 token 절감 효과가 명확하다. 실제 한국어 대화 noise를 섞은 실험에서 평균 58.7% token reduction이 나왔다.

Document Wiki/RAG는 MVP로 가능하다. keyword retrieval만으로 Recall@3 78.2%가 나왔고, embedding이나 reranking을 붙이면 발표용 개선 포인트도 분명하다.

## 다음 실험 제안

1. Solar API로 20개 샘플만 재실행해 local fallback과 품질 비교
2. BM25 또는 character n-gram retrieval 추가
3. KorQuAD 실패 케이스 20개 수동 분석
4. Naver 한영 병렬 데이터로 한국어→영어 변환 품질 평가
5. 실제 프로젝트 PDF를 Upstage Document Parse로 처리해 KorQuAD 결과와 함께 비교

## 발표용 한 문장

“KoBridge Harness는 공개 한국어 데이터셋으로 검증 가능했고, 특히 Context Compaction에서는 실제 한국어 대화 noise가 섞인 입력을 평균 58.7% 줄이면서 핵심 요구사항을 100% 보존했다. KorQuAD 기반 RAG baseline도 Recall@3 78.2%를 보여, Vector DB 없이도 MVP가 가능하다는 것을 확인했다.”
