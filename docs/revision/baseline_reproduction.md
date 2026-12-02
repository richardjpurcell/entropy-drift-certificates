# Baseline Reproduction

## Purpose

Preserve and verify the original experimental foundation
before extending the analytical model and evaluation framework.

## Baseline

- Reproduction date: 2026-12-02
- Baseline commit: c449a2c
- Baseline tag: tnsm-v14-baseline
- Development branch: tnsm-round01-revision
- Manuscript version: 14

## Environment

- Conda environment: entropy-drift-certificates
- Python: 3.11.15
- NumPy: 2.4.6
- Matplotlib: 3.11.1
- Platform: macOS

## Reproduction procedure

The baseline commit was exported using git archive into
an isolated temporary directory.

The original simulation was executed without modification:

    python simulation/simulate_entropy_band.py

The regenerated numerical summary was compared against
the archived reference:

    diff -u \
      results/entropy_band_simulation_summary.csv \
      simulation/entropy_band_simulation_summary.csv

The comparison produced no differences.

## Experimental configuration

- - - - - - - - - - - - - - - - - - - - - - - - - - : m- - - - - - - - - - - ram- - - - - = 0.1
- BSC crossover probability: epsilon = 0.1
- Loss probabilities: rho = 0.0, 0.2, 0.5
- Independent runs per loss condition: 5000
- Static binary managed state
- Un- Un- Un- Un- Un- Un- Undep- Un- Un- Un- Un- Un- Un- Undep-- No reporting delay

## Reproduced results

| rho | Certified gap | Hitting-time bound | Mean hitting time | p05 | p95 | Mean decrement |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---08145214 | 47.3750767|---:|---:|---:|---:|---| 3.8164025720 |
| 0.2 | 1.6886516171 | 59.2188459636 | 16.5402 | 15 | 18 | 3.0332143633 |
| | | | | | | | | | | | | | | | | | | | | | | | | | | | | |1.9024184585 |

Entropy quantities are expressed inEntropy quantities are expressed inEntropy quantitieting times in slots.

## Verification outcome

PASS:

- Original simulation executed successfu- Original simulation executed successfu- Originalactly.
- Numerical results agree with the submitted manuscript.
- Simulation- Simulation- Simulation- Simulation- Simulation- Simulation- Simulation- Simulation- Simulat Scope of verification

This reproduction establishes numerical reproducibility
of the original simulation in the tested environment.

It does not independently establish mathematical
correctness, operational validity, comparative performance,
or applicability outside the original model assumptions.

The regenerated figure was not independently compared
against against against against against against against against against against against against against against againveagainst against against against against against against against againstomated tests and traceable outputs.

Require the extended framework to recoverRequire the extended framework to recoverRequire the extended framework to recoverRequire the extended fraomparative evaluation and operational validation.
