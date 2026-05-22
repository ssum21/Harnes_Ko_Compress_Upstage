import unittest

from kobridge_harness.prompts import offline_compile_prompt, offline_compact_context
from kobridge_harness.text_utils import estimate_tokens, split_sentences


class TextUtilsTests(unittest.TestCase):
    def test_estimate_tokens_counts_korean_text(self) -> None:
        self.assertGreater(estimate_tokens("로그인 기능을 만들어줘"), 0)

    def test_split_sentences_handles_newlines(self) -> None:
        self.assertEqual(split_sentences("첫 문장입니다.\n둘째 문장입니다."), ["첫 문장입니다.", "둘째 문장입니다."])

    def test_offline_compile_contains_agent_sections(self) -> None:
        output = offline_compile_prompt("로그인 기능을 만들어줘. 회원가입도 가능해야 해.")
        self.assertIn("Task Goal", output)
        self.assertIn("Acceptance Criteria", output)

    def test_offline_compact_preserves_project_terms(self) -> None:
        output = offline_compact_context("잡담입니다. Solar API로 한국어 요청을 변환한다.")
        self.assertIn("Solar API", output)


if __name__ == "__main__":
    unittest.main()
