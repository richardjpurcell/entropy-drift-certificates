#!/usr/bin/env python3
"""E04: controlled model violations; same-history exact reference filters."""
import argparse
import csv
import json
from itertools import product
import math
import platform
from pathlib import Path
import sys
import numpy as np
from run_E01 import ROOT, digest, git, write_csv, target_metrics, bootstrap_mean, wilson
from run_E03 import verify_e02
from simulation.revision.core import Config, draws, entropy, entropy_log_odds, log_odds, observe, TIE_DECIMALS
from simulation.revision.violations import Case, Reference, extra_draws, generate, simulate, Hlog, normalize
import A05_model_validity as a05


def cases(cfg):
    for kind,values in [('report-error',cfg['actual_eps']),('shared-error',cfg['mixture']),('dependent-state',cfg['mixture']),('selective-loss',cfg['mixture'])]:
        for v in values:
            c=Case(kind,v,.5 if kind=='selective-loss' else cfg['rho'],cfg['eps'])
            yield c,[('GREEDY-matched','GREEDY',True),('GREEDY-assumed','GREEDY',False),('RR-assumed','RR',False)]
    for rho in cfg['loss_rho']:
        for kind,values in [('loss-cross',cfg['loss_alpha']),('loss-temporal',cfg['loss_persistence'])]:
            for v in values: yield Case(kind,v,rho,cfg['eps']),[('GREEDY','GREEDY',True),('RR','RR',True)]


def case_id(c): return f'{c.mechanism}-v{c.value:g}-r{c.rho:g}'


def exact_history(case, outcomes):
    """Reference posterior and probability of one fixed history (single block)."""
    ref=Reference(case); l=ref.logprior.copy(); logmass=0.
    for z in outcomes:
        un=l+ref.logtable[np.asarray(z)@ref.powers]; mass=np.logaddexp.reduce(un)
        if not np.isfinite(mass): return 0.,None
        l=un-mass; logmass+=mass
    return float(np.exp(logmass)),l


def exact_shared(case, k):
    """One component, k fixed attempts; independent second component factorizes."""
    ref=Reference(case); rows=np.array(list(product(range(3),repeat=k)),int).reshape(3**k,k)
    l=np.broadcast_to(ref.logprior,(len(rows),len(ref.logprior))).copy(); li=np.zeros(len(rows)); weights=np.ones(len(rows)); valid=np.ones(len(rows),bool)
    for t in range(k):
        un=l+ref.logtable[rows[:,t]]; mass=np.logaddexp.reduce(un,axis=-1); good=valid & np.isfinite(mass)
        weights[valid & ~good]=0.; weights[good]*=np.exp(mass[good]); l[good]=un[good]-mass[good,None]; valid=good
        li=observe(li,rows[:,t]-1,rows[:,t]!=0,case.eps)
    l=l[valid]; li=li[valid]; w=weights[valid]; joint=ref.collapse(l); p=np.exp(joint)
    if abs(w.sum()-1)>1e-11: raise AssertionError('exact history mass')
    H=Hlog(joint); model=entropy_log_odds(li)
    # expected cross entropy of the assumed marginal, on true history law
    ce=(p[:,0]*np.logaddexp(0,li)+p[:,1]*np.logaddexp(0,-li))/math.log(2)
    return dict(true_H=float(w@H),model_H=float(w@model),assumed_logloss=float(w@ce),true_MI=float(1-w@H))


def exact_fixture(cfg):
    f=cfg['exact_shared_fixture']; out=[]
    if (f['n'],f['m'],f['horizon'])!=(2,1,12): raise ValueError('fixed exact fixture')
    for a in cfg['mixture']:
        case=Case('shared-error',a,f['rho'],f['eps']); moments={k:exact_shared(case,k) for k in range(7)}
        for t in range(13):
            x,y=moments[(t+1)//2],moments[t//2]
            out.append(dict(alpha=a,slot=t,true_joint_H=x['true_H']+y['true_H'],true_marginal_H=x['true_H']+y['true_H'],assumed_H=x['model_H']+y['model_H'],assumed_logloss=(x['assumed_logloss']+y['assumed_logloss'])/2,true_MI=x['true_MI']+y['true_MI']))
    return out


def ratio(a,b): return float(a/b) if b else ''


def endpoints(a,T,target,m):
    H=a['H'][:,:T+1]; ref=a['reference_marginal_H'][:,:T+1]; delivered=np.diff(a['delivered'][:,:T+1],axis=1)
    v=target_metrics(H,delivered,target,m); r=target_metrics(ref,delivered,target,m); R=len(H)
    d={k:arr[:,T] for k,arr in a.items()}; d.update(restricted=v['restricted'],reached=v['reached'],hit=v['hit'],reference_restricted=r['restricted'],reference_reached=r['reached'],reference_hit=r['hit'],false_cross=v['reached'] & (ref[np.arange(R),np.minimum(v['hit'],T)]>target+1e-9),attempts_to_hit=v['attempts'],delivered_to_hit=v['delivered'],exposure=v['exposure'])
    return d


def calculate(cfg,smoke=False):
    R=20 if smoke else cfg['replicates']; seed=cfg['master_seed']+1000000*int(smoke); n=cfg['n']; m=cfg['m']; T=cfg['horizon']
    boot=np.random.default_rng(cfg['bootstrap_seed']+1000000*int(smoke)).integers(0,R,size=(cfg['bootstrap_resamples'],R))
    summary=[]; trials=[]; pairs=[]; traj=[]; controls=[]; comparisons={}
    def contrast(base,label,key,x,y):
        d=x.astype(float)-y.astype(float); lo,hi=bootstrap_mean(d,boot)
        pairs.append(dict(**base,contrast=label,metric=key,mean_difference=float(d.mean()),ci_low=lo,ci_high=hi))
    metrics=('restricted','reached','H','brier','logloss','accuracy','reference_marginal_H','reference_joint_H','cumulative_MI','delivered','max_missing_slot_run')
    for case,arms in cases(cfg):
        c=Config(n=n,m=m,eps=case.eps,rho=case.assumed_rho,horizon=T,prior=case.prior,target=cfg['target_fraction']*n*float(entropy(case.prior)))
        ref=Reference(case); initial_joint=float(ref.joint_H(ref.logprior))*n/case.width
        base=dict(condition=case_id(case),mechanism=case.mechanism,value=case.value,rho=case.rho,actual_eps=case.true_eps,iid_assumed_eps=case.eps,n=n,m=m,prior=case.prior,initial_marginal_H=n*float(entropy(case.prior)),initial_joint_H=initial_joint,target=c.target,replicates=R)
        acc={label:[] for label,_,_ in arms}
        for start in range(0,R,cfg['batch_size']):
            ids=range(start,min(R,start+cfg['batch_size'])); inputs=draws(seed,ids,c); extra=extra_draws(seed,ids,n,T); generated=generate(case,c,inputs,extra)
            for label,p,matched in arms: acc[label].append(simulate(case,c,p,matched,generated))
        data={p:{k:np.concatenate([a[k] for a in v]) for k in v[0]} for p,v in acc.items()}
        # A true joint posterior entropy cannot exceed sum of its marginals.
        for label,a in data.items():
            if np.any(a['reference_joint_H']>a['reference_marginal_H']+1e-8): raise AssertionError('joint/marginal entropy order')
            if np.any(a['cumulative_MI'][:,-1]<-1e-9): raise AssertionError('negative MI')
            for t in range(T+1): traj.append(dict(**base,policy=label,slot=t,filter_eps=case.true_eps if next(a[2] for a in arms if a[0]==label) else case.eps,**{k:float(v[:,t].mean()) for k,v in a.items()}))
        # Matched manager and exact same-history marginal reference must agree.
        for label,_,matched in arms:
            if matched:
                a=data[label]; delta=max(float(np.max(np.abs(a[x]-a[y]))) for x,y in [('H','reference_marginal_H'),('brier','reference_brier'),('logloss','reference_logloss')]); controls.append(dict(condition=base['condition'],policy=label,control='matched_marginal_reference',max_abs_difference=delta,passed=delta<1e-8))
        for t in cfg['endpoints']:
            b=dict(**base,endpoint=t); per={label:endpoints(a,t,c.target,m) for label,a in data.items()}
            for label,p,matched in arms:
                d=per[label]; lo,hi=bootstrap_mean(d['restricted'],boot); wl,wh=wilson(int(d['reached'].sum()),R)
                cols={k:float(v.mean()) for k,v in d.items() if k not in ('hit','reference_hit')}
                total_attempts=m*t*R; delivered=d['delivered'].sum()
                # Realized rates pooled over attempts, not averages of undefined per-trial fractions.
                summary.append(dict(**b,policy=label,matched=matched,filter_eps=case.true_eps if matched else case.eps,**cols,rmst_ci_low=lo,rmst_ci_high=hi,hit_wilson_low=wl,hit_wilson_high=wh,realized_loss=1-delivered/total_attempts,delivery_given_zero=ratio(d['delivered_zero'].sum(),d['attempted_zero'].sum()),delivery_given_one=ratio(d['delivered_one'].sum(),d['attempted_one'].sum()),MI_balance_residual=initial_joint-cols['reference_joint_H']-cols['cumulative_MI']))
                for i in range(R): trials.append(dict(condition=base['condition'],endpoint=t,policy=label,replicate=i,matched=matched,filter_eps=case.true_eps if matched else case.eps,**{k:(int(v[i]) if k in ('hit','reference_hit') and v[i]<=t else '' if k in ('hit','reference_hit') else float(v[i])) for k,v in d.items()}))
                for key in ('H','brier','logloss','restricted','reached'):
                    refkey={'H':'reference_marginal_H','restricted':'reference_restricted','reached':'reference_reached'}.get(key,'reference_'+key)
                    contrast(b,label+'-minus-same-history-reference',key,d[key],d[refkey])
            if case.mechanism.startswith('loss-'):
                for key in metrics: contrast(b,'GREEDY-minus-RR',key,per['GREEDY'][key],per['RR'][key])
                for label,_,_ in arms:
                    group=(case.mechanism,case.rho,t,label)
                    if case.mechanism=='loss-cross' and case.value==1: comparisons[('shared-iid-mask',case.rho,t,label)]=per[label]
                    if case.mechanism=='loss-temporal' and case.value==0:
                        other=comparisons[('shared-iid-mask',case.rho,t,label)]
                        delta=max(float(np.max(np.abs(per[label][k].astype(float)-other[k].astype(float)))) for k in per[label])
                        controls.append(dict(condition=base['condition'],policy=label,control=f'cross1_temporal0_endpoint_{t}',max_abs_difference=delta,passed=delta<1e-10))
                    if case.value==0: comparisons[group]=per[label]
                    else:
                        for key in metrics: contrast(b,label+'-minus-zero-correlation',key,per[label][key],comparisons[group][key])
            else:
                for other in ('GREEDY-assumed','RR-assumed'):
                    for key in metrics: contrast(b,'GREEDY-matched-minus-'+other,key,per['GREEDY-matched'][key],per[other][key])
        print(base['condition'],'complete',flush=True)
    if not all(x['passed'] for x in controls): raise AssertionError('matched-reference control failed')
    return {'summary.csv':summary,'trials.csv.gz':trials,'paired_contrasts.csv':pairs,'mean_trajectories.csv':traj,'controls.csv':controls,'exact_shared_fixture.csv':exact_fixture(cfg)},seed


def verify_e03():
    prev=verify_e02(); p=ROOT/'outputs/revision/E03/manifest.json'; a=json.loads(p.read_text())
    if a['study']!='E03' or a['mode']!='primary' or a['dirty_before'] or a['bound_alarms'] or a['e02_manifest_sha256']!=prev: raise RuntimeError('E03 primary gate failed')
    for k,v in a['inputs'].items():
        if digest(ROOT/k)!=v: raise RuntimeError('E03 input changed: '+k)
    for k,v in a['outputs'].items():
        if digest(p.parent/k)!=v: raise RuntimeError('E03 output changed: '+k)
    return digest(p)


def overlap(rows):
    with (ROOT/'outputs/revision/E01/summary.csv').open() as f: prior={(r['condition'],r['policy'],float(r['target'])):r for r in csv.DictReader(f)}
    result=[]
    for r in rows:
        if r['condition']!='report-error-v0.1-r0.2' or r['endpoint']!=200: continue
        old=prior['static-e010-r020',r['policy'].split('-')[0],60.]
        delta=max(abs(float(r[x])-float(old[y])) for x,y in [('restricted','restricted_mean'),('reached','hit_fraction'),('H','final_H'),('brier','final_brier'),('logloss','final_logloss'),('accuracy','final_accuracy')])
        result.append(dict(condition=r['condition'],policy=r['policy'],control='E01_baseline_overlap',max_abs_difference=delta,passed=delta<1e-8))
    if len(result)!=3 or not all(r['passed'] for r in result): raise AssertionError('E01 baseline overlap mismatch: '+str(result))
    return result


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--smoke',action='store_true'); ap.add_argument('--output',type=Path); args=ap.parse_args()
    cp=ROOT/'configs/revision/E04.json'; cfg=json.loads(cp.read_text()); status=git('status','--porcelain'); head=git('rev-parse','HEAD')
    if not args.smoke and status: raise RuntimeError('commit E03 results and E04 implementation first')
    prev=None if args.smoke else verify_e03(); out=args.output or ROOT/('outputs/revision/E04_smoke' if args.smoke else 'outputs/revision/E04')
    if out.exists() and any(out.iterdir()): raise RuntimeError('output directory must be empty')
    a05.self_check(); tables,seed=calculate(cfg,args.smoke)
    if not args.smoke: tables['overlap_controls.csv']=overlap(tables['summary.csv'])
    out.mkdir(parents=True,exist_ok=True)
    for k,v in tables.items(): write_csv(out/k,v)
    paths=[cp,Path(__file__),*(ROOT/p for p in ['simulation/revision/violations.py','simulation/revision/core.py','scripts/A05_model_validity.py','scripts/run_E01.py','scripts/run_E02.py','scripts/run_E03.py','scripts/A03_feasibility.py','scripts/A04_dynamic_feasibility.py','tests/test_E04.py'])]
    manifest=dict(schema_version=1,study='E04',mode='smoke' if args.smoke else 'primary',code_commit=head,dirty_before=bool(status),status_before=status,config=cfg,e03_manifest_sha256=prev,actual_seed=seed,actual_replicates=20 if args.smoke else cfg['replicates'],python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),inputs={str(p.relative_to(ROOT)):digest(p) for p in paths},outputs={k:digest(out/k) for k in tables},row_counts={k:len(v) for k,v in tables.items()},numerical_settings=dict(greedy_log_odds_round_decimals=TIE_DECIMALS,reference_zero_logodds_tolerance=1e-12),scope='Synthetic static violations; no certificate applied; all targets marginal entropy; exact block reference same history; paired descriptive intervals; loss-mask conditional MI for correlated state-independent erasures; A05 logloss joint, here marginal per component except labeled joint score.')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('E04',manifest['mode'],'complete; controls passed:',len(tables['controls.csv']))

if __name__=='__main__': main()
