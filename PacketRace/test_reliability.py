import copy
import unittest
from itertools import combinations
from audit.score import odds, stats, load, winner, inspect, frontier, verify, expected, routes
from audit.view import view

class AuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.traces=load('E2B')
        cls.joint=[t for t in cls.traces if t['arm']=='together' and t['rep']]

    def test_probability_by_enumeration(self):
        for c in range(6):
            for k in range(1,6):
                groups=list(combinations([True]*c+[False]*(5-c),k))
                a,b=odds(c,5,k)
                self.assertAlmostEqual(a,sum(map(any,groups))/len(groups))
                self.assertAlmostEqual(b,sum(map(all,groups))/len(groups))
        with self.assertRaises(ValueError):
            odds(3,5,6)

    def test_keys(self):
        for board in (0,1):
            for n in range(8):
                closed,answer=expected(board,n)
                self.assertEqual(winner(routes(board),closed,None),answer)

    def test_strict_and_counterexample(self):
        raw=stats(self.joint,None)
        checked=stats(self.joint,winner)
        self.assertEqual((raw['hits'],raw['perfect'],raw['wrong_same']),(35,7,7))
        self.assertEqual((checked['hits'],checked['perfect'],checked['wrong_same']),(65,13,1))
        self.assertEqual(checked['dots'][4],['closure']*5)
        self.assertEqual(checked['calls'],raw['calls'])
        self.assertEqual(inspect(dict(board=0,note=0,error='timeout'),None)[0],'invalid')
        for c in view()['cases']:
            self.assertEqual(len(c['checked']),5)

    def test_repeat_and_bad_media_rejected(self):
        with self.assertRaises(ValueError):
            verify(self.traces[:-1],'E2B')
        changed=copy.deepcopy(self.traces)
        changed[0]['wav']='other input'
        with self.assertRaises(ValueError):
            verify(changed,'E2B')

    def test_dominance_preserves_ties(self):
        rows=[dict(id=i,avg_calls=cost,pass1=score) for i,(cost,score) in
              enumerate([(1,.4),(2,.6),(2,.6),(2,.5),(3,.6)])]
        self.assertEqual(frontier(rows),[0,1,2])

    def test_replication_and_tradeoffs(self):
        from audit.score import summarize
        data=summarize("E2B")+summarize("E4B")
        self.assertEqual([r["hits"] for r in data[6:]],[55,70,51,71,64,77])
        self.assertEqual(frontier(data),["E4B-previous-map"])
        self.assertEqual(frontier(data,'mean_ms'),["E2B-together-map","E4B-previous-map"])
        self.assertAlmostEqual(data[-1]['any3'],1)
        self.assertAlmostEqual(data[-1]['all3'],.8875)

    def test_followup(self):
        from audit.voice_score import summarize_voice
        self.assertEqual(summarize_voice('E2B')['by_note'],[5,5,5,5,0,5,5,5])
        self.assertEqual(summarize_voice('E4B')['hits'],40)
