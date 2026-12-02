import json
import math
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from run_E02 import all_bounds, classify, analytical, scenarios, METHODS

class E02Tests(unittest.TestCase):
    def test_classification(self):
        self.assertEqual(classify(10,20,9,1e-8),('infeasible',False))
        self.assertEqual(classify(10,20,15,1e-8),('inconclusive',False))
        self.assertEqual(classify(10,20,21,1e-8),('certified',False))
        self.assertEqual(classify(10,20,20,1e-8),('inconclusive',True))
        self.assertEqual(classify(10,math.inf,25,1e-8),('inconclusive',False))
    def test_scale_and_reference(self):
        a=all_bounds(100,10,100,60,.1,.2,.1)
        self.assertAlmostEqual(a[-1],17.081457,places=5)
        self.assertAlmostEqual(a[0],9.416118,places=5)
        b=all_bounds(100,10,100,60,.1,0,.1)
        for x,y in zip(a,b): self.assertAlmostEqual(.8*x,y,places=10)
        self.assertTrue(all(x>=y-1e-8 for x,y in zip(a[1:],a[2:])))
    def test_grid_counts(self):
        cfg=json.loads((ROOT/'configs/revision/E02.json').read_text())
        cfg['analytical']={'budgets':[10],'eps':[.1],'rho':[.2],'targets':[60],'durations':[5,20,60]}
        t=analytical(cfg); self.assertEqual(len(t['requirements.csv']),3)
        d={r['method']:r for r in t['classification_counts.csv'] if r['stratum']=='all'}
        self.assertEqual(d['variable_greedy']['certified'],2)
        self.assertEqual(d['submitted_band']['certified'],1)
        for r in d.values(): self.assertEqual(r['certified']+r['infeasible']+r['inconclusive'],3)
    def test_scenario_dedup(self):
        cfg=json.loads((ROOT/'configs/revision/E02.json').read_text()); cases=list(scenarios(cfg))
        self.assertEqual(len(cases),7); self.assertEqual(sum(len(c[-1]) for c in cases),43)
        self.assertEqual(sum(len(c[-1])*len(c[-2]) for c in cases),183)
        for c in cases: self.assertEqual(len({p[0] for p in c[-1]}),len(c[-1]))
        self.assertAlmostEqual(cases[-1][4],28.6396957116,places=8)

if __name__=='__main__': unittest.main()
