# E02 primary results and E01 paired-contrast addendum

Date: 2026-12-02

## Evidence and provenance

Author terminal transcript: E01 outputs committed at `4d1b958`; E02 implementation `8fac057535dff03bf0bc5e7b41872fc800859b90`, clean before primary run. All 18 tests passed. E02 manifest reports 1,000 replicates, seed 20261202, 600 analytical configurations, 3,000 requirement cells, 183 simulation summary rows, 183,000 trial-target rows, 666 paired contrasts and zero bound alarms. All 16 E01 overlap checks have zero numerical difference. Results below transcribed from author terminal output; full CSV files remain in repository and must be consulted for final figures and claims. E02 output commit pending at time of writing.

## C2: requirement-discrimination result

| Method | Certified | Inconclusive | Infeasible |
|---|---:|---:|---:|
| Submitted-style band | 354 | 1882 | 764 |
| Overshoot band | 645 | 1591 | 764 |
| Optimized band | 1022 | 1214 | 764 |
| Constant GREEDY | 1209 | 1027 | 764 |
| Variable GREEDY | 1561 | 675 | 764 |

No ambiguous classifications, no lost certifications. Relative to the submitted-style, overshoot, optimized and constant GREEDY comparators, the variable GREEDY certificate resolves 1207/1882, 916/1591, 539/1214 and 352/1027 formerly inconclusive requirements respectively. The last comparison holds the acquisition policy fixed (34.27% of formerly inconclusive, 11.73 percentage points across the grid). This isolates the analytical refinement. Grid fractions are not deployment prevalence. Numerical quadrature is a 4096-left-rectangle approximation in floating point, not interval certified. No proof or novelty claim follows solely from computation.

## C4: E01 paired comparisons

GREEDY-minus-AGE restricted mean differences (slots), 95% paired percentile bootstrap intervals, selected predeclared conditions (rho=.2 throughout):

| Condition | Target | Difference | Interval |
|---|---:|---:|---|
| Static eps=.1 | 60 | 0 | [0,0] |
| Static eps=.1 | 40 | -.713 | [-.780,-.645] |
| Static eps=.1 | 20 | -5.001 | [-5.170025,-4.8279] |
| Static eps=.2 | 60 | -.918 | [-1.029,-.803] |
| Static eps=.2 | 40 | -6.235 | [-6.465,-6.015975] |
| Static eps=.2 | 20 | -18.717 | [-19.166025,-18.263975] |
| Dynamic q=.003 eps=.1 | 60 | 0 | [0,0] |
| Dynamic q=.003 eps=.1 | 40 | -2.709 | [-2.889025,-2.523975] |
| Dynamic q=.003 eps=.1 | 20 | -130.870 | [-132.4801,-129.2589] |

Dynamic final log-loss difference at T=200: -.0897975347752703 bits/component, interval [-.09420474021440921,-.08511696072621476]. Descriptive intervals without multiplicity adjustment. At target 20, dynamic restricted-time contrast is not an unrestricted expected-time contrast; inspect hit fractions and censoring. At target 60, equal empirical means and degenerate bootstrap do not establish universal equivalence. Age remains a strong comparator. More demanding targets under these tested conditions reveal differences that the primary 60-bit endpoint does not.

## E02 prior and band sensitivity

| Prior | Target (approx. bits) | RR | AGE | BAND | GREEDY |
|---|---:|---:|---:|---:|---:|
| Uniform | 60 | 9.974 | 9.917 | 13.772 | 9.917 |
| Alternating | 44.07 | 10.733 | 10.483 | 11.561 | 8.368 |
| Sparse | 17.18 | 13.671 | 13.299 | 200 (all censored) | 9.342 |

Restricted means at m=10, eps=.1, rho=.2. Each target is 60% of its prior entropy, so absolute targets differ. All primary rows reached target in all runs except sparse BAND. Within-regime GREEDY/AGE contrasts are descriptive until paired intervals are inspected. The sparse BAND result is a limitation of the specified policy and fallback, not impossibility for all band policies. At uniform m=10, eta=.01 gives RMST 18.673 and final log loss .01281; eta=.05 and .1 give 13.772 and .08719; eta=.2,.3,.4 give 9.917 and .42067. Early target acquisition and continuing estimation quality can disagree. No universal tuning recommendation; inspect other targets and intervals.

## Disposition

C2 supported on the declared synthetic grid, subject to independent proof and prior-art review; C4 conditional, not universal and not an algorithm-novelty claim. C1 has no bound alarms but is not empirically proved. Continue E03 and E04. Calibration, full closest-prior-art review and interpretation against operational requirements remain separate tasks.
