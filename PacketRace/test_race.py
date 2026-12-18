import copy
import json
import unittest
from model import ROOT
from package import bundle
from rules import evaluate, winner


class Tests(unittest.TestCase):
    def setUp(self):
        self.trace = json.loads((ROOT/'recordings/E2B-1.json').read_text(encoding="utf-8"))

    def test_recordings(self):
        for size in ['E2B', 'E4B']:
            for n,expected in enumerate(['River','Hill','Park']):
                t=json.loads((ROOT/f'recordings/{size}-{n}.json').read_text(encoding="utf-8"))
                self.assertEqual(evaluate(t,n)['actual'],expected)

    def test_wrong_guess(self):
        self.assertEqual(self.trace['quiz']['call']['arguments']['fastest'],'River')
        self.assertEqual(evaluate(self.trace,1)['actual'],'Hill')

    def test_closed(self):
        self.assertEqual(winner([],[],'River'),'None')
        self.assertEqual(winner([dict(name='Park',left_ms=1,right_ms=1)],['Park'],'Park'),'None')

    def test_wrong_pixels(self):
        self.trace['board']['call']['arguments']['routes'][0]['left_ms']=0
        with self.assertRaises(ValueError):
            evaluate(self.trace,1)

    def test_unknown_tool(self):
        self.trace['quiz']['call']['name']='shell'
        with self.assertRaises(ValueError):
            evaluate(self.trace,1)

    def test_unknown_or_wrong_closures(self):
        for closed in [['Cloud'],['River','River'],['Park']]:
            self.trace['quiz']['call']['arguments']['offline']=closed
            with self.assertRaises(ValueError):
                evaluate(self.trace,1)

    def test_offline(self):
        page=bundle()
        self.assertIn(b'data:image/png;base64,',page)
        self.assertIn(b'data:audio/wav;base64,',page)
        self.assertNotIn(b'/*DATA*/null',page)
