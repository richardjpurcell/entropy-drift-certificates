# E00 — Matched simulation core and baseline verification

Date: 2026-12-02
Parent commit: e25780c
Protocol: S02_experimental_protocol.md, v1.0
Baseline: tnsm-v14-baseline (c449a2c)
Status: implementation and container checks complete; local baseline integration and author verification pending.

## Scope

The new core implements independent binary latent states, homogeneous BSC reporting, independent erasures, and independent symmetric transitions. Filter epsilon and q can differ from the true generator for single-component misspecification controls. No delayed reports, dependent states, state-dependent delivery, or correlated errors/erasures yet. These require separate E04 implementations and reference tests. No E01 comparative outcomes have been generated. The optional small-model dynamic program is deferred; no global optimality claim.

## Source audit and numerical conventions

Original source inspected at https://raw.githubusercontent.com/richardjpurcell/entropy-drift-certificates/c449a2c/simulation/simulate_entropy_band.py . It uses 5000 runs per loss level, 50 slots, seed 20260804 with a spawned RNG per loss level; selected-attempt random draws, uniform product prior, eligible-first ascending index and ascending-index fallback. The original statistic is the arithmetic mean across trials of (H0-H_at_hit)/tau, not a pooled decrement. Preserve the original script, results and figures. Do not equate new and old random streams.

The new core uses log odds rather than repeated raw probability updates. No clipping of beliefs; contradictory zero-probability evidence raises explicitly. Scores use log odds directly, allowing infinite log loss for impossible asserted truth. Band endpoints are inclusive with a 1e-12 tolerance in log odds; GREEDY ranks absolute log odds rounded to 12 decimal places, with ascending index ties. This addresses numerical asymmetry; it can differ from literal raw floating-point comparisons in v14. Identical-input verification compares the mathematical policy with an independently implemented scalar probability reference; no claim of bitwise replay of the legacy RNG. The small tie tolerance may treat extremely close but mathematically unequal beliefs as tied; document this when invoking an exact greedy theorem. Only exact matched model results are covered by that theorem; numerical implementations use the documented tolerance.

## Model and randomness

At each slot, query X_t, update with delivered observations, then transition and predict X_(t+1). Record H_t, post-report entropy, model-predicted MI and prediction entropy change. For the matched model this MI is true conditional MI; do not call it true under mismatched filtering. First hit includes t=0 and T, uses pre-query entropy and is recorded before the next query. Censored hits use internal sentinel T+1, blank hit_slot in CSV, explicit censor flag and restricted time T. All policies continue to T. Track attempts, deliveries and entropy exposure up to first hit or censor, and marginal scores against the contemporaneous state.

NumPy PCG64 with SeedSequence([master_seed, replicate_id, stream_id]); streams 0 initial, 1 noise, 2 loss, 3 flips. Potential draws at every slot/component are independent of chosen actions. For a fixed N, replicate streams are invariant to batching, order and horizon extension. Same tape is reusable across policies. No policy sees unselected observations or future draws. Master seed 20261202, distinct from v14. The smoke/unit tests use separate seeds.

## Local implementation files

- simulation/revision/core.py — matched engine and RR/AGE/BAND/GREEDY.
- tests/test_revision_core.py — ten unit tests covering endpoints, stable score, update/prediction, boundary and fallback, censoring including initial/horizon hits, draw invariance, exact-report age control, conflicting/agreeing reports, independent scalar replay and one-slot drift/MI inequalities, A05 noise/evolution controls.
- configs/revision/E00.json — original dimensions, threshold derived from archived settings, new independent seed, batch size and screening criterion.
- scripts/run_E00.py — imports the tracked original simulation in memory, verifies baseline files against tag, compares regenerated original summary numerically to archived CSV, runs new BAND at identical parameters, writes baseline_comparison.csv, trials.csv, mean_trajectories.csv and manifest.json. Does not execute the original main or regenerate its figures.

## Container verification (Python 3.13.5, NumPy 2.3.5)

Ten tests passed. Scalar replay covers all four policies on the same deterministic tapes. Exact observation AGE/GREEDY selected sets agree on the tested dynamic fixture, and the entropy histories agree. Exact one-slot enumeration checks both the entropy-MI identity and A04 gap. The A05 independent single-report and evolution controls agree with the core; dependent, shared-error and selective-loss engine checks remain E04 tasks. The original A05 script remains a separate reference.

The new engine was run for 5000 trials at each loss level, 50 slots, seed 20261202, with 200-trial batches (configured runner uses 100, verified batch-invariant). All 15000 runs reached the original threshold. The table compares new engine results with the archived values reproduced by the author in Step 00, not a fresh execution of the old source in this container.

| rho | archived mean tau | new mean tau | new tau sample SD | archived decrement | new decrement | new decrement sample SD | censored |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 13.3126 | 13.3018 | 0.762649 | 3.816403 | 3.819125 | 0.212066 | 0 |
| .2 | 16.5402 | 16.5562 | 1.165467 | 3.033214 | 3.032292 | 0.206350 | 0 |
| .5 | 26.1984 | 26.2404 | 2.242769 | 1.902418 | 1.899846 | 0.161186 | 0 |

The original module was inspected via web, but downloading the raw file to the container failed; the full runner has been syntax-checked but not executed end-to-end here. The local author run is required. The screen uses absolute standardized differences <=4 for both hitting-time mean and original per-trial decrement, using independent sample standard errors from both sets of runs; all runs must hit and the regenerated original summary must exactly match archived numeric values. This diagnostic cutoff was set before the new baseline runs; it is not a formal equivalence test, confidence guarantee or proof. If a screen fails, retain all outputs and investigate rather than changing the cutoff. The previous exact archived CSV comparison remains valid.

## Local gate procedure

1. Commit new code/config/docs after unit tests pass; keep original baseline files unchanged.
2. Run scripts/run_E00.py from the repository root with the activated environment. It records code/config/reference hashes, actual environment, Git state, seeds and output hashes. A clean committed code state is preferred. Inspect baseline_comparison.csv and manifest.json, retain evidence even on screen failure.
3. Rerun A03/A04/A05 reference scripts as independent checks if desired; Step 00 and earlier commits already reproduced them. E04-specific reference integration remains pending. No E01 comparative run until baseline integration and output inspection pass.
4. Commit verified E00 outputs separately (do not overwrite baseline outputs). Update private ledger with actual local results and commit IDs. No manuscript edits or reviewer closure at this step.

## Remaining limits

The new framework is not a deployed network simulator or calibration experiment. It has not yet implemented paired bootstrap, all multiple targets per trajectory, the full experiment runners or the dependent-state oracle; those belong to E01–E04. A successful E00 gate is a computational verification check, not operational validation, proof review or novelty evidence. The close prior-art and calibration issues remain open.
