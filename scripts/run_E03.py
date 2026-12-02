#!/usr/bin/env python3
"""E03 matched dynamics, fixed-target feasibility and unknown dynamics."""
import argparse
import csv
import json
import math
import platform
import sys
from pathlib import Path
from dataclasses import replace
import numpy as np
from run_E01 import ROOT, digest, git, write_csv, target_metrics, bootstrap_mean, wilson, tail_screen
from run_E02 import verify_e01, classify, all_bounds
from A03_feasibility import h, inv_h
from A04_dynamic_feasibility import d, net, dynamic_bounds, q_limit
from simulation.revision.core import Config, draws, run, POLICIES, observe, predict, log_odds, entropy_log_odds, scores, BAND_TOL, TIE_DECIMALS


def cases(cfg):
    for q,m in [(q,cfg['m']) for q in cfg['q']]+[(cfg['budget_q'],m) for m in cfg['extra_budgets']]:
        yield q,m,cfg['horizon'],cfg['targets'],list(POLICIES)+(['GREEDY-static'] if m==cfg['m'] and q in cfg['mismatch_q'] else [])
    for q in cfg['long_q']:
        yield q,cfg['m'],cfg['long_horizon'],[cfg['primary_target']],list(POLICIES)


def analytical_row(cfg,q,m,target):
    n=cfg['n']; e=cfg['eps']; r=cfg['rho']; tol=cfg['classification_tolerance_slots']; D=cfg['duration']
    rate=d(target,n,m,e,r); floor=n*h(q)
    L,U,reason=dynamic_bounds(n,m,n,target,e,r,q)
    status,ambiguous=('unreachable',False) if reason=='unreachable' else classify(L,U,D,tol)
    # Near a floating-point floor boundary, refrain from claiming impossibility.
    if abs(target-floor)<=tol: status,ambiguous='inconclusive',True
    return dict(q=q,m=m,target=target,duration=D,prediction_floor=floor,coarse_gap=rate-floor,chord_gap=net(target,n,m,e,r,q),q_limit_coarse=inv_h(rate/n),q_limit_chord=q_limit(n,m,target,e,r),necessary_lower=L,greedy_upper=U,bound_reason=reason,status=status,ambiguous=ambiguous)


def shadow(c,r):
    """Matched filter on the misspecified manager's actual actions/arrivals only."""
    x=r['states']; l=np.broadcast_to(log_odds(c.prior_array()),x[0].shape).copy()
    H=np.empty_like(r['H']); B=np.empty_like(H); L=np.empty_like(H)
    H[:,0]=entropy_log_odds(l).sum(axis=1); B[:,0],L[:,0],_=scores(l,x[0]); row=np.arange(len(l))[:,None]
    for t,(a,z) in enumerate(zip(r['actions'],r['arrivals'])):
        l[row,a]=observe(l[row,a],z,z>=0,c.eps)
        l=predict(l,c.q)
        H[:,t+1]=entropy_log_odds(l).sum(axis=1); B[:,t+1],L[:,t+1],_=scores(l,x[t+1])
    return dict(reference_H=H,reference_brier=B,reference_logloss=L)


def endpoint(data,T):
    return {k:data[k][:,T] for k in ('H','brier','logloss','accuracy','reference_H','reference_brier','reference_logloss')}


def calculate(cfg,smoke=False):
    R=20 if smoke else cfg['replicates']; seed=cfg['master_seed']+1000000*int(smoke)
    boot=np.random.default_rng(cfg['bootstrap_seed']+1000000*int(smoke)).integers(0,R,size=(cfg['bootstrap_resamples'],R))
    n=cfg['n']; primary=cfg['primary_target']; summary=[]; trials=[]; pairs=[]; traj=[]; grid=[]; controls=[]; short={}
    for q,m,T,targets,labels in cases(cfg):
        name=f'q{q:g}-m{m:02d}-T{T}'; base=dict(condition=name,q=q,m=m,n=n,eps=cfg['eps'],rho=cfg['rho'],eta=cfg['eta'],horizon=T,replicates=R)
        c=Config(n=n,m=m,eps=cfg['eps'],rho=cfg['rho'],q=q,eta=cfg['eta'],horizon=T,target=primary)
        info={target:analytical_row(cfg,q,m,target) for target in targets}
        if T==cfg['horizon']: grid.extend(info.values())
        acc={p:[] for p in labels}
        for start in range(0,R,cfg['batch_size']):
            inputs=draws(seed,range(start,min(R,start+cfg['batch_size'])),c)
            for p in labels:
                mismatch=p=='GREEDY-static'; f=replace(c,filter_q=0.) if mismatch else c
                r=run(f,'GREEDY' if mismatch else p,inputs,trace=mismatch)
                item={k:r[k] for k in ('H','post','model_mi','prediction_change','delivered','brier','logloss','accuracy')}
                item.update(shadow(c,r) if mismatch else {f'reference_{k}':r[k] for k in ('H','brier','logloss')})
                acc[p].append(item)
        data={p:{k:np.concatenate([r[k] for r in rs]) for k in rs[0]} for p,rs in acc.items()}
        for p,a in data.items():
            matched=p!='GREEDY-static'; floor=n*h(q)
            if np.any(a['reference_H'][:,1:]<floor-1e-9): raise AssertionError('prediction floor violated')
            if T==cfg['horizon'] and m==cfg['m'] and q in cfg['long_q']:
                # Retain per-replicate prefix hit/cost and end scores for exact continuation gate.
                v=target_metrics(a['H'],a['delivered'],primary,m)
                short[q,p]=[v['hit'],v['restricted'],v['delivered'],*endpoint(a,T).values()]
            elif T==cfg['long_horizon']:
                v=target_metrics(a['H'][:,:cfg['horizon']+1],a['delivered'][:,:cfg['horizon']],primary,m)
                prefix=[v['hit'],v['restricted'],v['delivered'],*endpoint(a,cfg['horizon']).values()]
                err=max(float(np.max(np.abs(x-y))) for x,y in zip(short[q,p],prefix))
                if err>1e-10: raise AssertionError('long horizon prefix changed')
                controls.append(dict(condition=name,policy=p,control='long_prefix',max_abs_difference=err,passed=True))
            for t in range(T+1):
                traj.append(dict(**base,policy=p,filter_q=q if matched else 0,slot=t,mean_H=a['H'][:,t].mean(),mean_reference_H=a['reference_H'][:,t].mean(),mean_brier=a['brier'][:,t].mean(),mean_logloss=a['logloss'][:,t].mean(),mean_reference_logloss=a['reference_logloss'][:,t].mean(),mean_accuracy=a['accuracy'][:,t].mean(),mean_post_H=a['post'][:,t].mean() if t<T else '',mean_model_MI=a['model_mi'][:,t].mean() if t<T else '',mean_prediction_change=a['prediction_change'][:,t].mean() if t<T else '',mean_delivered=a['delivered'][:,t].mean() if t<T else ''))
        for target in targets:
            per={}; ends={p:endpoint(a,T) for p,a in data.items()}; ar=info[target]
            for p,a in data.items():
                matched=p!='GREEDY-static'; v=target_metrics(a['H'],a['delivered'],target,m); ref=target_metrics(a['reference_H'],a['delivered'],target,m); per[p]=v
                hit=int(v['reached'].sum()); lo,hi=bootstrap_mean(v['restricted'],boot); wl,wh=wilson(hit,R)
                if matched:
                    L=ar['necessary_lower']; U=ar['greedy_upper'] if p=='GREEDY' else math.inf
                    if q==0 and p=='BAND': U=all_bounds(n,m,n,target,c.eps,c.rho,c.eta)[2]
                    if ar['bound_reason']=='unreachable':
                        if hit: raise AssertionError('unreachable target hit')
                        screen=dict(unrestricted_mean_lower_screen='',survivor_upper_975='',unrestricted_mean_upper_screen='',bound_alarm=False)
                    else: screen=tail_screen(v['restricted'],v['reached'],T,L,U)
                else:
                    L=U=''; screen=dict(unrestricted_mean_lower_screen='',survivor_upper_975='',unrestricted_mean_upper_screen='',bound_alarm='')
                end=ends[p]; falsecross=int(sum(v['reached'] & (a['reference_H'][np.arange(R),np.minimum(v['hit'],T)]>target+1e-9)))
                ordered=np.sort(v['hit']); quantiles={f'hit_p{pct:02d}':int(ordered[math.ceil(R*pct/100)-1]) if ordered[math.ceil(R*pct/100)-1]<=T else '' for pct in (5,50,95)}
                summary.append(dict(**base,policy=p,filter_q=q if matched else 0,target=target,primary=target==primary,reached=hit,censored=R-hit,hit_fraction=hit/R,hit_wilson_low=wl,hit_wilson_high=wh,restricted_mean=v['restricted'].mean(),rmst_ci_low=lo,rmst_ci_high=hi,completed_mean=v['hit'][v['reached']].mean() if hit else '',completed_mean_scope='conditional_on_hit',**quantiles,reference_hit_fraction=ref['reached'].mean(),reference_restricted_mean=ref['restricted'].mean(),apparent_hit_reference_above_target=falsecross,mean_attempts=v['attempts'].mean(),mean_delivered=v['delivered'].mean(),mean_exposure=v['exposure'].mean(),**{'final_'+k:float(x.mean()) for k,x in end.items()},necessary_lower=L,policy_upper=U,greedy_requirement_status=ar['status'] if matched else 'not-applicable',**screen))
                for i in range(R):
                    trials.append(dict(condition=name,policy=p,target=target,replicate=i,hit=int(v['hit'][i]) if v['reached'][i] else '',censored=not bool(v['reached'][i]),restricted=int(v['restricted'][i]),reference_hit=int(ref['hit'][i]) if ref['reached'][i] else '',reference_restricted=int(ref['restricted'][i]),reference_above_at_apparent_hit=bool(v['reached'][i] and a['reference_H'][i,min(v['hit'][i],T)]>target+1e-9),attempts=int(v['attempts'][i]),delivered=int(v['delivered'][i]),exposure=float(v['exposure'][i]),**{'final_'+k:float(x[i]) for k,x in end.items()}))
            for p in labels:
                if p=='GREEDY': continue
                metrics={k:(per['GREEDY'][k],per[p][k]) for k in ('restricted','reached')}
                if target==primary: metrics.update({'final_'+k:(ends['GREEDY'][k],ends[p][k]) for k in ends[p]})
                for k,(x,y) in metrics.items():
                    diff=x.astype(float)-y.astype(float); lo,hi=bootstrap_mean(diff,boot)
                    pairs.append(dict(**base,target=target,contrast='GREEDY-minus-'+p,metric=k,mean_difference=diff.mean(),ci_low=lo,ci_high=hi))
        print(name,'complete',flush=True)
    return {'analytical_grid.csv':grid,'summary.csv':summary,'trials.csv.gz':trials,'paired_contrasts.csv':pairs,'mean_trajectories.csv':traj,'controls.csv':controls},seed


def verify_e02():
    prev=verify_e01(); p=ROOT/'outputs/revision/E02/manifest.json'; a=json.loads(p.read_text())
    if a['study']!='E02' or a['mode']!='primary' or a['dirty_before'] or a['bound_alarms'] or a['e01_manifest_sha256']!=prev: raise RuntimeError('E02 primary gate failed')
    for k,v in a['inputs'].items():
        if digest(ROOT/k)!=v: raise RuntimeError('E02 input changed: '+k)
    for k,v in a['outputs'].items():
        if digest(p.parent/k)!=v: raise RuntimeError('E02 output changed: '+k)
    return digest(p)


def overlap(rows):
    with (ROOT/'outputs/revision/E01/summary.csv').open() as f:
        prior={(r['condition'],r['policy'],float(r['target'])):r for r in csv.DictReader(f)}
    result=[]
    for r in rows:
        if r['horizon']!=200 or r['m']!=10 or r['q'] not in (0,.003) or r['policy']=='GREEDY-static': continue
        name='static-e010-r020' if r['q']==0 else 'dynamic-e010-r020'
        old=prior[name,r['policy'],r['target']]
        delta=max(abs(float(r[k])-float(old[k])) for k in ('restricted_mean','hit_fraction','final_H','final_brier','final_logloss','final_accuracy'))
        result.append(dict(condition=r['condition'],policy=r['policy'],target=r['target'],max_abs_difference=delta,passed=delta<=1e-10))
    if len(result)!=32 or not all(r['passed'] for r in result): raise AssertionError('E01 overlap mismatch')
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--smoke',action='store_true'); ap.add_argument('--output',type=Path); args=ap.parse_args()
    cp=ROOT/'configs/revision/E03.json'; cfg=json.loads(cp.read_text()); status=git('status','--porcelain'); head=git('rev-parse','HEAD')
    if not args.smoke and status: raise RuntimeError('commit E02 results and E03 implementation before primary run')
    prev=None if args.smoke else verify_e02(); out=args.output or ROOT/('outputs/revision/E03_smoke' if args.smoke else 'outputs/revision/E03')
    if out.exists() and any(out.iterdir()): raise RuntimeError('output directory must be empty')
    tables,seed=calculate(cfg,args.smoke)
    if not args.smoke: tables['overlap_controls.csv']=overlap(tables['summary.csv'])
    out.mkdir(parents=True,exist_ok=True)
    for k,v in tables.items(): write_csv(out/k,v)
    alarms=sum(bool(r['bound_alarm']) for r in tables['summary.csv'])
    paths=[cp,Path(__file__),ROOT/'scripts/run_E01.py',ROOT/'scripts/run_E02.py',ROOT/'scripts/A03_feasibility.py',ROOT/'scripts/A04_dynamic_feasibility.py',ROOT/'simulation/revision/core.py',ROOT/'tests/test_E03.py']
    manifest=dict(schema_version=1,study='E03',mode='smoke' if args.smoke else 'primary',code_commit=head,dirty_before=bool(status),status_before=status,config=cfg,e02_manifest_sha256=prev,actual_seed=seed,actual_replicates=20 if args.smoke else cfg['replicates'],python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),inputs={str(p.relative_to(ROOT)):digest(p) for p in paths},outputs={k:digest(out/k) for k in tables},row_counts={k:len(v) for k,v in tables.items()},bound_alarms=alarms,numerical_settings=dict(band_log_odds_boundary_tolerance=BAND_TOL,greedy_log_odds_round_decimals=TIE_DECIMALS,quadrature='4096 left rectangles; floating-point, not interval certified'),scope='Synthetic independent symmetric dynamics; matched certificates only; static-filter apparent hits not certified; shadow uses same observed history; 1000-slot follow-up separate; paired intervals descriptive.')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('E03',manifest['mode'],'complete; bound alarms:',alarms)
    return int(alarms>0)

if __name__=='__main__': sys.exit(main())
