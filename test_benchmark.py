import io
import json
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import benchmark
import challenge
import lab
import solution


class ComparisonTests(unittest.TestCase):
    def test_same_requests_across_models(self):
        requests = []

        def local(request, timeout):
            body = json.loads(request.data)
            requests.append((body.pop("model"), body))
            choice = body["format"]["properties"]["save"]["enum"][0]
            response = dict(message=dict(content=json.dumps({"save": choice})),
                            prompt_eval_count=100, eval_count=10)
            return io.BytesIO(json.dumps(response).encode())

        with patch("lab.urlopen", side_effect=local):
            for model in [lab.MODEL, benchmark.LARGER]:
                rows = list(benchmark.measure(model, 1))
                self.assertEqual(len(rows), 15)
                for row in rows:
                    n = 2 if row["stage"] in ("verify", "trim") else 1
                    self.assertEqual((row["inputs"], row["outputs"]), (100*n, 10*n))
                    self.assertEqual(row["passed"], row["agenda"] == [row["expected"]])
        self.assertEqual(len(requests), 42)
        for (small, a), (large, b) in zip(requests[:21], requests[21:]):
            self.assertEqual((small, large), (lab.MODEL, benchmark.LARGER))
            self.assertEqual(a, b)

    def test_no_replay_substitution(self):
        with self.assertRaisesRegex(ValueError, "No recording"):
            lab.run(mode="replay", model=benchmark.LARGER)

    def test_cost_includes_misses(self):
        row = dict(stage="verify", inputs=100, outputs=10, seconds=0.5, passed=False)
        self.assertIn("n/a", benchmark.summary([row]))
        self.assertIn("220.0", benchmark.summary([row, dict(row, passed=True)]))

    def test_reference_retry(self):
        with redirect_stdout(io.StringIO()):
            self.assertTrue(challenge.check(solution.save_verified))
            self.assertFalse(challenge.check(lambda key, save, read: save(key) == "accepted"))
