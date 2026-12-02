import csv
import json
import sys
import unittest
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from run_E05 import cases,source,analytical,normalized,check_summary,simulate_case

class E05Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((ROOT/'configs/revision/E05.json').read_text())
    def test_frozen_grid_and_reuse(self):
        cs=cases(self.cfg)
        self.assertEqual(len(cs),40); self.assertEqual(len(set(cs)),40)
        self.assertEqual(sum(source(c) is not None for c in cs),11)
        self.assertEqual(source((10,.005,0)),('E01','static-e010-r0005'))
        self.assertIsNone(source((10,.005,.003)))
    def test_static_dynamic_decisions(self):
        rows=analytical(self.cfg); self.assertEqual(len(rows),80)
        a={(r['m'],r['rho'],r['q'],r['target']):r for r in rows}
        self.assertEqual(a[10,.2,0,60]['status'],'certified')
        self.assertEqual(a[10,.2,0,60]['optimized_band_status'],'inconclusive')
        self.assertEqual(a[10,.2,.003,60]['status'],'inconclusive')
        self.assertEqual(a[20,.2,.003,60]['status'],'certified')
        self.assertEqual(a[20,.2,.003,60]['submitted_band_status'],'not-applicable')
    def test_reuse_normalization(self):
        r=dict(condition='old',policy='AGE',target='60',replicate='3',hit='20',censored='False',restricted='20',attempts='200',delivered_to_hit_or_T='170',final_H='5',final_logloss='.05',final_brier='.01')
        v=normalized(r,(10,.2,0),'E01',200); self.assertEqual(v['delivered'],170); self.assertFalse(v['censored'])
        r.update(hit='',censored='True',restricted='200',attempts='2000'); self.assertTrue(normalized(r,(10,.2,0),'E01',200)['censored'])
        r['attempts']='1999'
        with self.assertRaises(ValueError): normalized(r,(10,.2,0),'E01',200)
    def test_source_configuration_guard(self):
        r=dict(n=100,m=10,rho=.2,q=.003,eps=.1,horizon=200,replicates=1000,eta=.1,filter_q=.003)
        check_summary(r,(10,.2,.003),self.cfg)
        r['filter_q']=0
        with self.assertRaises(ValueError): check_summary(r,(10,.2,.003),self.cfg)
    def test_paired_simulation_exact_replay(self):
        cfg=dict(self.cfg,horizon=12,batch_size=2)
        a=simulate_case(cfg,(10,.2,0),4,42); b=simulate_case(dict(cfg,batch_size=4),(10,.2,0),4,42)
        self.assertEqual(a,b)
        for (_,_,_),rows in a.items():
            self.assertEqual([r['replicate'] for r in rows],list(range(4)))
            self.assertTrue(all(r['attempts']==10*r['restricted'] for r in rows))

if __name__=='__main__': unittest.main()
