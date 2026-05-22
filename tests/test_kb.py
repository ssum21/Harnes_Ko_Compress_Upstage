from pathlib import Path
import unittest

from kobridge_harness.kb import build_kb, retrieve_chunks


class KbTests(unittest.TestCase):
    def test_build_and_retrieve_kb(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            build_kb(
                "Context Compaction은 긴 한국어 회의록에서 핵심 요구사항을 보존합니다.",
                "demo.md",
                tmp_path,
            )
            chunks = retrieve_chunks(tmp_path, "Context Compaction 요구사항")
            self.assertTrue(chunks)
            self.assertIn("Context Compaction", chunks[0].text)


if __name__ == "__main__":
    unittest.main()
