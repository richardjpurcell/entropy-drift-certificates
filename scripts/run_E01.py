#!/usr/bin/env python3
"""E01 equal-budget matched-model comparison. No changes to E00 or v14."""
import argparse
import csv
import hashlib
import gzip
import io
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from simulation.revision.core import Config, draws, run, BAND_TOL, TIE_DECIMALS
from A03_feasibility import h, bounds
from A04_dynamic_feasibility import dynamic_bounds


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True).strip()


def write_csv(path, rows):
    def emit(f):
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    if path.suffix == '.gz':
        with path.open('wb') as raw, gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as gz, io.TextIOWrapper(gz, encoding='utf-8', newline='') as f:
            emit(f)
    else:
        with path.open('w', newline='', encoding='utf-8') as f:
            emit(f)


def target_metrics(H, delivered, target, m):
    """First pre-query crossing, including t=0 and T; no hit is T+1."""
    T = H.shape[1]-1
    reached = H <= target
    hit = np.where(reached.any(axis=1), reached.argmax(axis=1), T+1)
    restricted = np.minimum(hit, T)
    before = np.arange(T)[None, :] < restricted[:, None]
    return dict(hit=hit, reached=hit<=T, restricted=restricted,
                attempts=m*restricted, delivered=(before*delivered).sum(axis=1),
                exposure=(before*H[:, :-1]).sum(axis=1))


def wilson(k, n):
    z = 1.959963984540054
    p = k/n
    den = 1+z*z/n
    center = (p+z*z/(2*n))/den
    radius = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return max(0., center-radius), min(1., center+radius)


def bootstrap_mean(v, indices):
    v = np.asarray(v, dtype=float)
    if not np.isfinite(v).all():
        raise ValueError('non-finite values in matched E01 bootstrap')
    means = np.concatenate([v[i].mean(axis=1) for i in np.array_split(indices, 20)])
    return tuple(float(x) for x in np.quantile(means, [.025, .975]))


def binom_upper(k, n, alpha=.025):
    """One-sided Clopper-Pearson upper limit via binomial CDF inversion."""
    if k == n:
        return 1.
    if k == 0:
        return -math.expm1(math.log(alpha)/n)
    logs = [math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1) for i in range(k+1)]
    lo, hi = 0., 1.
    for _ in range(60):
        p = (lo+hi)/2
        vals = [a+i*math.log(p)+(n-i)*math.log1p(-p) for i,a in enumerate(logs)]
        mx = max(vals)
        cdf = mx+math.log(math.fsum(math.exp(v-mx) for v in vals))
        if cdf > math.log(alpha):
            lo = p
        else:
            hi = p
    return hi


def tail_screen(restricted, reached, T, lower, upper):
    """Conservative finite-sample screen, not proof or equivalence test."""
    n = len(restricted)
    margin = T*math.sqrt(math.log(40)/(2*n))
    rmean = float(restricted.mean())
    lo = max(0., rmean-margin)
    rhi = min(T, rmean+margin)
    survivor = binom_upper(n-int(reached.sum()), n)
    hi = rhi+survivor*upper if math.isfinite(upper) else math.inf
    alarm = lo>upper+1e-8 or hi<lower-1e-8
    return dict(unrestricted_mean_lower_screen=lo, survivor_upper_975=survivor,
                unrestricted_mean_upper_screen=hi, bound_alarm=alarm)


def validate_e00():
    base = ROOT/'outputs/revision/E00'
    manifest = json.loads((base/'manifest.json').read_text())
    if manifest.get('gate_pass') is not True or manifest.get('dirty_before') is not False:
        raise RuntimeError('E00 clean baseline gate required')
    for rel, expected in manifest['inputs'].items():
        if digest(ROOT/rel) != expected:
            raise RuntimeError('E00 input changed: '+rel)
    for name, expected in manifest['outputs'].items():
        if digest(base/name) != expected:
            raise RuntimeError('E00 output changed: '+name)
    return digest(base/'manifest.json')


def calculate(cfg, smoke=False):
    R = 20 if smoke else cfg['replicates']
    seed = cfg['master_seed']+1000000 if smoke else cfg['master_seed']
    T = cfg['horizon']; m = cfg['m']; n = cfg['n']
    targets = [(str(x), float(x)) if x != 'v14_threshold' else
               (x, m-1+(n-m+1)*h(cfg['eta'])) for x in cfg['targets']]
    ids = np.arange(R)
    # Same bootstrap replicate indices across metrics/conditions; paired within condition.
    bootstrap = np.random.default_rng(cfg['bootstrap_seed']+int(smoke)*1000000).integers(0,R,size=(cfg['bootstrap_resamples'],R))
    summary, trials, pairs, traj, controls = [], [], [], [], []
    for cond in cfg['conditions']:
        c = Config(n=n,m=m,eps=cond['eps'],rho=cond['rho'],q=cond['q'],eta=cfg['eta'],horizon=T,target=cfg['primary_target'],prior=cfg['prior'])
        base = dict(condition=cond['id'],eps=c.eps,rho=c.rho,q=c.q,n=n,m=m,eta=c.eta,horizon=T)
        accum = {p: [] for p in cfg['policies']}
        exact_age = c.eps==0 and c.q>0
        for start in range(0,R,cfg['batch_size']):
            inputs = draws(seed,ids[start:start+cfg['batch_size']],c)
            for p in cfg['policies']:
                r = run(c,p,inputs,trace=exact_age and p in ('AGE','GREEDY'))
                if exact_age and p=='AGE':
                    age_actions=np.stack(r['actions']); age_H=r['H']
                if exact_age and p=='GREEDY':
                    if not np.array_equal(np.sort(age_actions,axis=-1),np.sort(np.stack(r['actions']),axis=-1)) or not np.allclose(age_H,r['H'],rtol=0,atol=1e-10):
                        raise AssertionError('exact-report AGE/GREEDY control failed')
                accum[p].append({k:r[k] for k in ('H','post','model_mi','prediction_change','delivered','brier','logloss','accuracy')})
        data = {p:{k:np.concatenate([r[k] for r in rs]) for k in rs[0]} for p,rs in accum.items()}
        if exact_age:
            controls.append(dict(condition=cond['id'],replicates=R,slots=T,control='exact_report_age_greedy_same_sets_and_entropy',passed=True))
        endpoint = {}
        for p,r in data.items():
            endpoint[p] = dict(final_H=r['H'][:,-1], final_brier=r['brier'][:,-1],final_logloss=r['logloss'][:,-1],final_accuracy=r['accuracy'][:,-1],full_delivered=r['delivered'].sum(axis=1))
            for t in range(T+1):
                traj.append(dict(**base,policy=p,slot=t,mean_H=r['H'][:,t].mean(),mean_brier=r['brier'][:,t].mean(),mean_logloss=r['logloss'][:,t].mean(),mean_accuracy=r['accuracy'][:,t].mean(),mean_post_H=r['post'][:,t].mean() if t<T else '',mean_conditional_MI=r['model_mi'][:,t].mean() if t<T else '',mean_prediction_change=r['prediction_change'][:,t].mean() if t<T else '',mean_delivered=r['delivered'][:,t].mean() if t<T else ''))
        for key,target in targets:
            L=(n-target)/(m*(1-c.rho)*(1-h(c.eps)))
            if c.q==0:
                _,band,_,_,greedy=bounds(n,m,n,target,c.eps,c.rho,c.eta)
            else:
                _,greedy,_=dynamic_bounds(n,m,n,target,c.eps,c.rho,c.q); band=math.inf
            # For exact-report case, A03's inverse entropy numerical evaluation is still valid.
            tm={p:target_metrics(r['H'],r['delivered'],target,m) for p,r in data.items()}
            for p,v in tm.items():
                count=int(v['reached'].sum()); wl,wh=wilson(count,R)
                a,b=bootstrap_mean(v['restricted'],bootstrap)
                U={'BAND':band,'GREEDY':greedy}.get(p,math.inf)
                screen=tail_screen(v['restricted'],v['reached'],T,L,U)
                # A quantile is identified only if its empirical order statistic is an observed hit.
                ordered=np.sort(v['hit'])
                quantiles={f'hit_p{pct:02d}':int(ordered[max(0,math.ceil(R*pct/100)-1)]) if ordered[max(0,math.ceil(R*pct/100)-1)]<=T else '' for pct in (5,50,95)}
                row=dict(**base,policy=p,target_id=key,target=target,replicates=R,reached=count,censored=R-count,hit_fraction=count/R,hit_wilson_low=wl,hit_wilson_high=wh,restricted_mean=v['restricted'].mean(),rmst_ci_low=a,rmst_ci_high=b,completed_mean=float(v['hit'][v['reached']].mean()) if count else '',completed_mean_scope='conditional_on_hit',**quantiles,mean_attempts=v['attempts'].mean(),mean_delivered_to_hit_or_T=v['delivered'].mean(),mean_pre_hit_or_T_exposure=v['exposure'].mean(),**{k:float(x.mean()) for k,x in endpoint[p].items()},necessary_lower=L,policy_upper=U,**screen)
                summary.append(row)
                for i in ids:
                    trials.append(dict(condition=cond['id'],policy=p,target_id=key,target=target,replicate=int(i),hit=int(v['hit'][i]) if v['reached'][i] else '',censored=not bool(v['reached'][i]),restricted=int(v['restricted'][i]),attempts=int(v['attempts'][i]),delivered_to_hit_or_T=int(v['delivered'][i]),exposure=float(v['exposure'][i]),**{k:float(x[i]) for k,x in endpoint[p].items()}))
            for p in ('RR','AGE','BAND'):
                metrics={'restricted_time':(tm['GREEDY']['restricted'],tm[p]['restricted']), 'hit_fraction':(tm['GREEDY']['reached'],tm[p]['reached'])}
                if target==cfg['primary_target']:
                    metrics.update({k:(endpoint['GREEDY'][k],endpoint[p][k]) for k in ('final_brier','final_logloss','final_accuracy','final_H')})
                for metric,(x,y) in metrics.items():
                    v=x.astype(float)-y.astype(float); a,b=bootstrap_mean(v,bootstrap)
                    pairs.append(dict(**base,target_id=key,target=target,contrast='GREEDY-minus-'+p,metric=metric,replicates=R,mean_difference=v.mean(),ci_low=a,ci_high=b))
        print(cond['id'], 'complete', flush=True)
    return {'summary.csv':summary,'trials.csv.gz':trials,'paired_contrasts.csv':pairs,'mean_trajectories.csv':traj,'controls.csv':controls},seed


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--smoke',action='store_true')
    parser.add_argument('--output',type=Path)
    args=parser.parse_args(); cp=ROOT/'configs/revision/E01.json'; cfg=json.loads(cp.read_text())
    status=git('status','--porcelain'); head=git('rev-parse','HEAD')
    if not args.smoke and status:
        raise RuntimeError('commit E00 outputs and E01 implementation before primary run')
    e00_hash=validate_e00() if not args.smoke else None
    out=args.output or ROOT/('outputs/revision/E01_smoke' if args.smoke else 'outputs/revision/E01')
    if out.exists() and any(out.iterdir()):
        raise RuntimeError('output directory must be empty: '+str(out))
    tables,seed=calculate(cfg,args.smoke)
    out.mkdir(parents=True,exist_ok=True)
    for name,rows in tables.items(): write_csv(out/name,rows)
    files=[cp,Path(__file__),ROOT/'simulation/revision/core.py',ROOT/'scripts/A03_feasibility.py',ROOT/'scripts/A04_dynamic_feasibility.py',ROOT/'tests/test_E01.py']
    alarms=sum(r['bound_alarm'] for r in tables['summary.csv'])
    manifest=dict(schema_version=1,study='E01',smoke=args.smoke,code_commit=head,dirty_before=bool(status),status_before=status,config=cfg,actual_seed=seed,actual_replicates=20 if args.smoke else cfg['replicates'],python=platform.python_version(),numpy=np.__version__,platform=platform.platform(),e00_manifest_sha256=e00_hash,inputs={str(p.relative_to(ROOT)):digest(p) for p in files},outputs={name:digest(out/name) for name in tables},row_counts={k:len(v) for k,v in tables.items()},numerical_settings=dict(band_log_odds_boundary_tolerance=BAND_TOL,greedy_log_odds_round_decimals=TIE_DECIMALS),rng='E00 PCG64 replicate-keyed common potential draws; separate bootstrap seed',units=dict(entropy='bits',duration='slots',logloss='bits per component'),bound_alarms=alarms,scope='Matched synthetic model; percentile paired bootstrap descriptive, no multiplicity adjustment; Hoeffding/Clopper-Pearson tail screen not formal simultaneous coverage across grid.')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('E01', 'SMOKE' if args.smoke else 'PRIMARY', 'complete; bound alarms:',alarms)
    return int(alarms>0)


if __name__=='__main__': sys.exit(main())
