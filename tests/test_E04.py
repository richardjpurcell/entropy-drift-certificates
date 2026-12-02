import json
from itertools import product
from pathlib import Path
import sys
import unittest
import numpy as np
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'scripts'))
from run_E04 import cases, exact_history, exact_shared, exact_fixture
from simulation.revision.core import Config, draws, run, entropy, entropy_log_odds
from simulation.revision.violations import Case, Reference, extra_draws, generate, simulate
import A05_model_validity as a05

class E04Tests(unittest.TestCase):
    def test_frozen_cases(self):
        cfg=json.loads((ROOT/'configs/revision/E04.json').read_text()); cs=list(cases(cfg))
        self.assertEqual(len(cs),32); self.assertEqual(sum(len(a) for _,a in cs),84)
        self.assertEqual(len(exact_fixture(cfg)),65)

    def test_shared_exact(self):
        for a in (0,.25,.5,.75,1):
            c=Case('shared-error',a,0); r=exact_shared(c,2)
            expected=a05.evaluate(a05.repeated_report(.1,a),a05.repeated_report(.1,0))
            for k,j in [('true_H','true_H'),('model_H','model_H'),('assumed_logloss','logloss'),('true_MI','true_MI')]: self.assertAlmostEqual(r[k],expected[j],places=12)
        c=Case('shared-error',1,0); self.assertAlmostEqual(exact_shared(c,6)['true_H'],a05.h(.1),places=12)

    def test_reference_one_slot(self):
        for kind,values in [('report-error',[.1,.2,.5]),('dependent-state',[0,.5,1]),('selective-loss',[0,.5,1])]:
            for v in values:
                c=Case(kind,v,.5 if kind=='selective-loss' else 0); ref=Reference(c)
                z=[(i,3) if c.width==2 else (i,) for i in range(3)]
                expected=0.; total=0.
                for outcome in z:
                    mass,l=exact_history(c,[outcome]); total+=mass
                    if mass: expected+=mass*float(ref.joint_H(l))
                self.assertAlmostEqual(total,1.,places=12)
                law=(a05.single_report(v) if kind=='report-error' else a05.dependent_pair(v,.1) if kind=='dependent-state' else a05.selective_loss(.1,.1,.5+.05*v,.5-.45*v))
                r=a05.evaluate(law,law)
                self.assertAlmostEqual(expected,r['true_H'],places=12)
                active=np.array([[True,False] if c.width==2 else [True]])
                self.assertAlmostEqual(ref.conditional_mi(ref.logprior[None,:],active)[0],r['true_MI'],places=12)

    def test_pair_joint_MI_two_queries(self):
        ref=Reference(Case('dependent-state',1,0)); l=ref.logprior[None,:]
        mi=ref.conditional_mi(l,np.array([[True,True]]))[0]
        self.assertAlmostEqual(mi,a05.evaluate(a05.repeated_report(.1,0),a05.repeated_report(.1,0))['true_MI'],places=12)
        self.assertLess(mi,2*(1-a05.h(.1)))

    def test_matched_baseline_replay(self):
        c=Config(n=20,m=4,horizon=50,target=12); ids=range(5); d=draws(123,ids,c); e=extra_draws(123,ids,c.n,c.horizon)
        case=Case('report-error',.1); g=generate(case,c,d,e)
        for policy in ('GREEDY','RR'):
            old=run(c,policy,d)
            for matched in (True,False):
                new=simulate(case,c,policy,matched,g)
                for k in ('H','logloss','brier','accuracy'): np.testing.assert_allclose(new[k],old[k],atol=1e-10,rtol=0)
                np.testing.assert_allclose(new['reference_joint_H'],old['H'],atol=1e-10,rtol=0)

    def test_loss_masks_and_streams(self):
        c=Config(n=12,m=3,horizon=20,target=6); ids=[4,1,7]; a=draws(8,ids,c); e=extra_draws(8,ids,c.n,c.horizon)
        for i,k in enumerate(ids):
            for x,y in zip(e,extra_draws(8,[k],c.n,c.horizon)): np.testing.assert_array_equal(x[i],y[0])
        _,_,cross=generate(Case('loss-cross',1),c,a,e); _,_,temporal=generate(Case('loss-temporal',0),c,a,e)
        np.testing.assert_array_equal(cross,temporal); self.assertTrue(np.all(cross==cross[:,:,:1]))
        _,_,iid=generate(Case('loss-cross',0),c,a,e); np.testing.assert_array_equal(iid,a[2]>=.2)

    def test_selective_nonarrival_informative(self):
        ref=Reference(Case('selective-loss',1,.5)); l=ref.update(ref.logprior[None,:],np.array([[0]]))
        self.assertAlmostEqual(float(np.exp(l[0,1])),.19,places=12)
        ref0=Reference(Case('selective-loss',0,.5)); l0=ref0.update(ref0.logprior[None,:],np.array([[0]]))
        self.assertAlmostEqual(float(np.exp(l0[0,1])),.1,places=12)

if __name__=='__main__': unittest.main()
