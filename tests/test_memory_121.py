"""All model outputs in these tests are offline fixtures."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import gateway


class ModelStatus(unittest.TestCase):
    def test_incomplete(self):
        fixtures = {
            "chat": {"choices":[{"finish_reason":"length","message":{"content":"Draft"}}]},
            "responses": {"status":"incomplete","output":[{"type":"message","content":[{"text":"Draft"}]}]},
            "gemini": {"candidates":[{"finishReason":"MAX_TOKENS","content":{"parts":[{"text":"Draft"}]}}]},
            "anthropic": {"stop_reason":"max_tokens","content":[{"text":"Draft"}]},
            "ollama": {"done_reason":"length","message":{"content":"Draft"}}
        }
        for wire, data in fixtures.items():
            with self.subTest(wire=wire):
                result = gateway.parse(data, wire, "", "fixture", "")
                self.assertTrue(result.get("incomplete"))
                self.assertEqual(result["answer"], "Draft")

    def test_complete(self):
        data = {"choices":[{"finish_reason":"stop","message":{"content":"Answer"}}]}
        self.assertEqual(gateway.parse(data, "chat", "", "fixture", ""),
                         {"answer":"Answer","model":"fixture","usage":None})


if __name__ == "__main__":
    unittest.main()
