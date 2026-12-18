"""Replay and loopback tests. No model installation or external requests."""

import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from itertools import combinations
from unittest.mock import patch

from . import show


class DemoShow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = show.evidence()
        cls.html = show.OUT.read_text(encoding="utf-8")
        cls.data = json.loads(cls.html.split("const D=", 1)[1].split(";\n", 1)[0])

    def test_route_readout(self):
        base = self.rows["E2B-together"]
        self.assertEqual(base["raw"]["hits"], 35)
        self.assertEqual(base["checked"]["hits"], 65)
        self.assertEqual(base["raw"]["consistent"], 14)
        self.assertEqual(base["raw"]["wrong_same"], 7)
        self.assertEqual([sum(r["correct"] for r in g) for g in base["groups"]].count(5), 7)
        self.assertEqual(sum(all(r["raw"] is None for r in g) for g in base["groups"]), 2)
        self.assertEqual(sum(r["fixed"] for g in base["groups"] for r in g), 65)
        for trial in base["groups"][0]:
            self.assertEqual(trial["raw"], ((), "River"))
            self.assertEqual(trial["checked"], ((), "Hill"))
        self.assertTrue(all(t["raw"] == (("Hill", "Park"), "River") for t in base["groups"][4]))

    def test_every_retry_budget(self):
        group = self.rows["E2B-transcribe"]["groups"][2]
        self.assertTrue(all(t["raw"][1] == "River" for t in group))
        self.assertEqual([i + 1 for i, t in enumerate(group) if not t["correct"]], [3])
        for k, expected in enumerate([(4, 4), (10, 6), (10, 4), (5, 1), (1, 0)], 1):
            groups = list(combinations([t["correct"] for t in group], k))
            self.assertEqual((sum(map(any, groups)), sum(map(all, groups))), expected)

    def test_booking(self):
        for stage, pick, stored in [("baseline", "H8", []), ("reuse", "H8", ["H8"]),
                                    ("limit", "C3", ["C3"])]:
            run = show.booking(2, stage, "replay")
            self.assertEqual((run["pick"], run["agenda"]), (pick, stored))
        for n, run in enumerate(self.data["bookings"]):
            for stage in show.lab.STAGES:
                self.assertEqual(run[stage], show.booking(n, stage, "replay"))

    def test_receipt(self):
        args = show.receipt.run("replay")["calls"][0]["function"]["arguments"]
        self.assertEqual((args["currency"], args["total"]), ("NPR", 750))
        self.assertEqual(self.data["receipt"], show.receipt_app())

    def test_portable(self):
        self.assertEqual(self.html.count("</script>"), 1)
        self.assertNotIn("{{DATA}}", self.html)
        self.assertNotIn("{{COVER}}", self.html)
        self.assertIn("Replay voice", self.html)
        self.assertIn("Diner Dive Dash", self.data["sketch"])
        self.assertIn("connect-src 'none';", self.html)
        self.assertIn('allow="microphone &#39;none&#39;"', self.html)
        self.assertEqual(len(self.data["clips"]), 8)
        self.assertEqual(len(self.data["boards"]), 2)
        self.assertEqual(self.data["sketch"], show.sketch.bundle(True).decode())
        self.assertIn("Cat and clock", self.data["sketch"])
        # Python 3.12 improved float summation. Compare the derived timing
        # to a fraction of a microsecond, then check all other fields exactly.
        actual = self.data["rows"]
        expected = json.loads(show.packed(self.rows))
        for trial, values in expected.items():
            for policy in ("raw", "checked"):
                recorded = actual[trial][policy]
                reference = values[policy]
                self.assertAlmostEqual(recorded["ms_per_hit"], reference["ms_per_hit"])
                recorded = {k: v for k, v in recorded.items() if k != "ms_per_hit"}
                reference = {k: v for k, v in reference.items() if k != "ms_per_hit"}
                self.assertEqual(recorded, reference)
            self.assertEqual(actual[trial]["groups"], values["groups"])

    def test_local_permissions(self):
        local = show.permissions(self.html, local=True).decode()
        self.assertIn("connect-src 'self';", local)
        self.assertIn('allow="microphone"', local)
        self.assertEqual(show.permissions(local, local=False).decode(), self.html)

    def test_live_uses_fixed_cases(self):
        trial = show.audit.load("E2B")[0]
        with patch.object(show.collect, "one", return_value=trial) as infer:
            show.live_request("/race", {"n": 10, "attempt": 1})
            infer.assert_called_once_with("E2B", 1, 2, "together", 1)
            for sample in (True, -1, 16, 3.5):
                with self.assertRaises(ValueError):
                    show.live_request("/race", {"n": sample, "attempt": 1})
            infer.assert_called_once()
        with self.assertRaises(ValueError):
            show.live_request("/receipt", {"command": " "})


class LocalServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), show.Show)
        cls.thread = threading.Thread(target=cls.server.serve_forever, args=(0.01,))
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def request(self, path, payload=None, host=show.HOST, origin=show.URL):
        headers = {"Host": host, "Origin": origin, "Content-Type": "application/json"}
        conn = HTTPConnection(*self.server.server_address, timeout=3)
        try:
            with patch.object(show.Show, "log_message"):
                if payload is None:
                    conn.request("GET", path, headers=headers)
                else:
                    conn.request("POST", path, body=json.dumps(payload), headers=headers)
                response = conn.getresponse()
                return response.status, response.read()
        finally:
            conn.close()

    def test_local_fallback(self):
        with patch.object(show.model.client, "open", side_effect=OSError):
            status, data = self.request("/status")
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(data), dict(show="DevFest", live=False))
        status, html = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn(b"connect-src 'self'", html)

    def test_only_local_requests(self):
        for path in ("/book", "/race", "/receipt", "/invent"):
            self.assertEqual(self.request(path, {}, origin="https://example.org")[0], 403)
            self.assertEqual(self.request(path, {}, host="example.org")[0], 403)
        self.assertEqual(self.request("/book", dict(n=99, step="limit"))[0], 422)
        self.assertEqual(self.request("/unknown")[0], 404)

    def test_live_adapters(self):
        with patch.object(show, "live_request", return_value={"ok": True}) as infer:
            for path in ("/book", "/race", "/receipt"):
                status, data = self.request(path, {"n": 0})
                self.assertEqual(status, 200)
                self.assertEqual(json.loads(data), {"ok": True})
                infer.assert_called_with(path, {"n": 0})
