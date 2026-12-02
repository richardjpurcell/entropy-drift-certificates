# E05 — Primary configuration-assessment results

Date: 2026-12-02. Primary implementation: `a9b5359b14776848cffc731dc9cead018abe6e5b`. Study configuration and evidence-reuse rules are in `E05_configuration_assessment.md`. This document closes the planned synthetic experiment execution, not the complete contribution or operational-validity gate.

## Integrity and provenance

The review archive supplied six CSV files and the E05 manifest. All six SHA-256 hashes and row counts match the manifest: analytical grid 80, configuration decisions 16, paired contrasts 240, reuse controls 44, source inventory 40, summary 160. All ten input-source SHA-256 hashes match the delivered implementation files. The E03/E04 manifest links match the respective previously supplied review archives. E01/E02 links are recorded by the local runner; the raw earlier manifests were not supplied for independent byte-level comparison here. The manifest records clean primary execution, 1000 replicates per arm, seed 20261202, zero bound alarms. The 160000-row compressed trial file was not supplied, so its SHA-256 and the trial-derived statistics cannot be independently recomputed here.

The source inventory identifies one E01, five E02, five E03 and 29 new E05 physical configurations. The 44 reuse controls (four E01, 20 E02, 20 E03) report zero maximum absolute discrepancy in the checked summary metrics. There are 58000 new policy runs and 22000 reused policy runs; reused records are not independent replications. Common random streams also induce dependence across configurations. All 160 summary bound-alarm flags are false. The preceding author terminal record confirms 34/34 unit tests passed; the exact E04 output commit ID was not supplied.

## Fixed expected-duration requirement

N=100, initial uniform product prior, reporting error .1, D=20 slots, independent loss, known symmetric independent transitions. At the 60-bit target the minimum tested certified budget is:

| q | rho=.005 | rho=.2 |
|---|---:|---:|
| 0 | 10 | 10 |
| .001 | 10 | 10 |
| .003 | 10 | 20 |
| .01 | 20 | 30 |

These are sufficient choices among the tested budgets, not proven minimum feasible budgets. The slot length of 15 seconds and corresponding five-minute expected duration are illustrative, not a real-network SLA. The certificate does not establish a deadline probability, per-component correctness, or cost optimality.

| Target (bits) | Certified | Inconclusive | Infeasible | Inconclusive with all 1000 GREEDY trials hitting by T=200 and observed RMST <20 |
|---|---:|---:|---:|---:|
| 60 | 20 | 12 | 8 | 8 |
| 20 | 0 | 24 | 16 | 12 |

No floor-unreachable cases in E05. All 20 certified cells reached the 60-bit target by slot 20 in all 1000 matched GREEDY replicates; their largest observed mean was 10.179 slots. This finite-sample result is not an analytical deadline guarantee. No infeasible cell had an observed restricted mean <=20 or any hit by D=20. Infeasible refers to the expected-duration requirement, not to eventual target attainment. No bound alarms is a numerical consistency screen, not a proof.

At q=.003, m=10, rho=.005: upper 19.702671, mean 9.000, certified; rho=.2: upper 27.646994, mean 10.683, inconclusive. At rho=.2, increasing m to 20 gives upper 13.640253, mean 5.358, certified. All these runs hit by D. Example shows a model-based design assessment while retaining the distinction between insufficient certificate and insufficient performance.

At H*=20, no tested configuration is certified. Examples of conservatism: (m,rho,q)=(30,.005,0), upper 21.208349 vs mean 7.467; (20,.005,0), upper 31.812523 vs mean 10.890; (20,.2,0), upper 39.566826 vs mean 13.434; (20,.2,.003), no finite upper vs mean 16.735. All these trials hit by T=200; the last has .982 hit fraction by D. These are empirical observations, not established unrestricted expected hitting-time guarantees. At m=5,rho=.2,q=0,H*=60, observed mean 19.389 but hit by D=.875; illustrates why a mean criterion and a deadline criterion are different. All reported grid proportions are conditional on the synthetic design, not estimates of deployment prevalence.

## Policy contrast (supporting evidence)

For H*=60, 5/40 GREEDY-minus-AGE restricted-time percentile intervals lie strictly below zero; for H*=20, 25/40 do. None lie strictly above zero. All intervals are descriptive and unadjusted, configurations are dependent, and some evidence is reused. At H*=20 the largest restricted-mean difference is -158.818 slots [-160.4381,-157.14595] for m=10,rho=.005,q=.003; do not interpret as an unrestricted expected-time difference. The more demanding target again reveals conditional acquisition differences, but the policy is established InfoMax, not the paper's novelty.

## Scope and gate disposition

E00-E05 execution and aggregate review complete, subject to committing E05 outputs. C2 is supported within the fixed analytical grid: E02 resolves 352/1027 previously inconclusive cells with variable vs constant drift under the same GREEDY policy. C3 conditional: E03 and E05 show useful dynamic regions, conservative/inconclusive regions and prediction-floor limits. C4 conditional: E01/E02/E05 demonstrate target- and prior-dependent advantages; no universal superiority or global optimality. C5 conditional: E03/E04 exact reference comparisons show model validity matters; no certificate under unmodeled dependence or error. C1 mathematical validity remains subject to independent theorem-level review; simulation cannot prove it.

Stop broad synthetic experiment generation. Complete the bounded calibration disposition, theorem-level closest-work comparison, independent proof review, and final claim/evidence ledger before reconstructing the manuscript. No reviewer closure, operational calibration, novelty clearance, or manuscript change is established by this document.
