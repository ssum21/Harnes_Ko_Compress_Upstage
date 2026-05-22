# Public Dataset Experiment Runbook

This runbook runs KoBridge Harness against real public Korean datasets.

## Datasets

- Korean Chatbot Data: real Korean QA-style chat pairs from `songys/Chatbot_data`
- KorQuAD v1.0 dev: Korean machine reading comprehension data

The runner downloads small public files directly:

- `ChatbotData.csv`
- `KorQuAD_v1.0_dev.json`

## Run

```powershell
python scripts/run_public_dataset_experiments.py
```

Outputs:

```text
reports/experiments/
  public_dataset_experiment_report.md
  prompt_eval.jsonl
  compaction_eval.jsonl
  rag_eval.jsonl
```

## What It Tests

### Prompt Compiler

Uses Korean Chatbot Data questions and answers as Korean user inputs.

Metrics:

- required section pass rate
- output/input token ratio
- average raw tokens
- average compiled prompt tokens

### Context Compaction

Mixes known project requirements with real Korean chat noise.

Metrics:

- token reduction
- goal/API/test preservation
- noise removal heuristic

### Document Wiki/RAG Retrieval

Uses KorQuAD questions, contexts, and gold answers.

Metrics:

- Recall@1: gold answer string appears in the top retrieved chunk
- Recall@3: gold answer string appears in one of the top three chunks

## Optional Kaggle Extension

For larger noisy text experiments, install Kaggle CLI and download Kaggle datasets.

```powershell
python -m pip install kaggle
$env:KAGGLE_API_TOKEN="<token>"
kaggle datasets download -d junbumlee/kcbert-pretraining-corpus-korean-news-comments -p data/raw/kaggle/kcbert --unzip
```

Do not commit Kaggle tokens or downloaded raw datasets.
