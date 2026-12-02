import json
import math
from pathlib import Path
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from run_E03 import cases, analytical_row, shadow
from simulation.revision.core import Config, draws, run
from A03_feasibility import bounds

class E03Tests(unittest.TestCase):
    def setUp(self):
        self.cfg=json.loads((ROOT/'configs/revision/E03.json').read_text())

    def test_frozen_cases(self):
        c=list(cases(self.cfg))
        self.assertEqual(len(c),14)
        self.assertEqual(sum(len(a[4]) for a in c),60)
        self.assertEqual(sum(len(a[3])*len(a[4]) for a in c),204)
        self.assertEqual(len({(a[0],a[1],a[2]) for a in c}),14)

    def test_dynamic_status_and_static_recovery(self):
        for q,status in [(0,'certified'),(.001,'certified'),(.003,'inconclusive'),(.01,'inconclusive'),(.15,'unreachable')]:
            a=analytical_row(self.cfg,q,10,60)
            self.assertEqual(a['status'],status)
        a=analytical_row(self.cfg,0,10,60)
        self.assertAlmostEqual(a['greedy_upper'],bounds(100,10,100,60,.1,.2)[-1],places=10)
        self.assertEqual(analytical_row(self.cfg,0,2,60)['status'],'infeasible')

    def test_shadow_matched_replay(self):
        c=Config(n=8,m=3,q=.01,horizon=12,target=4)
        r=run(c,'GREEDY',draws(10,range(5),c),trace=True)
        s=shadow(c,r)
        for k in ('H','brier','logloss'):
            np.testing.assert_array_equal(s['reference_'+k],r[k])

    def test_shadow_mismatch_prediction_floor(self):
        c=Config(n=8,m=8,q=.15,filter_q=0,horizon=20,target=4)
        r=run(c,'GREEDY',draws(20,range(10),c),trace=True)
        s=shadow(c,r)
        self.assertTrue(np.all(s['reference_H'][:,1:]>=8*(-.15*math.log2(.15)-.85*math.log2(.85))-1e-10))
        self.assertTrue(np.any(r['H'][:,1:]<s['reference_H'][:,1:]))

if __name__=='__main__': unittest.main()
