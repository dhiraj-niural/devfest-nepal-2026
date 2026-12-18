import json
import unittest
from unittest.mock import patch

import model
from package import diagnosis


class DiagnosisTests(unittest.TestCase):
    def test_live_stages_match_final_result(self):
        saved = json.loads((model.ROOT/'recordings/E2B-1.json').read_text(encoding="utf-8"))
        events = []
        with patch.object(model, "transcribe", return_value=saved["voice"]), \
                patch.object(model, "read_board", return_value=saved["board"]), \
                patch.object(model, "make_quiz", return_value=saved["quiz"]) as quiz:
            result = model.run("E2B", b"wav", b"png",
                               completed=lambda *args: events.append(args))
        self.assertEqual(events, [(key, result[key], result["ms"][key])
                                  for key in ("voice", "board", "quiz")])
        quiz.assert_called_once_with(saved["model"], saved["board"]["call"]["arguments"]["routes"],
                                     saved["voice"])

    def test_experiment_controls(self):
        for size in model.MODELS:
            folder = model.ROOT/'recordings'
            original = json.loads((folder/f'{size}-1.json').read_text(encoding="utf-8"))
            data = diagnosis(size, original)
            self.assertEqual(data["fresh"], ["River"]*3)
            self.assertEqual(data["probes"]["totals supplied"], "Hill")
            record = json.loads((folder/f'{size}-probe.json').read_text(encoding="utf-8"))
            rows = original["board"]["call"]["arguments"]["routes"]
            for trace in record["fresh"]:
                self.assertEqual(trace["board"]["call"]["arguments"]["routes"], rows)
                self.assertEqual(trace["voice"], original["voice"])
            base = record["probes"][0]
            orders = set()
            picks = []
            for p in record["probes"]:
                if p["kind"].startswith("choices "):
                    self.assertEqual(p["prompt"], base["prompt"])
                if not (p["kind"] == "unchanged" or p["kind"].startswith("rows ")):
                    continue
                self.assertEqual(p["tool"], base["tool"])
                body = p["prompt"].split("\nRoutes: ")[1].split("\nNetwork update: ")[0]
                self.assertEqual(p["prompt"].replace(body, json.dumps(rows)), base["prompt"])
                changed = json.loads(body)
                self.assertCountEqual(changed, rows)
                orders.add(tuple(r["name"] for r in changed))
                args = p["result"]["call"]["arguments"]
                self.assertEqual(args["offline"], [])
                picks.append(args["fastest"])
            self.assertEqual(len(orders), 6)
            self.assertEqual(picks.count("Hill"), 3)

    def test_separate_arithmetic_task(self):
        samples = json.loads((model.ROOT/'recordings/E4B-totals.json').read_text(encoding="utf-8"))
        for sample in samples:
            self.assertEqual(sample["result"]["call"]["arguments"],
                             dict(River=12, Hill=9, Park=16, fastest="River"))
