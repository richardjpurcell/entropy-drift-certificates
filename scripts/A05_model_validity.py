"""Exact finite examples of model misspecification; no Monte Carlo.

All probabilities are synthetic. Joint state and evidence are enumerated.
Entropy/log loss are in bits; Brier and accuracy are per-component.
"""
import itertools
import math
from collections import defaultdict


def h(p):
    return entropy((p, 1-p))


def entropy(ps):
    return -sum(p*math.log2(p) for p in ps if p > 0)


def bit_prob(bit, p):
    return p if bit else 1-p


def evaluate(true, model):
    """Input dictionaries keyed by (state tuple, evidence tuple)."""
    for law in (true, model):
        assert all(w >= 0 for w in law.values())
        assert math.isclose(sum(law.values()), 1., abs_tol=1e-12)
    states = sorted({x for x, _ in true} | {x for x, _ in model})
    ys = sorted({y for _, y in true})
    n = len(states[0])
    prior = [sum(true.get((x,y),0) for y in ys) for x in states]
    r = dict.fromkeys(('true_H','model_H','true_marginal_H','logloss','KL','brier','accuracy'),0.)
    for y in ys:
        pt = [true.get((x,y),0.) for x in states]
        qt = [model.get((x,y),0.) for x in states]
        mass, qm = sum(pt), sum(qt)
        if not mass:
            continue
        assert qm > 0, 'model assigns zero probability to observed history'
        p, q = [v/mass for v in pt], [v/qm for v in qt]
        assert all(b > 0 for a,b in zip(p,q) if a > 0)
        hp, hq = entropy(p), entropy(q)
        ce = -sum(a*math.log2(b) for a,b in zip(p,q) if a > 0)
        pm = [sum(a*x[i] for a,x in zip(p,states)) for i in range(n)]
        qmarg = [sum(b*x[i] for b,x in zip(q,states)) for i in range(n)]
        # Numerical protection only for probability sums within roundoff.
        pm = [min(1.,max(0.,v)) for v in pm]
        qmarg = [min(1.,max(0.,v)) for v in qmarg]
        r['true_H'] += mass*hp
        r['model_H'] += mass*hq
        r['true_marginal_H'] += mass*sum(map(h,pm))
        r['logloss'] += mass*ce
        r['KL'] += mass*(ce-hp)
        r['brier'] += mass*sum(a*(1-b)**2+(1-a)*b*b for a,b in zip(pm,qmarg))/n
        r['accuracy'] += mass*sum(a if b>=.5 else 1-a for a,b in zip(pm,qmarg))/n
    r['true_MI'] = entropy(prior)-r['true_H']
    assert math.isclose(r['logloss'],r['true_H']+r['KL'],abs_tol=1e-12)
    assert r['KL'] >= -1e-12 and r['true_marginal_H'] >= r['true_H']-1e-12
    return r


def single_report(eps,q=0.):
    # Report about X_t; score X_(t+1) after prediction.
    law = defaultdict(float)
    for x,e,b in itertools.product((0,1),repeat=3):
        law[((x^b,), (x^e,))] += .5*bit_prob(e,eps)*bit_prob(b,q)
    return law


def repeated_report(eps,gamma):
    # Mixture: shared error with probability gamma; otherwise fresh iid errors.
    law = defaultdict(float)
    for x,e1,e2 in itertools.product((0,1),repeat=3):
        w = (1-gamma)*bit_prob(e1,eps)*bit_prob(e2,eps)
        if e1 == e2:
            w += gamma*bit_prob(e1,eps)
        law[((x,), (x^e1,x^e2))] += .5*w
    return law


def dependent_pair(c,eps):
    # Fair marginals; X2=X1 with probability (1+c)/2.
    law = defaultdict(float)
    for x1,x2,e in itertools.product((0,1),repeat=3):
        law[((x1,x2),(x1^e,))] += .5*((1+c)/2 if x1==x2 else (1-c)/2)*bit_prob(e,eps)
    return law


def selective_loss(p,eps,l0,l1):
    law = defaultdict(float)
    for x in (0,1):
        l = l1 if x else l0
        w = bit_prob(x,p)
        law[((x,),(-1,))] += w*(1-l)
        for e in (0,1):
            law[((x,),(x^e,))] += w*l*bit_prob(e,eps)
    return law


def close(x,y):
    assert math.isclose(x,y,abs_tol=1e-12), (x,y)


def self_check():
    for eps in (.1,.25,.5):
        for q in (0.,.1,.3,.5):
            law=single_report(eps,q)
            r=evaluate(law,law)
            close(r['KL'],0.)
            close(r['true_H'],h(eps+q-2*eps*q))
        for gamma in (0.,.25,.5,1.):
            law=repeated_report(eps,gamma)
            r=evaluate(law,law)
            close(r['KL'],0.)
            if gamma==1: close(r['true_H'],h(eps))
        for c in (0.,.25,.5,1.):
            law=dependent_pair(c,eps)
            r=evaluate(law,law)
            close(r['KL'],0.)
            close(r['true_H'],h((1-c)/2)+h(eps))
            close(r['true_MI'],1-h(eps))
    r=evaluate(single_report(.5),single_report(.1))
    close(r['true_H'],1.)
    close(r['model_H'],h(.1))
    close(r['brier'],.41)
    close(r['accuracy'],.5)
    assert r['logloss'] > 1.
    r=evaluate(repeated_report(.1,1.),repeated_report(.1,0.))
    close(r['model_H'],h(.01/.82))
    close(r['true_H'],h(.1))
    r=evaluate(dependent_pair(1.,.1),dependent_pair(0.,.1))
    close(r['true_marginal_H'],2*h(.1))
    close(r['model_H'],1+h(.1))
    p=.1; eps=.1
    iid=selective_loss(p,eps,.5,.5)
    mnar=selective_loss(p,eps,.55,.05)
    for law in (iid,mnar):
        close(sum(w for (_,y),w in law.items() if y==(-1,)),.5)
    close(evaluate(iid,iid)['true_MI'],.5*(h(.18)-h(.1)))
    assert evaluate(mnar,mnar)['true_MI'] < evaluate(iid,iid)['true_MI']
    assert evaluate(mnar,iid)['KL'] > 0
    print('A05 exact model-validity checks passed.')


def main():
    self_check()
    rows=[]
    for eps in (.1,.2,.3,.4,.5):
        rows.append(('report-error',eps,'matched',evaluate(single_report(eps),single_report(eps))))
        rows.append(('report-error',eps,'assumed-.1',evaluate(single_report(eps),single_report(.1))))
    for q in (0.,.1,.3,.5):
        rows.append(('evolution',q,'matched',evaluate(single_report(.1,q),single_report(.1,q))))
        rows.append(('evolution',q,'assumed-static',evaluate(single_report(.1,q),single_report(.1,0.))))
    for gamma in (0.,.25,.5,.75,1.):
        law=repeated_report(.1,gamma)
        rows.append(('shared-error',gamma,'matched',evaluate(law,law)))
        rows.append(('shared-error',gamma,'assumed-iid',evaluate(law,repeated_report(.1,0.))))
    for c in (0.,.25,.5,.75,1.):
        law=dependent_pair(c,.1)
        rows.append(('dependent-state',c,'matched',evaluate(law,law)))
        rows.append(('dependent-state',c,'assumed-iid',evaluate(law,dependent_pair(0.,.1))))
    # Preserve mean loss at .5 for p=.1 by varying delivery contrast.
    for alpha in (0.,.25,.5,.75,1.):
        law=selective_loss(.1,.1,.5+.05*alpha,.5-.45*alpha)
        rows.append(('selective-loss',alpha,'matched',evaluate(law,law)))
        rows.append(('selective-loss',alpha,'assumed-iid',evaluate(law,selective_loss(.1,.1,.5,.5))))
    keys=('true_H','model_H','true_marginal_H','true_MI','logloss','KL','brier','accuracy')
    print('case,parameter,estimator,'+','.join(keys))
    for case,v,model,r in rows:
        print(f'{case},{v:.6f},{model},'+','.join(f'{r[k]:.6f}' for k in keys))


if __name__=='__main__':
    main()
