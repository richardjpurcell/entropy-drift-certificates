# E03 — Primary results and dynamic-model validity

Date: 2026-12-02. Source: author primary E03 outputs (code commit `3e739b79bb38df331ae828d937f41e8accfcc92d`); E02 output commit `1ff7493`. The author reported 22 tests passed and all 14 condition/horizon combinations completed with zero bound alarms. The review ZIP contains all six CSV files and the manifest, excluding compressed per-trial data. Independently checked all six CSV SHA-256 hashes and row counts against the manifest and all eight input-source hashes against previously supplied source files. The trial archive hash and underlying trial-level statistics cannot be independently checked from the review ZIP; local E04 gate verifies the complete recorded chain including the trial archive. The reported E03 primary run is from a clean source commit, 1,000 replicates, seed 20261202. All 32 E01 overlaps and 12 long-prefix controls pass with zero difference. 44 analytical rows, 204 summaries, 636 paired contrasts, 21,660 mean trajectory rows; manifest records 204,000 trial-target rows and 60,000 policy runs. No new independent replication of earlier overlapping scenarios is claimed.

## Dynamic certificate (C3)

At D=20 slots, 13/44 configuration-target cells certified, 26 inconclusive, 2 capacity-infeasible, 3 floor-unreachable (q=.15, targets 20/40/60). All 13 certified matched GREEDY settings at T=200 have all trials reach target. Zero alarms is not proof. Upper bound is policy-specific; the status column for other policies is not a certificate for those policies. No certificate for misspecified static filter. At N=100, eps=.1, rho=.2, m=10, target 60:

| q | U (slots) | restricted mean T=200 | reached / 1000 | status |
|---:|---:|---:|---:|---|
| 0 | 17.081457 | 9.917 | 1000 | certified |
| .0005 | 18.407049 | 10.059 | 1000 | certified |
| .001 | 19.748853 | 10.179 | 1000 | certified |
| .002 | 22.990665 | 10.421 | 1000 | inconclusive |
| .003 | 27.646994 | 10.683 | 1000 | inconclusive |
| .005 | 53.928693 | 11.272 | 1000 | inconclusive |
| .01 | unavailable | 14.012 | 1000 | inconclusive |
| .02 | unavailable | 197.806 | 27 | inconclusive |
| .15 | unreachable | 200 | 0 | unreachable |

The interval .002–.01 contains observed means below D although no sufficient certification of D is available. These are finite-sample restricted estimates, not a proof that the unrestricted mean meets D. q=.02: at T=1000 the same replicates have 173 hits, restricted mean 913.567 slots; 827 remain censored. At T=200 the restricted mean is 197.806, 973 censored. Not independent follow-up replicates, not an estimate of unrestricted mean. q=.15 floor 60.98403 bits rules out target 60 on predicted states for t>=1 (H0=100). Extreme q synthetic control. At q=.003 and target 60, m=5,10,20 gives restricted mean 22.563,10.683,5.358 (all hit by 200), upper bound unavailable,27.646994,13.640253, respectively. Only m=20 certified at D=20. Supports useful decision discrimination without claiming minimum feasible budget. Conservative gap is substantial; do not hide successful but inconclusive cases.

## Incorrect static assumption (C5)

The shadow is the correct filter on the actual GREEDY-static actions and arrivals, not a separate matched-policy run. This isolates interpretation of the same acquired evidence. Target 60, horizon 200, n=100, m=10, eps=.1, rho=.2. All static-assuming manager runs report a first crossing (RMST 9.917 in each condition). The following are the correct shadow outcomes and the number of trials where shadow entropy remains above 60 at the apparent first crossing:

| Actual q | Shadow reached / 1000 | Shadow RMST | Apparent crossing with reference above target | Final manager H | Final reference H | Manager log loss | Reference log loss |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| .001 | 1000 | 10.179 | 262 | .278775 | 10.551857 | .683299 | .107945 |
| .003 | 1000 | 10.683 | 752 | .777042 | 30.940087 | 1.858967 | .302344 |
| .01 | 1000 | 14.152 | 1000 | 1.514640 | 70.635379 | 4.485805 | .711184 |
| .02 | 0 | 200 | 1000 | 1.813490 | 84.635924 | 5.606132 | .845772 |

H in bits, log loss in bits/component, rounded. At q=.02 all apparent crossings occur while the correct posterior is above the target, and no shadow run hits by 200. This is not mathematical impossibility; separate matched-policy GREEDY has 27/1000 hits under the same mechanism. Distinguish inference error (same-history comparison) and acquisition consequences (separate-policy comparison). At q=.003, 75.2% of trials have premature apparent crossing; all shadows eventually cross by 200. Crossing is not persistent maintenance. Apparent low entropy does not certify true uncertainty under mismatch, even when reports arrive. Ground-truth scores reinforce this conclusion. Model-predicted MI of static-assuming filter is not actual MI.

## Disposition

C3 supported conditionally in the synthetic independent symmetric Markov model, with broad inconclusive regions and severe dynamic limits explicitly reported. C5 supported for incorrect dynamics; E04 tests additional mechanisms. C1: no alarms or floor violations, no proof of general validity. C4 remains conditional; matched-reference and matched-policy comparisons must not be conflated. E03 does not resolve proof review, closest prior art, delayed/dependent general theory or real parameter calibration. Retain the original scope, no new theorem. No operational extrapolation from these rates. Full local checksum chain and compressed trial archive verification required before E04 primary execution. Record these results without reviewer correspondence in the repository.
