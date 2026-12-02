#!/usr/bin/env python3
"""E02: frozen fixed-target grid and one-factor matched simulation sensitivity."""
import argparse
import csv
from functools import lru_cache
from itertools import product
import json
import math
import platform
from pathlib import Path
import sys
import numpy as np
from run_E01 import (ROOT, digest, git, write_csv, validate_e00,
                     target_metrics, bootstrap_mean, wilson, tail_screen)
from A03_feasibility import h, g, bounds
from simulation.revision.core import Config, draws, run, POLICIES, BAND_TOL, TIE_DECIMALS

METHODS = ('submitted_band', 'overshoot_band', 'optimized_band', 'constant_greedy', 'variable_greedy')

@lru_cache(maxsize=None)
def lossless(n, m, h0, target, eps, eta):
    L, fixed, opt, greedy, variable = bounds(n, m, h0, target, eps, 0., eta)
    threshold = m-1+(n-m+1)*h(eta)
    original = h0/(m*g(h(eta), eps)) if target >= threshold else math.inf
    return L, original, fixed, opt, greedy, variable


def all_bounds(n, m, h0, target, eps, rho, eta):
    # Exact scale law under independent loss; cached quadrature across rho.
    return tuple(x/(1-rho) for x in lossless(n,m,h0,target,eps,eta))


def classify(L, U, D, tol):
    if D < L-tol:
        return 'infeasible', False
    ambiguous = abs(D-L)<=tol or (math.isfinite(U) and abs(D-U)<=tol)
    if ambiguous:
        return 'inconclusive', True
    return ('certified' if U < D-tol else 'inconclusive'), False


def analytical(cfg):
    n=cfg['n']; eta=cfg['eta']; a=cfg['analytical']; tol=cfg['classification_tolerance_slots']
    grid=[]; cells=[]
    for m,eps,rho,target in product(a['budgets'],a['eps'],a['rho'],a['targets']):
        L,*us=all_bounds(n,m,n,target,eps,rho,eta)
        if not all(v+tol>=w for v,w in zip(us,us[1:])) or L>us[-1]+tol:
            raise AssertionError('bound ordering violation')
        base=dict(n=n,h0=n,m=m,eps=eps,rho=rho,target=target,eta=eta,necessary_lower=L,
                  band_threshold=m-1+(n-m+1)*h(eta),**dict(zip(METHODS,us)))
        grid.append(base)
        for D in a['durations']:
            results={k:classify(L,U,D,tol) for k,U in zip(METHODS,us)}
            # Guard against loss of a certification except explicit ambiguous cells.
            if any(results[k][0]=='certified' for k in METHODS[:-1]) and results[METHODS[-1]][0]!='certified' and not any(v[1] for v in results.values()):
                raise AssertionError('refinement lost certification')
            cells.append(dict(**base,duration=D,**{k+'_status':v[0] for k,v in results.items()},**{k+'_ambiguous':v[1] for k,v in results.items()}))
    counts=[]; transitions=[]
    strata=[('all','all',cells)]+[(key,str(value),[r for r in cells if r[key]==value]) for key in ('m','target') for value in sorted({r[key] for r in cells})]
    for key,value,rows in strata:
        for method in METHODS:
            status=[r[method+'_status'] for r in rows]
            counts.append(dict(stratum=key,value=value,method=method,cells=len(rows),certified=status.count('certified'),infeasible=status.count('infeasible'),inconclusive=status.count('inconclusive'),ambiguous=sum(r[method+'_ambiguous'] for r in rows)))
        for method in METHODS[:-1]:
            old=[r for r in rows if r[method+'_status']=='inconclusive']
            new=sum(r['variable_greedy_status']=='certified' for r in old)
            lost=sum(r[method+'_status']=='certified' and r['variable_greedy_status']!='certified' for r in rows)
            transitions.append(dict(stratum=key,value=value,comparator=method,cells=len(rows),formerly_inconclusive=len(old),newly_certified=new,lost_certification=lost,fraction_all=new/len(rows),fraction_formerly_inconclusive=new/len(old) if old else ''))
    target=9+91*h(eta)
    L,*us=all_bounds(n,10,n,target,.1,.2,eta)
    illustration=[dict(n=n,m=10,h0=n,eps=.1,rho=.2,target=target,necessary_lower=L,**dict(zip(METHODS,us)))]
    return {'analytical_grid.csv':grid,'requirements.csv':cells,'classification_counts.csv':counts,'new_certifications.csv':transitions,'v14_illustration.csv':illustration}


def scenarios(cfg):
    s=cfg['simulation']; n=cfg['n']; eta=cfg['eta']
    for m in s['budgets']:
        specs=[(p,p,eta) for p in POLICIES]
        if m in s['eta_budgets']:
            specs += [(f'BAND-{e:.2f}','BAND',e) for e in s['etas'] if e!=eta]
        yield f'uniform-m{m:02d}',m,'uniform',.5, float(n),s['uniform_targets'],specs
    for name in s['prior_regimes']:
        if name=='uniform': continue
        prior=tuple([.1,.5]*(n//2)) if name=='alternating' else .05
        H0=sum(h(p) for p in prior) if isinstance(prior,tuple) else n*h(prior)
        yield name+'-m10',s['prior_budget'],name,prior,H0,[s['prior_target_fraction']*H0],[(p,p,eta) for p in POLICIES]


def simulate(cfg, smoke):
    s=cfg['simulation']; n=cfg['n']; R=20 if smoke else s['replicates']; T=s['horizon']; seed=s['master_seed']+1000000 if smoke else s['master_seed']
    boot=np.random.default_rng(s['bootstrap_seed']+int(smoke)*1000000).integers(0,R,size=(s['bootstrap_resamples'],R))
    summary=[]; trials=[]; contrasts=[]; trajectory=[]
    for name,m,regime,prior,H0,targets,specs in scenarios(cfg):
        data={}; primary=s['primary_uniform_target'] if regime=='uniform' else targets[0]
        base=dict(condition=name,prior_regime=regime,n=n,m=m,h0=H0,eps=s['eps'],rho=s['rho'],q=s['q'],horizon=T,replicates=R)
        base_config=Config(n=n,m=m,eps=s['eps'],rho=s['rho'],q=s['q'],horizon=T,target=primary,prior=prior,eta=cfg['eta'])
        acc={label:[] for label,_,_ in specs}
        for start in range(0,R,s['batch_size']):
            inputs=draws(seed,range(start,min(R,start+s['batch_size'])),base_config)
            for label,policy,eta in specs:
                c=Config(n=n,m=m,eps=s['eps'],rho=s['rho'],q=s['q'],horizon=T,target=primary,prior=prior,eta=eta)
                r=run(c,policy,inputs)
                acc[label].append({k:r[k] for k in ('H','delivered','brier','logloss','accuracy','model_mi','post','prediction_change')})
        for label,policy,eta in specs:
            d={k:np.concatenate([r[k] for r in acc[label]]) for k in acc[label][0]}; data[label]=d
            if not np.allclose(d['H'][:,0],H0,atol=1e-10,rtol=0): raise AssertionError('prior entropy mismatch')
            for t in range(T+1):
                trajectory.append(dict(**base,policy=label,eta=eta,slot=t,mean_H=d['H'][:,t].mean(),mean_brier=d['brier'][:,t].mean(),mean_logloss=d['logloss'][:,t].mean(),mean_accuracy=d['accuracy'][:,t].mean(),mean_conditional_MI=d['model_mi'][:,t].mean() if t<T else '',mean_post_H=d['post'][:,t].mean() if t<T else '',mean_prediction_change=d['prediction_change'][:,t].mean() if t<T else ''))
        for target in targets:
            per={}; endpoints={}
            for label,policy,eta in specs:
                d=data[label]; tm=target_metrics(d['H'],d['delivered'],target,m); per[label]=tm
                end={k:d[k][:,-1] for k in ('H','brier','logloss','accuracy')}; endpoints[label]=end
                L,_,band,_,_,greedy=all_bounds(n,m,H0,target,s['eps'],s['rho'],eta)
                # Tail bound must start at worst-case N, not the initial prior entropy.
                _,_,tail_band,_,_,tail_greedy=all_bounds(n,m,n,target,s['eps'],s['rho'],eta)
                U={'BAND':band,'GREEDY':greedy}.get(policy,math.inf); tail={'BAND':tail_band,'GREEDY':tail_greedy}.get(policy,math.inf)
                screen=tail_screen(tm['restricted'],tm['reached'],T,L,tail)
                # tail_screen's lower-vs-upper check needs the actual initial H0 bound.
                screen['bound_alarm']=bool(screen['unrestricted_mean_lower_screen']>U+1e-8 or screen['unrestricted_mean_upper_screen']<L-1e-8)
                k=int(tm['reached'].sum()); wlo,whi=wilson(k,R); lo,hi=bootstrap_mean(tm['restricted'],boot)
                summary.append(dict(**base,policy=label,eta=eta,target=target,primary=target==primary,reached=k,censored=R-k,hit_fraction=k/R,hit_wilson_low=wlo,hit_wilson_high=whi,restricted_mean=tm['restricted'].mean(),rmst_ci_low=lo,rmst_ci_high=hi,completed_mean=tm['hit'][tm['reached']].mean() if k else '',completed_mean_scope='conditional_on_hit',mean_attempts=tm['attempts'].mean(),mean_delivered=tm['delivered'].mean(),mean_exposure=tm['exposure'].mean(),**{'final_'+key:float(v.mean()) for key,v in end.items()},necessary_lower=L,policy_upper=U,remaining_time_upper=tail,**screen))
                for i in range(R):
                    trials.append(dict(condition=name,policy=label,eta=eta,target=target,replicate=i,hit=int(tm['hit'][i]) if tm['reached'][i] else '',censored=not bool(tm['reached'][i]),restricted=int(tm['restricted'][i]),attempts=int(tm['attempts'][i]),delivered=int(tm['delivered'][i]),exposure=float(tm['exposure'][i]),**{'final_'+key:float(v[i]) for key,v in end.items()}))
            comparisons=[('GREEDY',label) for label,_,_ in specs if label!='GREEDY']+[(label,'BAND') for label,_,_ in specs if label.startswith('BAND-')]
            for a,b in comparisons:
                values={'restricted_time':(per[a]['restricted'],per[b]['restricted']),'hit_fraction':(per[a]['reached'],per[b]['reached'])}
                if target==primary: values.update({'final_'+k:(endpoints[a][k],endpoints[b][k]) for k in endpoints[a]})
                for metric,(x,y) in values.items():
                    diff=x.astype(float)-y.astype(float); lo,hi=bootstrap_mean(diff,boot)
                    contrasts.append(dict(**base,target=target,contrast=a+'-minus-'+b,metric=metric,mean_difference=diff.mean(),ci_low=lo,ci_high=hi))
        print(name,'complete',flush=True)
    return {'simulation_summary.csv':summary,'simulation_trials.csv.gz':trials,'paired_contrasts.csv':contrasts,'mean_trajectories.csv':trajectory},seed


def verify_e01():
    e00_hash=validate_e00(); p=ROOT/'outputs/revision/E01/manifest.json'; m=json.loads(p.read_text())
    if m['study']!='E01' or m['smoke'] or m['dirty_before'] or m['bound_alarms'] or m['e00_manifest_sha256']!=e00_hash: raise RuntimeError('E01 primary gate not satisfied')
    for k,v in m['inputs'].items():
        if digest(ROOT/k)!=v: raise RuntimeError('E01 input changed: '+k)
    for k,v in m['outputs'].items():
        if digest(p.parent/k)!=v: raise RuntimeError('E01 output changed: '+k)
    return digest(p)


def overlap_check(rows):
    with (ROOT/'outputs/revision/E01/summary.csv').open() as f:
        old={(r['policy'],float(r['target'])):r for r in csv.DictReader(f) if r['condition']=='static-e010-r020'}
    comparisons=[]
    for r in rows:
        key=(r['policy'],r['target'])
        if r['condition']!='uniform-m10' or key not in old: continue
        o=old[key]; pairs={'restricted_mean':'restricted_mean','hit_fraction':'hit_fraction','final_H':'final_H','final_logloss':'final_logloss','final_brier':'final_brier','final_accuracy':'final_accuracy'}
        maximum=max(abs(float(r[a])-float(o[b])) for a,b in pairs.items())
        comparisons.append(dict(policy=key[0],target=key[1],max_abs_difference=maximum,passed=maximum<=1e-10))
    if len(comparisons)!=16 or not all(r['passed'] for r in comparisons): raise AssertionError('E01 overlap check failed')
    return comparisons


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--smoke',action='store_true'); ap.add_argument('--analytical-only',action='store_true'); ap.add_argument('--output',type=Path); args=ap.parse_args()
    cp=ROOT/'configs/revision/E02.json'; cfg=json.loads(cp.read_text()); status=git('status','--porcelain'); head=git('rev-parse','HEAD')
    if not args.smoke and status: raise RuntimeError('commit E01 outputs and E02 implementation before run')
    prev=None if args.smoke else verify_e01()
    mode='smoke' if args.smoke else 'primary'; mode+= '_analytical' if args.analytical_only else ''
    out=args.output or ROOT/('outputs/revision/E02' if mode=='primary' else 'outputs/revision/E02_'+mode)
    if out.exists() and any(out.iterdir()): raise RuntimeError('output directory must be empty')
    tables=analytical(cfg); seed=None
    if not args.analytical_only:
        sim,seed=simulate(cfg,args.smoke); tables.update(sim)
        if not args.smoke: tables['overlap_controls.csv']=overlap_check(sim['simulation_summary.csv'])
    out.mkdir(parents=True,exist_ok=True)
    for k,v in tables.items(): write_csv(out/k,v)
    alarms=sum(r['bound_alarm'] for r in tables.get('simulation_summary.csv',[]))
    paths=[cp,Path(__file__),ROOT/'scripts/run_E01.py',ROOT/'scripts/A03_feasibility.py',ROOT/'scripts/A04_dynamic_feasibility.py',ROOT/'simulation/revision/core.py',ROOT/'tests/test_E02.py']
    manifest=dict(schema_version=1,study='E02',mode=mode,code_commit=head,dirty_before=bool(status),status_before=status,config=cfg,e01_manifest_sha256=prev,actual_seed=seed,actual_replicates=0 if args.analytical_only else 20 if args.smoke else cfg['simulation']['replicates'],python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),inputs={str(p.relative_to(ROOT)):digest(p) for p in paths},outputs={k:digest(out/k) for k in tables},row_counts={k:len(v) for k,v in tables.items()},bound_alarms=alarms,numerical_settings=dict(band_log_odds_boundary_tolerance=BAND_TOL,greedy_log_odds_round_decimals=TIE_DECIMALS,quadrature='4096 left rectangles; floating-point, not interval certified'),scope='Synthetic matched model; grid fractions not deployment prevalence; paired bootstrap descriptive; near equality inconclusive; screening not proof.')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    for r in tables['classification_counts.csv']:
        if r['stratum']=='all': print(r['method'],r['certified'],r['infeasible'],r['inconclusive'])
    print('E02',mode,'complete; bound alarms:',alarms)
    return int(alarms>0)

if __name__=='__main__': sys.exit(main())
