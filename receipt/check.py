"""Run offline contract tests with python3 receipt/check.py."""
import json
import unittest
from unittest.mock import patch

import server


class ReceiptTests(unittest.TestCase):
    def test_replay_without_inference(self):
        with patch("server.infer", side_effect=AssertionError):
            result = server.run("replay")
        self.assertEqual(result["mode"], "replay")
        self.assertEqual(result["calls"][0]["function"]["arguments"], {
            "merchant": "RIDGE CAFE", "date": "2026-12-18",
            "currency": "NPR", "total": 750,
        })

    def test_replay_rejects_changed_request(self):
        with patch("server.MODEL", "other-model"), self.assertRaises(ValueError):
            server.run("replay")

    def test_command_is_part_of_request(self):
        command = "Read the receipt and draft the expense."
        payload = json.loads(server.request_bytes(command))
        self.assertTrue(payload["messages"][0]["content"].startswith(command))
        with self.assertRaises(ValueError):
            server.run("replay", command)

    def test_prompt_has_image_and_no_answer_key(self):
        payload = json.loads(server.request_bytes())
        self.assertTrue(payload["messages"][0].pop("images")[0])
        for text in ("RIDGE CAFE", "2026-12-18", "NPR", "750"):
            self.assertNotIn(text, json.dumps(payload))

    def test_live_rejects_invalid_tool_calls(self):
        for calls in ([], [{"function": {"name": "submit_expense"}}],
                      [{"function": {"name": "fill_expense", "arguments": {}}}],
                      [{}, {}]):
            with patch("server.infer", return_value={"calls": calls}) as infer:
                with self.assertRaises(ValueError):
                    server.run("live")
                infer.assert_called_once()


if __name__ == "__main__":
    unittest.main()
