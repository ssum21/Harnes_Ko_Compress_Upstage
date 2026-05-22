# KoBridge Harness는 공개 데이터셋으로 검증 가능할까?

> Notion 업로드용 블로그 초안  
> 작성일: 2026-05-22  
> 프로젝트: KoBridge Harness

## 한 줄 결론

가능하다. 다만 “한국어 코딩 Agent 요청”만 모아둔 완벽한 공개 데이터셋은 거의 없기 때문에, KoBridge Harness의 기능을 세 부분으로 나누어 검증하는 방식이 가장 현실적이다.

1. 한국어 요청을 Agent-ready prompt로 바꾸는지
2. 긴 한국어 context를 핵심 정보 중심으로 압축하는지
3. 한국어 문서/지식 데이터에서 관련 chunk를 찾아 근거 기반 답변을 만드는지

즉, 하나의 만능 데이터셋을 찾기보다 `instruction`, `chat/noise`, `document QA` 데이터셋을 조합하는 것이 맞다.

---

## KoBridge Harness가 하는 일

KoBridge Harness는 한국어 사용자가 영어 중심 AI Agent를 더 잘 쓰도록 돕는 “Agent 주변 제어층”이다.

일반 번역 앱은 한국어 문장을 영어로 바꾸는 데서 끝난다. 하지만 Agent가 실제로 작업하려면 다음 정보가 더 중요하다.

- 목표: 무엇을 만들거나 고칠 것인가
- 요구사항: 반드시 들어가야 하는 기능은 무엇인가
- 제약조건: 건드리면 안 되는 파일, 유지해야 하는 구조는 무엇인가
- 성공 기준: 완료되었다고 판단할 수 있는 조건은 무엇인가
- 테스트 기준: 어떻게 검증할 것인가
- 근거 context: 문서나 회의록 중 어떤 부분을 참고해야 하는가

KoBridge Harness는 이 정보를 정리해서 OpenCode, Hermes, OpenClaw, Codex 같은 Agent에 전달하기 좋은 형태로 만든다.

```mermaid
flowchart LR
    A["한국어 요청/문서"] --> B["KoBridge Harness"]
    B --> C["Compact Context"]
    B --> D["Agent-ready English Prompt"]
    B --> E["Markdown KB / RAG Chunks"]
    C --> F["AI Agent"]
    D --> F
    E --> F
    F --> G["작업 결과"]
    G --> H["한국어 요약 / 평가 리포트"]
```

---

## 공개 데이터셋 후보 요약

| 우선순위 | 데이터셋 | 출처 | 규모/특징 | KoBridge 활용 | 적합도 |
| --- | --- | --- | --- | --- | --- |
| 1 | KorQuAD 2.1 | 공식 사이트 | Wikipedia article 47,957개, QA 102,960쌍 | 문서 Wiki/RAG, chunk retrieval, 근거 기반 QA 평가 | 매우 높음 |
| 2 | KoAlpaca-RealQA | Hugging Face | 실제 한국어 사용자 instruction 기반, 10K-100K 규모, CC-BY-SA-4.0 | 한국어 요청 → Agent-ready prompt 변환 실험 | 높음 |
| 3 | Bingsu/ko_alpaca_data | Hugging Face | 49,620 rows, `instruction/input/output`, CC-BY-NC-4.0 | Prompt Compiler 초기 실험 | 높음 |
| 4 | Korean Chatbot Data | Korpora | 11,876개 QA-style chat pair | 자연스러운 한국어 요청/질문 샘플 | 중간 |
| 5 | KcBERT Korean News Comments | Kaggle | 정제된 한국어 뉴스 댓글 corpus | 노이즈 많은 한국어 context, compaction stress test | 중간 |
| 6 | Korean Profanity Classification | Kaggle | 한국어 채팅 욕설/정상 분류 TSV, 대규모 | 안전 필터, 불필요/유해 발화 제거 실험 | 보조 |
| 7 | Multi-Language Dialogue Dataset | Kaggle | 한국어 포함 다국어 대화 | 한국어↔영어 변환, cross-lingual prompt 실험 | 보조 |
| 8 | KLUE | Hugging Face | 한국어 NLU benchmark | 요구사항 보존율/분류형 평가 보조 | 보조 |

---

## 1순위: KorQuAD로 Document Wiki/RAG 검증

가장 강력한 후보는 KorQuAD다. KorQuAD 2.0/2.1은 한국어 Machine Reading Comprehension 데이터셋이며, 짧은 문단이 아니라 Wikipedia article 전체에서 답을 찾아야 한다. 공식 설명에 따르면 KorQuAD 2.1은 Wikipedia article 47,957개와 QA 102,960쌍으로 구성되어 있고, training set 83,486개, dev set 10,165개의 질의응답쌍을 제공한다.

출처: https://korquad.github.io/

KoBridge Harness 관점에서 좋은 이유:

- 긴 문서에서 필요한 근거를 찾아야 하므로 RAG 실험에 맞다.
- 정답 QA가 있기 때문에 retrieval 결과와 답변 품질을 평가할 수 있다.
- HTML tag, 표, 리스트가 포함되어 있어 문서 구조 이해 실험에도 쓸 수 있다.

주의점:

- 공식 training set은 6.4GB로 크다.
- MVP 데모에서는 전체를 받기보다 dev set 또는 Hugging Face의 `KorQuAD/squad_kor_v1`, `KorQuAD/squad_kor_v2` 같은 작은 변형부터 쓰는 편이 낫다.
- PDF 그 자체를 parse하는 실험은 아니므로, Upstage Document Parse 데모에는 별도 공개 PDF 1~2개를 추가하는 것이 좋다.

추천 실험:

1. KorQuAD article을 Markdown KB로 변환한다.
2. 문서를 1,000~1,500자 chunk로 나눈다.
3. 질문을 입력하면 keyword retrieval로 관련 chunk를 찾는다.
4. Solar가 chunk 기반 한국어 답변을 생성한다.
5. gold answer와 비교해 “근거가 맞는지”를 체크한다.

---

## 2순위: KoAlpaca 계열로 Prompt Compiler 검증

KoAlpaca 계열 데이터셋은 한국어 instruction을 다루기 때문에 “한국어 요청을 Agent-ready prompt로 정리한다”는 기능 검증에 잘 맞다.

### KoAlpaca-RealQA

출처: https://huggingface.co/datasets/beomi/KoAlpaca-RealQA

특징:

- 실제 한국어 사용자 입력을 반영한 instruction dataset이다.
- Hugging Face dataset card 기준 license는 CC-BY-SA-4.0이다.
- `instruction`과 `response` 구조로 한국어 사용자 요청을 확인할 수 있다.
- 단, 접근 조건 동의가 필요할 수 있다.

KoBridge 활용:

- `instruction`을 KoBridge의 `compile` 입력으로 넣는다.
- 출력이 `Goal / Requirements / Constraints / Acceptance Criteria / Test Plan`을 포함하는지 평가한다.
- 일반 질문 데이터가 많기 때문에, 개발 요청처럼 보이는 샘플만 필터링하거나 별도 synthetic coding request를 섞으면 더 좋다.

### Bingsu/ko_alpaca_data

출처: https://huggingface.co/datasets/Bingsu/ko_alpaca_data

특징:

- 49,620 rows
- 필드: `instruction`, `input`, `output`
- license: CC-BY-NC-4.0
- 한국어 instruction 실험을 빠르게 시작하기 좋다.

KoBridge 활용:

- Prompt Compiler의 입력 다양성을 확보한다.
- `instruction + input`을 한국어 요청으로 보고, KoBridge가 Agent 명세 구조로 바꾸는지 확인한다.
- 비상업/수업/프로토타입 용도에는 적합하지만, 라이선스가 비상업 조건이므로 공개 배포/상업화에는 주의해야 한다.

---

## 3순위: Kaggle 데이터셋으로 노이즈와 현실성 보강

Kaggle에는 KoBridge Harness의 핵심 기능을 직접 평가할 완벽한 데이터셋은 적지만, 보조 실험에는 충분히 쓸 수 있는 한국어 데이터가 있다.

### KcBERT Pre-Training Corpus: Korean News Comments

출처: https://www.kaggle.com/datasets/junbumlee/kcbert-pretraining-corpus-korean-news-comments

활용 아이디어:

- 댓글은 짧고 노이즈가 많다.
- 긴 회의록이나 대화 context에 섞이는 불필요 발화를 시뮬레이션하기 좋다.
- Context Compaction Engine이 핵심 요구사항은 보존하고 주변 잡음을 줄이는지 확인할 수 있다.

추천 실험:

1. 프로젝트 요구사항 문장 5개를 만든다.
2. KcBERT 댓글 20~50개를 noise로 섞는다.
3. `compact` 명령으로 압축한다.
4. 요구사항, 제약조건, 테스트 기준이 살아 있는지 체크한다.

### Korean Profanity Classification

출처: https://www.kaggle.com/datasets/tanat05/korean-hate-chat-data

활용 아이디어:

- 한국어 채팅 메시지가 욕설/정상으로 라벨링되어 있다.
- Harness에 “Agent에게 넘기지 않을 발화”를 걸러내는 safety pre-filter를 붙일 때 유용하다.
- MVP 필수 기능은 아니고 확장 기능에 가깝다.

### Multi-Language Dialogue Dataset

출처: https://www.kaggle.com/datasets/thedevastator/multi-language-dialogue-dataset-for-gpt-4

활용 아이디어:

- 한국어가 포함된 다국어 대화 데이터다.
- 한국어 요청을 영어 Agent prompt로 바꾸는 cross-lingual 실험에 쓸 수 있다.
- 다만 GPT 생성 데이터이므로 실제 사용자 한국어의 거칠고 불완전한 표현을 검증하는 데는 한계가 있다.

---

## Kaggle API 토큰 사용 방법

현재 로컬 환경에는 Kaggle CLI가 설치되어 있지 않다. Kaggle 공식 CLI는 `pip install kaggle`로 설치할 수 있고, 2026년 기준 CLI 인증 안내에서는 OAuth 또는 `KAGGLE_API_TOKEN` 환경변수 방식을 안내한다.

공식 CLI: https://github.com/Kaggle/kaggle-cli

PowerShell 예시:

```powershell
python -m pip install kaggle
$env:KAGGLE_API_TOKEN="<Kaggle API token>"
kaggle datasets download -d junbumlee/kcbert-pretraining-corpus-korean-news-comments -p data/raw/kaggle/kcbert --unzip
kaggle datasets download -d tanat05/korean-hate-chat-data -p data/raw/kaggle/korean-hate-chat --unzip
```

보안 주의:

- API token은 `.env`, README, Notion, GitHub commit에 넣지 않는다.
- 이미 채팅이나 문서에 노출된 token은 재발급하는 편이 안전하다.
- 저장소에는 `.env.example`처럼 빈 placeholder만 둔다.

---

## Hugging Face 데이터셋 사용 방법

Hugging Face 데이터셋은 `datasets` 패키지로 불러올 수 있다.

```powershell
python -m pip install datasets
```

KoAlpaca 예시:

```python
from datasets import load_dataset

ds = load_dataset("Bingsu/ko_alpaca_data", split="train")
sample = ds[0]

korean_request = sample["instruction"]
if sample.get("input"):
    korean_request += "\n\n" + sample["input"]

print(korean_request)
```

이 값을 KoBridge Harness에 넣으면 된다.

```powershell
python -m kobridge_harness.cli compile --text "건강을 유지하기 위한 세 가지 팁을 알려주세요." --output outputs/agent_prompt.md
```

---

## 실험 설계

### 실험 A. 한국어 요청 최적화

목표:

- 한국어 instruction이 Agent-ready prompt로 바뀌는지 확인한다.

데이터:

- KoAlpaca-RealQA
- Bingsu/ko_alpaca_data
- Korean Chatbot Data

평가:

- Goal이 명확한가
- Requirements가 bullet/numbered list로 분리되는가
- Constraints가 생기는가
- Acceptance Criteria가 생기는가
- Test Plan이 생기는가

성공 기준:

- 원본보다 길어지더라도 Agent가 실행하기 쉬운 명세가 되면 성공이다.
- 단순 번역이 아니라 “작업 명세화”가 되어야 한다.

### 실험 B. Context Compaction

목표:

- 긴 한국어 context에서 핵심 목표/요구사항/제약조건/테스트 기준을 보존하면서 길이를 줄인다.

데이터:

- 직접 만든 프로젝트 회의록
- KcBERT Korean News Comments를 noise로 섞은 데이터
- Korean Chatbot Data 일부

평가:

- token 추정량 감소율
- 요구사항 보존율
- 불필요 발화 제거율
- Agent가 읽었을 때 바로 행동 가능한지

성공 기준:

- compact context가 원문보다 짧다.
- 핵심 요구사항과 금지사항이 누락되지 않는다.

### 실험 C. Document Wiki/RAG

목표:

- 한국어 문서에서 관련 chunk를 찾아 근거 기반 답변을 만든다.

데이터:

- KorQuAD 2.1 dev set
- 공개 PDF 1~2개
- 프로젝트 기획서 PDF

평가:

- 질문과 관련된 chunk가 검색되는가
- 답변이 근거 chunk를 인용하는가
- gold answer 또는 사람이 기대한 답과 맞는가

성공 기준:

- 질문에 대해 관련 chunk id를 반환한다.
- Solar 답변이 검색된 chunk 안의 정보만 사용한다.

---

## 최종 추천 조합

시간이 부족한 MVP라면 다음 조합이 가장 효율적이다.

1. Prompt Compiler: `Bingsu/ko_alpaca_data` 20개 샘플
2. Context Compaction: 프로젝트 회의록 + `KcBERT Korean News Comments` noise 샘플
3. Document Wiki/RAG: `KorQuAD 2.1 dev set` 또는 `KorQuAD/squad_kor_v1`
4. Document Parse 데모: 프로젝트 기획서 PDF 또는 공개 PDF 1개
5. 평가 리포트: token 추정량, 압축률, 요구사항 보존 체크리스트

이 조합이면 “한국어 입력과 문서를 Agent-ready context로 바꾸는 Harness”라는 프로젝트 기획을 실제 데이터로 입증할 수 있다.

---

## 블로그용 요약 문단

KoBridge Harness는 한국어를 단순히 영어로 번역하는 도구가 아니다. 한국어 사용자가 AI Agent에게 일을 맡길 때 필요한 목표, 요구사항, 제약조건, 성공 기준, 테스트 기준을 구조화하고, 긴 회의록이나 문서를 Agent가 읽기 좋은 compact context로 바꾸는 Harness다. 공개 데이터셋을 조사해본 결과, 하나의 데이터셋만으로 모든 기능을 검증하기는 어렵지만 KorQuAD, KoAlpaca, Korean Chatbot Data, Kaggle의 KcBERT 댓글 corpus를 조합하면 충분히 현실적인 MVP 검증이 가능하다. 특히 KorQuAD는 한국어 문서 기반 QA와 RAG 품질 평가에 적합하고, KoAlpaca 계열 데이터는 한국어 instruction을 Agent-ready prompt로 바꾸는 실험에 적합하다. 따라서 KoBridge Harness는 공개 데이터셋만으로도 “가능한 프로젝트”이며, 최종 데모에서는 데이터셋 기반 실험과 실제 프로젝트 PDF 기반 데모를 함께 보여주는 구성이 가장 설득력 있다.

---

## 참고 링크

- KorQuAD: https://korquad.github.io/
- Korean Chatbot Data by Korpora: https://ko-nlp.github.io/Korpora/en-docs/corpuslist/korean_chatbot_data.html
- KoAlpaca-RealQA: https://huggingface.co/datasets/beomi/KoAlpaca-RealQA
- Bingsu/ko_alpaca_data: https://huggingface.co/datasets/Bingsu/ko_alpaca_data
- KLUE Benchmark: https://huggingface.co/klue
- KcBERT Kaggle dataset: https://www.kaggle.com/datasets/junbumlee/kcbert-pretraining-corpus-korean-news-comments
- Korean Profanity Classification Kaggle dataset: https://www.kaggle.com/datasets/tanat05/korean-hate-chat-data
- Multi-Language Dialogue Kaggle dataset: https://www.kaggle.com/datasets/thedevastator/multi-language-dialogue-dataset-for-gpt-4
- Kaggle CLI: https://github.com/Kaggle/kaggle-cli
