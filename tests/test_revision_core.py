import itertools
import math
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT/'scripts'))
from simulation.revision.core import (Config, POLICIES, entropy, log_odds, probability,
    entropy_log_odds, observe, predict, select, scores, draws, run)
from A04_dynamic_feasibility import net
import A05_model_validity as a05

class CoreTests(unittest.TestCase):
    def test_endpoints_scores(self):
        p=np.array([0.,.1,.5,.9,1.]); l=log_odds(p)
        np.testing.assert_allclose(entropy(p),entropy_log_odds(l),atol=1e-14)
        np.testing.assert_allclose(probability(l),p,atol=1e-14)
        b,loss,acc=scores(l[None,:],np.array([[1,0,1,1,0]],bool))
        self.assertTrue(np.isinf(loss[0])); self.assertTrue(np.isfinite(b[0]))
        self.assertEqual(acc[0],.6)
        self.assertGreater(scores(np.array([[100.]]),np.array([[False]]))[1][0],100)

    def test_update_and_prediction(self):
        l=log_odds(np.array([.1,.5,.9]))
        for eps in (0.,.1,.3,.5):
            for z in (False,True):
                p=probability(l); a=(1-eps if z else eps)*p; b=(eps if z else 1-eps)*(1-p)
                expected=np.where([True,False,True],a/(a+b),p)
                np.testing.assert_allclose(probability(observe(l,np.full(3,z),np.array([True,False,True]),eps)),expected)
        for q in (0.,.001,.1,.5):
            np.testing.assert_allclose(probability(predict(l,q)),q+(1-2*q)*probability(l))
        np.testing.assert_array_equal(predict(l,0),l)
        with self.assertRaises(ValueError): observe(np.array([-np.inf]),np.array([True]),np.array([True]),0.)
        self.assertEqual(observe(np.array([-np.inf]),np.array([True]),np.array([False]),0.)[0],-np.inf)

    def test_policies_and_boundary(self):
        c=Config(n=6,m=3,target=3.)
        l=log_odds(np.array([[.01,.9,.1,.5,.99,.5]])); last=np.array([[0,-1,1,2,3,-1]])
        expected={'RR':[3,4,5], 'AGE':[1,5,0], 'BAND':[1,2,3], 'GREEDY':[3,5,1]}
        for policy in POLICIES:
            a=select(l,last,1,c,policy)[0]
            self.assertEqual(a.tolist(),expected[policy]); self.assertEqual(len(set(a)),c.m)
        # Both endpoints remain eligible after one noisy observation.
        l=observe(np.zeros((1,2)),np.array([[False,True]]),np.ones((1,2),bool),.1)
        self.assertEqual(select(l,np.zeros_like(l),0,Config(n=2,m=1,target=1.),'BAND')[0,0],0)
        # Fallback is ascending index, not maximum entropy.
        l=log_odds(np.array([[.01,.5,.02]]))
        self.assertEqual(select(l,np.zeros_like(l),0,Config(n=3,m=2,target=1.),'BAND').tolist(),[[1,0]])

    def test_censor_and_initial_hit(self):
        for rho,target,expected,cens in [(0.,0.,1,False),(1.,0.,2,True),(1.,1.,0,False)]:
            c=Config(n=1,m=1,eps=0.,rho=rho,horizon=1,target=target)
            a=run(c,'RR',draws(9,[0],c))
            self.assertEqual(a['hit'][0],expected); self.assertEqual(a['censored'][0],cens)
            self.assertEqual(a['attempts'][0],min(expected,1)); self.assertEqual(a['delivered_before'][0],(rho==0 and expected>0))
        c=Config(n=1,m=1,horizon=0,target=0.)
        a=run(c,'RR',draws(9,[0],c)); self.assertTrue(a['censored'][0]); self.assertEqual(a['restricted'][0],0)

    def test_stream_order_batch_prefix(self):
        c=Config(n=8,m=3,horizon=12,target=4.)
        a=draws(123,[1,3,7],c); b=draws(123,[7,1],c)
        for x,y in zip(a,b): np.testing.assert_array_equal(x[[2,0]],y)
        long=draws(123,[1,3,7],Config(n=8,m=3,horizon=20,target=4.))
        for i,(x,y) in enumerate(zip(a,long)): np.testing.assert_array_equal(x,y if i==0 else y[:,:12])
        for policy in POLICIES:
            ra=run(c,policy,a); rb=run(c,policy,b)
            for k in ra: np.testing.assert_array_equal(ra[k][[2,0]],rb[k])

    def test_exact_age_control(self):
        c=Config(n=20,m=4,eps=0.,rho=.2,q=.05,horizon=60,target=12.)
        inp=draws(456,range(20),c)
        a=run(c,'AGE',inp,True); b=run(c,'GREEDY',inp,True)
        for aa,bb in zip(a['actions'],b['actions']):
            # Same set: order of unequal-priority keys is immaterial.
            np.testing.assert_array_equal(np.sort(aa,axis=1),np.sort(bb,axis=1))
        np.testing.assert_array_equal(a['H'],b['H'])
        self.assertTrue(np.allclose(a['prediction_change'],a['H'][:,1:]-a['post']))

    def test_noisy_history_control(self):
        l=np.zeros(2)
        l=observe(l,np.array([True,True]),np.ones(2,bool),.1)
        l=observe(l,np.array([True,False]),np.ones(2,bool),.1)
        np.testing.assert_allclose(probability(l),[81/82,.5]); np.testing.assert_allclose(entropy_log_odds(l),[.09501724567,1],atol=1e-8)

    def test_scalar_replay_all_policies(self):
        # Independently computed scalar probability reference on the same potential tape.
        c=Config(n=5,m=2,eps=.17,rho=.3,q=.03,eta=.13,horizon=10,target=3.,prior=(.1,.3,.5,.7,.9))
        tape=draws(99,[2],c)
        for policy in POLICIES:
            r=run(c,policy,tape,True); p=list(c.prior); x=(tape[0][0]<p).tolist(); last=[-1]*c.n; hs=[]
            def h(v): return 0 if v in (0,1) else -v*math.log2(v)-(1-v)*math.log2(1-v)
            for t in range(c.horizon):
                hs.append(sum(map(h,p)))
                if policy=='RR': a=[(t*c.m+i)%c.n for i in range(c.m)]
                elif policy=='AGE': a=sorted(range(c.n),key=lambda i:(last[i],i))[:c.m]
                elif policy=='BAND': a=sorted(range(c.n),key=lambda i:(not c.eta<=p[i]<=1-c.eta,i))[:c.m]
                else: a=sorted(range(c.n),key=lambda i:(round(abs(math.log(p[i]/(1-p[i]))),12),i))[:c.m]
                np.testing.assert_array_equal(r['actions'][t][0],a)
                y=[]
                for i in a:
                    if tape[2][0,t,i]<c.rho: y.append(-1); continue
                    z=int(x[i] ^ bool(tape[1][0,t,i]<c.eps)); y.append(z); last[i]=t
                    u=p[i]*(1-c.eps if z else c.eps); v=(1-p[i])*(c.eps if z else 1-c.eps); p[i]=u/(u+v)
                np.testing.assert_array_equal(r['arrivals'][t][0],y)
                self.assertAlmostEqual(r['post'][0,t],sum(map(h,p)),12)
                p=[c.q+(1-2*c.q)*v for v in p]; x=[v ^ bool(tape[3][0,t,i]<c.q) for i,v in enumerate(x)]
                np.testing.assert_allclose(probability(r['belief_log_odds'][t+1][0]),p,atol=1e-12)
                np.testing.assert_array_equal(r['states'][t+1][0],x)
                np.testing.assert_array_equal(r['last'][t+1][0],last)
            hs.append(sum(map(h,p))); np.testing.assert_allclose(r['H'][0],hs,atol=1e-12)
            self.assertEqual(r['hit'][0],next((i for i,hv in enumerate(hs) if hv<=c.target),c.horizon+1))

    def test_exact_drift(self):
        # Enumerate every outcome of a two-component one-slot model.
        for ps in itertools.product((.05,.2,.5,.9),repeat=2):
            for q in (0.,.01,.5):
                c=Config(n=2,m=1,eps=.1,rho=.2,q=q,horizon=1,target=1.,prior=ps)
                l=log_odds(np.array([ps])); a=select(l,np.full((1,2),-1),0,c,'GREEDY')[0,0]
                h0=entropy_log_odds(l).sum(); expected=0.; expected_post=0.; mass=0.
                for z in (-1,0,1):
                    prob=.2 if z==-1 else .8*(ps[a]*(.9 if z else .1)+(1-ps[a])*(.1 if z else .9))
                    v=l.copy(); v[:,a]=observe(l[:,a],np.array([z==1]),np.array([z!=-1]),.1)
                    expected+=prob*entropy_log_odds(predict(v,q)).sum(); expected_post+=prob*entropy_log_odds(v).sum(); mass+=prob
                self.assertAlmostEqual(mass,1)
                self.assertAlmostEqual(h0-expected_post,float(.8*(entropy(.1+.8*ps[a])-entropy(.1))),12)
                self.assertGreaterEqual(h0-expected,net(h0,2,1,.1,.2,q)-1e-12)
                self.assertLessEqual(h0-expected,.8*(1-entropy(.1))+1e-12)

    def test_a05_reference(self):
        # Cross-check single-report and evolution against independent A05 exact joint enumeration.
        for eps,q,eh,qh in [(.1,0.,.1,0.),(.3,0.,.1,0.),(.1,.3,.1,0.),(.1,.3,.1,.3)]:
            expected=a05.evaluate(a05.single_report(eps,q),a05.single_report(eh,qh))
            # For these uniform single-report fixtures truth/report/flip enumerated as weighted tapes.
            vals=[]; weights=[]
            c=Config(n=1,m=1,eps=eps,q=q,rho=0.,filter_eps=eh,filter_q=qh,horizon=1,target=0.)
            for x,e,b in itertools.product((0,1),repeat=3):
                w=.5*(eps if e else 1-eps)*(q if b else 1-q)
                if not w: continue
                tape=(np.array([[0. if x else .99]]),np.array([[[0. if e else .99]]]),np.array([[[.99]]]),np.array([[[0. if b else .99]]]))
                r=run(c,'RR',tape); vals.append([r[k][0,1] for k in ('H','logloss','brier','accuracy')]); weights.append(w)
            np.testing.assert_allclose(np.array(weights)@np.array(vals),[expected[k] for k in ('model_H','logloss','brier','accuracy')],atol=1e-12)

if __name__=='__main__': unittest.main()
