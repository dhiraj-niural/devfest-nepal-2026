import base64
import json
import unittest
from unittest.mock import patch
import combined


class CombinedTests(unittest.TestCase):
    def test_one_request_with_both_raw_inputs(self):
        for style in combined.PROMPTS:
            with self.subTest(style=style), patch.object(combined, "post", return_value={}) as post:
                combined.run("E2B", b"WAV", b"PNG", style)
                post.assert_called_once()
                endpoint, data, mime = post.call_args.args
                self.assertEqual(endpoint, "/v1/chat/completions")
                body = json.loads(data)
                self.assertEqual(len(body["messages"]), 1)
                image, audio, text = body["messages"][0]["content"]
                self.assertEqual(base64.b64decode(image["image_url"]["url"].split(",")[1]), b"PNG")
                self.assertEqual(base64.b64decode(audio["input_audio"]["data"]), b"WAV")
                self.assertEqual(text["text"], combined.PROMPTS[style])
                self.assertNotRegex(data.decode(), "River|Hill|Park")
                self.assertEqual("tools" in body, style == "tool")

    def test_recorded_inputs(self):
        cases = json.loads((combined.ASSETS.parent/"recordings/combined.json").read_text(encoding="utf-8"))
        for size, tag in combined.MODELS.items():
            for key, prompt in combined.PROMPTS.items():
                self.assertEqual(len(cases[size][key]), 3)
                for record in cases[size][key]:
                    self.assertEqual(record["response"]["model"], tag)
                    self.assertEqual(record["prompt"], prompt)
                    self.assertEqual(len(record["response"]["choices"]), 1)
