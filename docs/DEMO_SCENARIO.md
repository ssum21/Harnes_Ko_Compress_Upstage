# Demo Scenario

## Scenario 1. Korean Request To Agent Prompt

Input:

```text
로그인 기능을 만들어줘. 회원가입도 되고 에러 메시지도 잘 나오게 해줘.
```

Command:

```powershell
python -m kobridge_harness.cli compile --input samples/korean_request.txt --output outputs/agent_prompt.md
```

Demo point:

- The output is not only translated.
- It becomes a task specification with requirements, constraints, acceptance criteria, and tests.

## Scenario 2. Long Context Compaction

Command:

```powershell
python -m kobridge_harness.cli compact --input samples/context_note.txt --output outputs/compact_context.md
python -m kobridge_harness.cli compile --input samples/context_note.txt --output outputs/context_agent_prompt.md
python -m kobridge_harness.cli report --raw samples/context_note.txt --compact outputs/compact_context.md --prompt outputs/context_agent_prompt.md --output reports/demo_report.md
```

Demo point:

- The raw context is noisy.
- The compact context preserves the agent-critical parts.
- The report turns this into a measurable comparison.

## Scenario 3. PDF To Markdown KB

Command:

```powershell
python -m kobridge_harness.cli parse-doc "C:\path\to\demo.pdf" --kb-dir kb
python -m kobridge_harness.cli ask-doc --kb-dir kb --question "이 문서의 핵심 요구사항을 정리해줘."
```

Demo point:

- A PDF becomes reusable agent memory.
- The same KB can be reused across sessions.

## Scenario 4. Agent Result Korean Summary

Command:

```powershell
python -m kobridge_harness.cli summarize-result --input outputs/agent_result.md --output outputs/result_summary_ko.md
```

Demo point:

- English agent output is converted back into Korean decision context.
- The user can quickly verify what changed and what remains risky.
