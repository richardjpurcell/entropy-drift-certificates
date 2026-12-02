# E01 primary results: initial interpretation

Date: 2026-12-02

Author execution of commit `16868d8` on a clean branch followed E00 results commit `84e6ca9`. The supplied console log reports 14 passing tests, 12 completed conditions, no bound alarms, and a passing exact-report AGE/GREEDY control (1000 replicates, 200 slots). The manifest reports 240 summary rows, 240000 trial-target rows, 504 paired contrasts and 9648 trajectory rows. These are author-run results; the present interpretation uses the printed primary-target means and manifest, not an independent reread of all trial data. E02 validates the E01 files against their hashes before its primary execution.

## Primary 60-bit endpoint

All 1000 runs per policy in every reported condition reached the target within T=200. Mean restricted times (slots):

| Condition | RR | AGE | BAND | GREEDY |
|---|---:|---:|---:|---:|
| static-e000-r020 | 5.433 | 5.395 | 5.395 | 5.395 |
| static-e001-r020 | 5.960 | 5.971 | 5.971 | 5.971 |
| static-e005-r020 | 7.572 | 7.555 | 7.555 | 7.555 |
| static-e010-r020 | 9.974 | 9.917 | 13.772 | 9.917 |
| static-e020-r020 | 21.811 | 21.523 | 22.190 | 20.605 |
| static-e010-r000 | 8.000 | 8.000 | 11.126 | 8.000 |
| static-e010-r0005 | 8.000 | 8.000 | 11.139 | 8.000 |
| static-e010-r001 | 8.003 | 8.002 | 11.165 | 8.002 |
| static-e010-r005 | 8.345 | 8.363 | 11.608 | 8.363 |
| static-e010-r050 | 17.771 | 15.534 | 21.736 | 15.534 |
| dynamic-e000-r020 | 5.954 | 5.965 | 5.965 | 5.965 |
| dynamic-e010-r020 | 11.046 | 10.683 | 15.729 | 10.683 |

GREEDY and AGE have identical printed means in 11/12 conditions, not necessarily identical trial outcomes. Do not claim universal GREEDY superiority or statistical equivalence. Exact-report dynamic control separately establishes same sets and entropy on its fixture. Baseline GREEDY mean is 28.0% shorter than BAND. At eps=eta=.1, a first successful report from a uniform prior places the component on an inclusive band endpoint, so it remains eligible; lowest-index tie breaking can favor already-observed components over unknown ones. This is a mechanistic explanation to verify with traces, not proof that all band policies underperform. At the noisy dynamic baseline q=.003, AGE and GREEDY have the same printed first-passage mean but final log loss at T=200 is .29721 vs .20742 bits/component (30.2% descriptive reduction). Do not conflate fixed-horizon scores with scores at target crossing. Need inspect paired intervals and secondary targets before final interpretation. No operational calibration or independent proof of theoretical bounds is supplied by E01.

C4 has conditional support, with substantive negative evidence for a broad first-passage advantage. C2 remains the primary claim and is addressed by E02. E01 does not establish novel policy design. Preserve the negative results in the paper.
