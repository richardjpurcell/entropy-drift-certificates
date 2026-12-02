#!/usr/bin/env python3
"""E00 static reproduction: import original in memory, preserve all baseline files."""
import argparse
import csv
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from simulation.revision.core import Config, draws, run


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()


def write_csv(path, rows):
    with path.open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)


def z_difference(x,y):
    se=math.sqrt(float(x.var(ddof=1)/len(x)+y.var(ddof=1)/len(y)))
    diff=float(x.mean()-y.mean())
    return diff/se if se else (0. if diff==0 else math.copysign(math.inf,diff))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'outputs/revision/E00')
    args=parser.parse_args()
    cp=ROOT/'configs/revision/E00.json'; cfg=json.loads(cp.read_text()); out=args.output
    old_path=ROOT/'simulation/simulate_entropy_band.py'; archive=ROOT/'results/entropy_band_simulation_summary.csv'
    status=git('status','--porcelain'); head=git('rev-parse','HEAD')
    changed=git('diff','--name-only','tnsm-v14-baseline','--','simulation/simulate_entropy_band.py','simulation/entropy_band_simulation_summary.csv','results/entropy_band_simulation_summary.csv','figures/entropy_band_simulation.pdf','figures/entropy_band_simulation.png')
    if changed:
        raise RuntimeError('frozen baseline files differ from tag: '+changed)
    spec=importlib.util.spec_from_file_location('v14_reference',old_path)
    old=importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
    assert (old.RUNS,old.N,old.M,old.HORIZON,old.ETA,old.EPSILON,old.SEED,tuple(old.RHOS)) == (cfg['replicates'],cfg['n'],cfg['m'],cfg['horizon'],cfg['eta'],cfg['eps'],cfg['baseline_seed'],tuple(cfg['rho'])), 'baseline configuration differs'
    with archive.open(newline='') as f:
        archived={float(r['rho']):r for r in csv.DictReader(f)}
    h=old.binary_entropy_scalar
    threshold=(old.M-1)+(old.N-old.M+1)*h(old.ETA)
    cn=h(old.ETA*(1-old.EPSILON)+(1-old.ETA)*old.EPSILON)-h(old.EPSILON)
    rows=[]; trials=[]; trajectories=[]
    for rho,child in zip(cfg['rho'],np.random.SeedSequence(old.SEED).spawn(len(cfg['rho']))):
        old_H,old_hit,old_dec=old.simulate_loss_level(rho,np.random.default_rng(child))
        gap=(1-rho)*old.M*cn
        original={'rho':rho,'certified_gap_bits_per_slot':gap,'certified_hitting_time_bound_slots':old.N/gap,
            'empirical_mean_hitting_time_slots':float(old_hit.mean()),'empirical_hitting_time_p05_slots':float(np.quantile(old_hit,.05)),
            'empirical_hitting_time_p95_slots':float(np.quantile(old_hit,.95)), 'empirical_mean_decrement_bits_per_slot':float(old_dec.mean())}
        exact=all(v==float(archived[rho][k]) for k,v in original.items())
        print(f'rho={rho}: original archive numeric exact={exact}',flush=True)
        c=Config(n=cfg['n'],m=cfg['m'],eps=cfg['eps'],rho=rho,q=cfg['q'],eta=cfg['eta'],horizon=cfg['horizon'],target=threshold)
        parts=[]
        for start in range(0,cfg['replicates'],cfg['batch_size']):
            ids=range(start,min(start+cfg['batch_size'],cfg['replicates']))
            parts.append(run(c,'BAND',draws(cfg['master_seed'],ids,c)))
        r={k:np.concatenate([p[k] for p in parts],axis=0) for k in parts[0]}
        hit=r['hit']; cens=r['censored']; valid=~cens
        dec=np.full(len(hit),np.nan)
        dec[valid]=(r['H'][valid,0]-r['H'][np.flatnonzero(valid),hit[valid]])/hit[valid]
        z_hit=z_difference(hit,old_hit) if valid.all() else math.nan
        z_dec=z_difference(dec,old_dec) if valid.all() else math.nan
        compatible=bool(valid.all() and abs(z_hit)<=cfg['comparison_z_limit'] and abs(z_dec)<=cfg['comparison_z_limit'])
        rows.append(dict(rho=rho,archived_exact=exact,replicates=len(hit),censored=int(cens.sum()),threshold=threshold,
            original_hit_mean=float(old_hit.mean()),new_restricted_mean=float(r['restricted'].mean()),
            new_completed_mean=float(hit[valid].mean()) if valid.any() else '',original_dec_mean=float(old_dec.mean()),
            new_completed_dec_mean=float(dec[valid].mean()) if valid.any() else '',hit_z=z_hit,decrement_z=z_dec,screen_pass=compatible,
            original_hit_p05=float(np.quantile(old_hit,.05)),original_hit_p95=float(np.quantile(old_hit,.95)),
            new_hit_p05=float(np.quantile(hit,.05)) if valid.all() else '',new_hit_p95=float(np.quantile(hit,.95)) if valid.all() else ''))
        print(f'  new restricted mean={r["restricted"].mean():.6f}, censored={cens.sum()}, z_hit={z_hit:.3f}, z_dec={z_dec:.3f}, screen={compatible}',flush=True)
        for i in range(len(hit)):
            trials.append(dict(rho=rho,replicate=i,hit_slot='' if cens[i] else int(hit[i]),censored=int(cens[i]),restricted_slots=int(r['restricted'][i]),
                initial_entropy=r['H'][i,0],final_entropy=r['H'][i,-1],brier=r['brier'][i,-1],logloss=r['logloss'][i,-1],accuracy=r['accuracy'][i,-1],
                attempts_before=int(r['attempts'][i]),delivered_before=int(r['delivered_before'][i]),entropy_exposure=r['exposure'][i],decrement_before_hit='' if cens[i] else dec[i]))
        for t in range(c.horizon+1):
            trajectories.append(dict(rho=rho,slot=t,original_mean_H=old_H[:,t].mean(),new_mean_H=r['H'][:,t].mean(),
                new_mean_post_H='' if t==c.horizon else r['post'][:,t].mean(),new_mean_model_MI='' if t==c.horizon else r['model_mi'][:,t].mean()))
    out.mkdir(parents=True,exist_ok=True)
    write_csv(out/'baseline_comparison.csv',rows); write_csv(out/'trials.csv',trials); write_csv(out/'mean_trajectories.csv',trajectories)
    files=[old_path,archive,cp,Path(__file__),ROOT/'simulation/revision/core.py',ROOT/'tests/test_revision_core.py',ROOT/'scripts/A03_feasibility.py',ROOT/'scripts/A04_dynamic_feasibility.py',ROOT/'scripts/A05_model_validity.py']
    manifest=dict(schema_version=1,study='E00',code_commit=head,dirty_before=bool(status),status_before=status,
        python=platform.python_version(),numpy=np.__version__,matplotlib=__import__('matplotlib').__version__,platform=platform.platform(),config=cfg,threshold=threshold,
        rng='PCG64 SeedSequence([master_seed, replicate_id, stream_id]); streams initial/noise/loss/flip = 0/1/2/3',
        numerical_settings={'greedy_log_odds_round_decimals':12,'band_log_odds_boundary_tolerance':1e-12},
        units={'entropy':'bits','duration':'slots','logloss':'bits per component'},
        inputs={str(p.relative_to(ROOT)):digest(p) for p in files},
        outputs={name:digest(out/name) for name in ('baseline_comparison.csv','trials.csv','mean_trajectories.csv')},
        gate_pass=all(r['archived_exact'] and r['screen_pass'] for r in rows),
        scope='Screen of two independent Monte Carlo summaries, not formal equivalence; no comparison among policies.')
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
    print('E00 baseline screen:', 'PASS' if manifest['gate_pass'] else 'REVIEW REQUIRED')
    return 0 if manifest['gate_pass'] else 1

if __name__=='__main__': sys.exit(main())
