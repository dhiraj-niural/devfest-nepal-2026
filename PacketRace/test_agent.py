import json
import unittest
from unittest.mock import Mock, patch

import model
from agent import Session, check_update, deliver, needs_review, check_board
from compare import FILE, TAG, score, simulate
from stress import scores


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(FILE.read_text(encoding="utf-8"))
        self.first = self.data["optimized"][0]
        self.routes = check_board(self.first["board"]["call"])

    def test_reproduce(self):
        notes = [(model.ASSETS/f"note{i}.wav").read_bytes() for i in range(3)]
        rows = score(self.data, (model.ASSETS/"board.png").read_bytes(), notes)
        self.assertEqual([(r["correct"], r["calls"], r["tokens"]) for r in rows],
                         [(2,9,2291), (3,9,2291), (3,7,1004)])

    def test_only_reviewed_boards_cached(self):
        session = Session(TAG)
        with patch("model.read_board", return_value=self.first["board"]) as read, \
                patch("model.transcribe", return_value="Hill is down") as hear, \
                patch("agent.closures", return_value=self.first["update"]) as parse:
            for img in (b"A", b"A", b"B"):
                session.observe(img, b"note")
            self.assertEqual((read.call_count, hear.call_count, parse.call_count), (2,3,3))
            read.return_value = {"call": {"name": "unknown"}}
            for _ in range(2):
                with self.assertRaises(ValueError):
                    session.observe(b"C", b"note")
            self.assertEqual(read.call_count, 4)

    def test_uncertain(self):
        for value in [["Hill", "Hill"], ["Sky"], "Hill", [1], None]:
            self.assertIsNone(check_update({"name":"set_closures",
                "arguments":{"offline":value,"unclear":False}}, ["Hill"]))
        for unclear in [True, 0, "false", None]:
            self.assertIsNone(check_update({"name":"set_closures",
                "arguments":{"offline":[],"unclear":unclear}}, ["Hill"]))

    def test_no_duplicate(self):
        self.assertEqual(simulate(self.data, "timeout")["path"], ["Hill"])
        self.assertEqual(simulate(self.data, "rejected before send")["path"], ["Hill","River"])
        send = Mock(return_value="rejected before send")
        for closed in [None, ["River","Hill","Park"]]:
            deliver(self.routes, closed, send)
        send.assert_not_called()
        self.assertEqual(deliver(self.routes, [], send), "Stopped after two rejections")
        self.assertEqual(send.call_count, 2)

    def test_guard(self):
        stress = json.loads((model.ROOT/"recordings/stress.json").read_text(encoding="utf-8"))
        self.assertEqual(sum(r["ok"] for r in scores(stress)), 15)
        self.assertTrue(all(r["ok"] for r in scores(stress, True)))
        for report in ["28ms on Park", "0.1 seconds for Hill", "River 9 MS", ""]:
            self.assertTrue(needs_review(report))
        with patch("model.read_board", return_value=self.first["board"]), \
                patch("model.transcribe", return_value="Park 3ms"), patch("agent.closures") as ask:
            self.assertNotIn("update", Session(TAG).observe(b"img", b"note"))
            ask.assert_not_called()
