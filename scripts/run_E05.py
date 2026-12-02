#!/usr/bin/env python3
"""E05 fixed diagnostic configuration exercise; reuse verified paired trials."""
import argparse
import csv
import gzip
import json
import math
import platform
from itertools import product
from pathlib import Path
import numpy as np
from run_E01 import ROOT, digest, git, write_csv, target_metrics, bootstrap_mean, wilson, tail_screen
from run_E02 import all_bounds, classify
from run_E04 import verify_e03
from A03_feasibility import h
from A04_dynamic_feasibility import dynamic_bounds
from simulation.revision.core import Config, draws, run

POLICIES = ('AGE', 'GREEDY')

def cases(cfg):
    return list(product(cfg['budgets'], cfg['rho'], cfg['q']))

def name(case):
    m,rho,q=case
    return f'm{m:02d}-r{rho:g}-q{q:g}'

def source(case):
    m,rho,q=case
    if q==0 and rho==.2: return 'E02',f'uniform-m{m:02d}'
    if q==0 and rho==.005 and m==10: return 'E01','static-e010-r0005'
    if rho==.2 and q>0 and (m==10 or (q==.003 and m in (5,20))):
        return 'E03',f'q{q:g}-m{m:02d}-T200'
    return None

def analytical(cfg):
    rows=[]; n=cfg['n']; e=cfg['eps']; D=cfg['duration']; tol=cfg['classification_tolerance_slots']
    for case,target in product(cases(cfg),cfg['targets']):
        m,r,q=case
        if q==0:
            L,original,over,opt,constant,U=all_bounds(n,m,n,target,e,r,cfg['eta']); reason='finite-bound'
        else:
            L,U,reason=dynamic_bounds(n,m,n,target,e,r,q); original=over=opt=constant=''
        floor=n*h(q)
        status,ambiguous=('unreachable',False) if reason=='unreachable' else classify(L,U,D,tol)
        if abs(target-floor)<=tol: status,ambiguous='inconclusive',True
        row=dict(condition=name(case),n=n,m=m,rho=r,q=q,eps=e,target=target,duration=D,prediction_floor=floor,necessary_lower=L,greedy_upper=U,bound_reason=reason,status=status,ambiguous=ambiguous)
        for label,bound in [('submitted_band',original),('overshoot_band',over),('optimized_band',opt),('constant_greedy',constant)]:
            row[label]=bound; row[label+'_status']=classify(L,bound,D,tol)[0] if q==0 else 'not-applicable'
        rows.append(row)
    return rows

def verify_e04():
    prev=verify_e03(); p=ROOT/'outputs/revision/E04/manifest.json'; a=json.loads(p.read_text())
    if a['study']!='E04' or a['mode']!='primary' or a['dirty_before'] or a['e03_manifest_sha256']!=prev: raise RuntimeError('E04 primary gate failed')
    for k,v in a['inputs'].items():
        if digest(ROOT/k)!=v: raise RuntimeError('E04 input changed: '+k)
    for k,v in a['outputs'].items():
        if digest(p.parent/k)!=v: raise RuntimeError('E04 output changed: '+k)
    for filename in ('controls.csv','overlap_controls.csv'):
        with (p.parent/filename).open() as f: rows=list(csv.DictReader(f))
        if len(rows)!=a['row_counts'][filename] or not all(r['passed']=='True' for r in rows): raise RuntimeError('E04 control gate failed')
    return digest(p)

def normalized(row, case, study, T):
    m,_,_=case; hit=int(row['hit']) if row['hit']!='' else None; restricted=int(row['restricted']); attempts=int(row['attempts'])
    if (hit is None)!=(row['censored']=='True') or restricted!=(T if hit is None else hit) or not 0<=restricted<=T or attempts!=m*restricted:
        raise ValueError('invalid source trial')
    delivered=int(row['delivered_to_hit_or_T'] if study=='E01' else row['delivered'])
    if not 0<=delivered<=attempts: raise ValueError('invalid delivery count')
    return dict(condition=name(case),policy=row['policy'],target=float(row['target']),replicate=int(row['replicate']),hit='' if hit is None else hit,censored=hit is None,restricted=restricted,attempts=attempts,delivered=delivered,final_H=float(row['final_H']),final_logloss=float(row['final_logloss']),final_brier=float(row['final_brier']),source=study,source_condition=row['condition'])

def check_summary(s,case,cfg):
    m,r,q=case
    expected=dict(n=cfg['n'],m=m,rho=r,q=q,eps=cfg['eps'],horizon=cfg['horizon'],replicates=cfg['replicates'],eta=cfg['eta'])
    if any(float(s[k])!=v for k,v in expected.items()): raise ValueError('source summary model mismatch')
    if 'prior_regime' in s and s['prior_regime']!='uniform': raise ValueError('source prior mismatch')
    if 'filter_q' in s and float(s['filter_q'])!=q: raise ValueError('source filter mismatch')

def load_reuse(cfg):
    result={}; controls=[]
    for study in ('E01','E02','E03'):
        selected={source(c)[1]:c for c in cases(cfg) if source(c) and source(c)[0]==study}
        folder=ROOT/'outputs/revision'/study; manifest=json.loads((folder/'manifest.json').read_text()); mc=manifest['config']; sc=mc['simulation'] if study=='E02' else mc
        if manifest['actual_seed']!=cfg['master_seed'] or manifest['actual_replicates']!=cfg['replicates'] or sc['horizon']!=cfg['horizon'] or (study=='E01' and sc['prior']!=cfg['prior']): raise RuntimeError('source seed/prior/horizon mismatch')
        summary_file='simulation_summary.csv' if study=='E02' else 'summary.csv'
        with (folder/summary_file).open() as f:
            summaries={(r['condition'],r['policy'],float(r['target'])):r for r in csv.DictReader(f) if r['condition'] in selected and r['policy'] in POLICIES and float(r['target']) in cfg['targets']}
        trials_file='simulation_trials.csv.gz' if study=='E02' else 'trials.csv.gz'
        with gzip.open(folder/trials_file,'rt',newline='') as f:
            for r in csv.DictReader(f):
                if r['condition'] not in selected or r['policy'] not in POLICIES or float(r['target']) not in cfg['targets']: continue
                c=selected[r['condition']]; key=(c,r['policy'],float(r['target']))
                result.setdefault(key,[]).append(normalized(r,c,study,cfg['horizon']))
        for condition,c in selected.items():
            for p,t in product(POLICIES,cfg['targets']):
                s=summaries[condition,p,t]; check_summary(s,c,cfg); rows=result[c,p,t]; rows.sort(key=lambda x:x['replicate'])
                if [r['replicate'] for r in rows]!=list(range(cfg['replicates'])): raise AssertionError('source replicate set invalid')
                diff=max(abs(np.mean([r[a] for r in rows])-float(s[b])) for a,b in [('restricted','restricted_mean'),('attempts','mean_attempts'),('final_H','final_H'),('final_logloss','final_logloss'),('final_brier','final_brier')])
                hit_diff=abs(np.mean([not r['censored'] for r in rows])-float(s['hit_fraction']))
                if max(diff,hit_diff)>1e-9: raise AssertionError('source aggregate mismatch')
                controls.append(dict(condition=name(c),policy=p,target=t,source=study,source_condition=condition,max_abs_difference=max(diff,hit_diff),passed=True))
    return result,controls

def simulate_case(cfg,case,R,seed):
    m,rho,q=case; c=Config(n=cfg['n'],m=m,eps=cfg['eps'],rho=rho,q=q,eta=cfg['eta'],horizon=cfg['horizon'],target=cfg['targets'][0],prior=cfg['prior']); result={(case,p,float(t)):[] for p,t in product(POLICIES,cfg['targets'])}
    for start in range(0,R,cfg['batch_size']):
        ids=list(range(start,min(R,start+cfg['batch_size']))); inputs=draws(seed,ids,c)
        for p in POLICIES:
            a=run(c,p,inputs)
            for t in cfg['targets']:
                v=target_metrics(a['H'],a['delivered'],t,m)
                for j,i in enumerate(ids):
                    result[case,p,float(t)].append(dict(condition=name(case),policy=p,target=float(t),replicate=i,hit=int(v['hit'][j]) if v['reached'][j] else '',censored=not bool(v['reached'][j]),restricted=int(v['restricted'][j]),attempts=int(v['attempts'][j]),delivered=int(v['delivered'][j]),final_H=float(a['H'][j,-1]),final_logloss=float(a['logloss'][j,-1]),final_brier=float(a['brier'][j,-1]),source='E05',source_condition=name(case)))
    return result

def calculate(cfg,smoke=False):
    R=20 if smoke else cfg['replicates']; seed=cfg['master_seed']+1000000*int(smoke); T=cfg['horizon']; D=cfg['duration']; grid=analytical(cfg)
    index={(r['condition'],r['target']):r for r in grid}; records,controls=({},[]) if smoke else load_reuse(cfg)
    boot=np.random.default_rng(cfg['bootstrap_seed']+1000000*int(smoke)).integers(0,R,size=(cfg['bootstrap_resamples'],R))
    summary=[]; pairs=[]; trials=[]; inventory=[]
    for case in cases(cfg):
        src=None if smoke else source(case)
        if src is None: records.update(simulate_case(cfg,case,R,seed))
        inventory.append(dict(condition=name(case),m=case[0],rho=case[1],q=case[2],source=src[0] if src else 'E05',source_condition=src[1] if src else name(case),replicates=R,new_runs=0 if src else 2*R))
        for t in cfg['targets']:
            ar=index[name(case),t]; per={}
            for p in POLICIES:
                rows=records[case,p,float(t)]; trials.extend(rows)
                values=np.array([r['restricted'] for r in rows]); hit=np.array([not r['censored'] for r in rows]); byD=np.array([not r['censored'] and r['hit']<=D for r in rows]); per[p]=(values,hit,byD)
                lo,hi=bootstrap_mean(values,boot); wl,wh=wilson(int(hit.sum()),R); dl,dh=wilson(int(byD.sum()),R)
                if ar['status']=='unreachable':
                    if hit.any(): raise AssertionError('unreachable hit')
                    screen=dict(bound_alarm=False)
                else: screen=tail_screen(values,hit,T,ar['necessary_lower'],ar['greedy_upper'] if p=='GREEDY' else math.inf)
                summary.append(dict(condition=name(case),m=case[0],rho=case[1],q=case[2],target=t,policy=p,replicates=R,horizon=T,source=rows[0]['source'],restricted_mean=values.mean(),rmst_ci_low=lo,rmst_ci_high=hi,hit_fraction=hit.mean(),hit_wilson_low=wl,hit_wilson_high=wh,hit_by_D_fraction=byD.mean(),hit_by_D_wilson_low=dl,hit_by_D_wilson_high=dh,mean_attempts=np.mean([r['attempts'] for r in rows]),mean_delivered=np.mean([r['delivered'] for r in rows]),final_H=np.mean([r['final_H'] for r in rows]),final_logloss=np.mean([r['final_logloss'] for r in rows]),final_brier=np.mean([r['final_brier'] for r in rows]),greedy_requirement_status=ar['status'],policy_upper=ar['greedy_upper'] if p=='GREEDY' else math.inf,bound_alarm=screen['bound_alarm']))
            for k,metric in enumerate(('restricted_time','hit_fraction','hit_by_D_fraction')):
                v=per['GREEDY'][k].astype(float)-per['AGE'][k].astype(float); lo,hi=bootstrap_mean(v,boot)
                pairs.append(dict(condition=name(case),target=t,contrast='GREEDY-minus-AGE',metric=metric,mean_difference=v.mean(),ci_low=lo,ci_high=hi))
        print(name(case),'reused '+src[0] if src else 'simulated',flush=True)
    decisions=[]
    for r,q,t in product(cfg['rho'],cfg['q'],cfg['targets']):
        a=[x for x in grid if x['rho']==r and x['q']==q and x['target']==t]; cert=[x['m'] for x in a if x['status']=='certified']; infeasible=[x['m'] for x in a if x['status']=='infeasible']; inconclusive=[x['m'] for x in a if x['status']=='inconclusive']; unreachable=[x['m'] for x in a if x['status']=='unreachable']
        decisions.append(dict(rho=r,q=q,target=t,duration=D,certified_budgets=';'.join(map(str,cert)),infeasible_budgets=';'.join(map(str,infeasible)),inconclusive_budgets=';'.join(map(str,inconclusive)),unreachable_budgets=';'.join(map(str,unreachable)),minimum_tested_certified_budget=min(cert) if cert else ''))
    tables={'analytical_grid.csv':grid,'summary.csv':summary,'trials.csv.gz':trials,'paired_contrasts.csv':pairs,'configuration_decisions.csv':decisions,'source_inventory.csv':inventory}
    if controls: tables['reuse_controls.csv']=controls
    return tables,seed

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--smoke',action='store_true'); ap.add_argument('--output',type=Path); args=ap.parse_args()
    cp=ROOT/'configs/revision/E05.json'; cfg=json.loads(cp.read_text()); status=git('status','--porcelain'); head=git('rev-parse','HEAD')
    if not args.smoke and status: raise RuntimeError('commit E04 results and E05 implementation first')
    prev=None if args.smoke else verify_e04(); out=args.output or ROOT/('outputs/revision/E05_smoke' if args.smoke else 'outputs/revision/E05')
    if out.exists() and any(out.iterdir()): raise RuntimeError('output directory must be empty')
    tables,seed=calculate(cfg,args.smoke); out.mkdir(parents=True,exist_ok=True)
    for k,v in tables.items(): write_csv(out/k,v)
    paths=[cp,Path(__file__),*(ROOT/p for p in ['simulation/revision/core.py','scripts/A03_feasibility.py','scripts/A04_dynamic_feasibility.py','scripts/run_E01.py','scripts/run_E02.py','scripts/run_E03.py','scripts/run_E04.py','tests/test_E05.py'])]
    manifest=dict(schema_version=1,study='E05',mode='smoke' if args.smoke else 'primary',code_commit=head,dirty_before=bool(status),status_before=status,config=cfg,e04_manifest_sha256=prev,source_manifests={s:digest(ROOT/'outputs/revision'/s/'manifest.json') for s in ('E01','E02','E03')} if not args.smoke else {},actual_seed=seed,actual_replicates=20 if args.smoke else cfg['replicates'],python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),inputs={str(p.relative_to(ROOT)):digest(p) for p in paths},outputs={k:digest(out/k) for k in tables},row_counts={k:len(v) for k,v in tables.items()},new_runs=sum(r['new_runs'] for r in tables['source_inventory.csv']),bound_alarms=sum(r['bound_alarm'] for r in tables['summary.csv']),scope='Illustrative synthetic design, fixed expected-time requirement not deadline guarantee; same-seed reused trials are not independent replications; hit by D descriptive; minimum certified budget among tested configurations only; no operational calibration.')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n'); print('E05',manifest['mode'],'complete; bound alarms:',manifest['bound_alarms'])

if __name__=='__main__': main()
