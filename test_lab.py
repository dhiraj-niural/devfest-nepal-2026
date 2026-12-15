import unittest
from itertools import product
from lab import run


class LabTests(unittest.TestCase):
    def test_replay_matrix(self):
        for case, compact, verify, reuse, restrict, fault in product(
                range(3), (False, True), (False, True), (False, True),
                (False, True), ("none", "once", "always")):
            result = run(case, compact, verify, reuse, "replay", fault, restrict)
            retry = verify and fault != "none"
            self.assertEqual(result["attempts"], 1 + retry)
            self.assertEqual(len(result["calls"]), 1 + (retry and not reuse))
            persisted = fault == "none" or (fault == "once" and verify)
            self.assertEqual(result["success"], persisted and (case != 2 or restrict))

    def test_budget(self):
        for case in range(3):
            result = run(case, True, True, True, "replay", "once", True)
            self.assertTrue(result["success"])
            self.assertLess(result["tokens"], 200)
