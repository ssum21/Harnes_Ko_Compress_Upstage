# Beginner Guide To KoBridge Harness

## 1. Mental Model

Harness Engineering is the work around the model or agent.

For this project, the agent can be OpenCode, Hermes, OpenClaw, Codex, or any LLM coding agent. KoBridge Harness prepares the context before the agent acts and summarizes the result after the agent acts.

```mermaid
flowchart LR
    A["Korean request or document"] --> B["KoBridge Harness"]
    B --> C["Compact context"]
    B --> D["Agent-ready English prompt"]
    B --> E["Markdown KB"]
    C --> F["External AI Agent"]
    D --> F
    E --> F
    F --> G["Agent output"]
    G --> H["Korean summary and evaluation report"]
```

## 2. First Milestone

Build a CLI, not a large service.

The CLI should prove that the harness has repeatable commands:

- `compile`: Korean request to English agent prompt
- `compact`: long Korean context to compact context
- `parse-doc`: PDF to Markdown KB
- `ask-doc`: retrieve KB chunks and answer
- `summarize-result`: English agent result to Korean summary
- `report`: token and quality comparison

## 3. Recommended Development Order

### Step A. Run Offline First

Use `--offline` to verify the flow without spending API credits.

```powershell
python -m kobridge_harness.cli compile --input samples/korean_request.txt --output outputs/agent_prompt.md --offline
python -m kobridge_harness.cli compact --input samples/context_note.txt --output outputs/compact_context.md --offline
python -m kobridge_harness.cli compile --input samples/context_note.txt --output outputs/context_agent_prompt.md --offline
python -m kobridge_harness.cli report --raw samples/context_note.txt --compact outputs/compact_context.md --prompt outputs/context_agent_prompt.md --output reports/demo_report.md
```

Expected result:

- `outputs/agent_prompt.md` contains Goal, Requirements, Constraints, Acceptance Criteria, and Test Plan.
- `outputs/compact_context.md` contains only project-relevant context.
- `reports/demo_report.md` contains token estimates and a quality checklist.

### Step B. Add Solar Calls

Set the API key only in your shell.

```powershell
$env:UPSTAGE_API_KEY="up_..."
```

Then remove `--offline`:

```powershell
python -m kobridge_harness.cli compile --input samples/korean_request.txt --output outputs/agent_prompt.md
python -m kobridge_harness.cli compact --input samples/context_note.txt --output outputs/compact_context.md
```

If this fails with 401 or 403, the key may not have access to the selected API or model.

### Step C. Add Document Parse

Choose one small PDF for the demo.

```powershell
python -m kobridge_harness.cli parse-doc "C:\path\to\demo.pdf" --kb-dir kb
```

Expected KB structure:

```text
kb/
  SCHEMA.md
  index.md
  log.md
  demo.md
  chunks/
    demo-001.md
    demo-002.md
```

Then ask a question:

```powershell
python -m kobridge_harness.cli ask-doc --kb-dir kb --question "이 문서에서 Context Compaction이 왜 필요한지 설명해줘."
```

### Step D. Connect To An Agent

For the first demo, do not build direct OpenCode/Hermes/OpenClaw integration.

Use this manual harness loop:

1. Run `compile`.
2. Copy `outputs/agent_prompt.md` into the external agent.
3. Save the agent result to `outputs/agent_result.md`.
4. Run `summarize-result`.

```powershell
python -m kobridge_harness.cli summarize-result --input outputs/agent_result.md --output outputs/result_summary_ko.md
```

This is enough to demonstrate Harness Engineering because the project controls input quality, context size, memory, and evaluation.

## 4. Evaluation Checklist

Use the checklist in `reports/demo_report.md`.

Minimum final report items:

- Raw Korean input token estimate
- Compact context token estimate
- Agent-ready prompt token estimate
- Compression ratio
- Preserved requirements
- Preserved constraints
- Preserved acceptance criteria
- One example where the harness output is clearer than direct Korean input
- One risk or failure case

## 5. Team Work Split

If three people split the work:

- Member A: `compile` and `summarize-result`
- Member B: `compact` and `report`
- Member C: `parse-doc`, `ask-doc`, and KB demo

Merge strategy:

- Keep all commands in the same CLI.
- Share sample inputs under `samples/`.
- Save demo outputs under `outputs/`.
- Save evaluation under `reports/`.

## 6. Final Demo Script

1. Show original Korean request.
2. Run `compile`.
3. Show generated English Agent-ready prompt.
4. Show long Korean context.
5. Run `compact`.
6. Show token report.
7. Run `parse-doc` on a Korean PDF.
8. Run `ask-doc`.
9. Explain that KoBridge Harness is the reusable control layer around the agent.
