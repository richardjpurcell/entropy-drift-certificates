# E01 — Equal-budget polling comparison

Status: implementation prepared; primary results pending.
Protocol: `docs/revision/S02_experimental_protocol.md`, commit e25780c.

## E00 integration gate (2026-12-02)

Author reported 10/10 core tests passing; implementation commit `5ba6676`.
Original archive reproduced numerically exactly at all three loss levels; new
BAND implementation 5000 replicates per loss, no censoring; comparison
screen passed at all levels (hit z=-0.700, 0.700, 0.943; decrement z=0.639,
-0.227, -0.800). Original/new means: 13.3126/13.3018, 16.5402/16.5562,
26.1984/26.2404. Identical empirical 5–95% ranges. E00 manifest reports a
clean source commit, PCG64 replicate-keyed draws, SHA256 input and output
hashes. This is a statistical consistency screen, not formal equivalence.
Before primary E01, commit E00 outputs; runner validates E00 manifest and
all recorded file hashes and rejects a dirty repository. E04-specific model
extensions remain unimplemented; passing E00 is not a verification of them.

## Design

Twelve unique conditions serialized in `configs/revision/E01.json`: five
static error levels at rho=.2, six static loss levels at eps=.1 (one shared
condition), two dynamic exact/noisy conditions q=.003. Uniform prior, N=100,
m=10, eta=.1. Four policies RR, AGE, BAND and GREEDY. Independent 1000 replicate
IDs per condition; paired exogenous draws across all policies, master seed
20261202, common horizon 200. Reuse trajectories for targets 20,40,60,80 and
v14 threshold; 60 is primary. All policies continue after the first crossing.
No policy uses target in its selection. The exact-report dynamic control checks
AGE and GREEDY selected sets and entropy trajectories for every replicate.
No new algorithm superiority claim; no alert baseline because no independent
alert stream or equal-cost model was defined. E02 handles eta/m and prior sweeps.

## Output and inference

- `summary.csv`: 240 rows, one per condition/policy/target; hit count, Wilson
  interval, restricted mean, percentile bootstrap interval, completed-only
  mean explicitly labeled, identified nearest-rank quantiles (blank if
  censored at that rank), pre-crossing or T acquisition costs and exposure,
  fixed-horizon scores and entropy, analytical necessary/policy-specific
  sufficient bounds and conservative tail screens.
- `trials.csv.gz`: 240000 rows, gzip-compressed LF CSV, deterministic mtime;
  key condition/policy/target_id/replicate. Missing hit denotes censoring,
  not a hit at T. Fixed-horizon scores repeated across targets by design.
- `paired_contrasts.csv`: 504 rows; GREEDY minus each comparator in restricted
  time and hit fraction at every target, plus fixed-horizon Brier/log loss,
  accuracy and entropy at primary target only (not repeated as independent
  outcomes). Paired percentile intervals, 2000 resamples from a separate
  fixed RNG seed 20261203, descriptive without multiplicity adjustment.
- `mean_trajectories.csv`: 9648 rows, including slot-200 predictive entropy
  and scores; post-observation entropy, model conditional MI and prediction
  change refer to the transition from slot t to t+1, blank at T.
- `controls.csv`: exact-report AGE/GREEDY selected-set/entropy equality.
- `manifest.json`: config, code identity, environment, E00 manifest hash,
  file digests, row counts, seeds and numerical settings.

A necessary information-rate lower bound applies to all four matched policies.
The sufficient upper bound is A01 fixed-band overshoot for static BAND when
applicable, A03 variable drift for static GREEDY, A04 variable drift for dynamic
GREEDY; no upper bound assigned to other policies or dynamic BAND. Uniform
remaining-time upper bound uses H0=N. Conservative screen uses one-sided
Hoeffding restricted-mean limits and Clopper-Pearson upper survivor limit,
each at 97.5%; upper tail bound has at least 95% per-cell coverage in exact
arithmetic under the model, not simultaneous across the grid. Alarm if lower
screen exceeds U or upper screen falls below L. No alarm is not proof of
validity. A03/A04 numerical approximations and core tie tolerances remain as
previously documented; proof review required. Finite horizon estimates do
not establish a hard deadline or unrestricted mean. Infinite upper bound
indicates no assigned certificate, not necessarily infinite hitting time.

## Verification and execution

Run unit tests in `tests/test_E01.py` plus existing core tests. Use
`python scripts/run_E01.py --smoke --output /tmp/unique-path` for 20 replicate
IDs per condition in a separate seed namespace, excluded from research
results. Primary: `python scripts/run_E01.py` after committing code and E00
outputs. Output directory must be empty. Validate counts and manifest, inspect
all conditions (including no benefit/equivalence cases), review alarms before
committing output. Do not change the design based on observed primary outcomes
without recording a new study. Preserve original files.

Container verification: four new unit tests and 12-condition smoke calculation
passed, including exact-report AGE/GREEDY control, no bound alarms. No primary
E01 results generated in this step. The local author's full run with E00
manifest validation remains required. Parameter calibration, independent proof
review, prior-art comparison and manuscript revision remain outstanding.
