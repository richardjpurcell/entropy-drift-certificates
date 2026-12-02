# S04 — Dynamic uncertainty-of-information comparison

Date: 2026-12-02. Revision branch: `tnsm-round01-revision`, `c47a48c` pushed. Builds on A03, A04, E01–E05 and S04_ICML_theorem_comparison.md. Disposition: continue with narrower fixed-target configuration-assessment claim. Not a literature-wide novelty clearance.

## 1. Sources and inspection scope

1. W. Wang and L. Ying, *Learning Parallel Markov Chains over Unreliable Wireless Channels*, CISS 2020, pp. 1–6, DOI 10.1109/CISS48834.2020.1570614323. [Accessible paper](https://www.ele.uri.edu/faculty/binli/papers/Lei_MDPCISS2020.pdf). Inspected introduction, Section II equations (1)–(2) and Section III Bellman/indexability formulation; visually checked PDF pages 1–2.
2. G. Chen, S. C. Liew and Y. Shao, *Uncertainty-of-Information Scheduling: A Restless Multiarmed Bandit Framework*, IEEE TIT 68(9), 6151–6173, 2022, DOI 10.1109/TIT.2022.3177891. [arXiv v2](https://arxiv.org/pdf/2102.06384). Inspected Section II (model and timing), Section V Definition 5, Section VII Corollary 2 and Theorem 2, Section VIII benchmarks; visually checked PDF pages 3 and 16. Bibliographic metadata checked against [HKU record](https://hub.hku.hk/handle/10722/363458).
3. G. Chen and S. C. Liew, *An Index Policy for Minimizing the Uncertainty-of-Information of Markov Sources*, IEEE TIT 70(1), 698–721, 2024, DOI 10.1109/TIT.2023.3315459. [arXiv v2](https://arxiv.org/pdf/2212.02752), April 2023 draft. Inspected Section II equations (1)–(7), gain-index discussion, asymptotic-optimality scope and simulation comparisons. Visually checked PDF pages 9–10; [publication metadata](https://research.cuhk.edu.hk/en/publications/an-index-policy-for-minimizing-the-uncertainty-of-information-of--2/). The two Chen papers were inspected in preprint versions, not publisher versions; check final equation numbering before submission.

## 2. Established overlap and distinctions

| Dimension | Wang and Ying 2020 | Chen et al. 2022 | Chen and Liew 2024 | A04 |
|---|---|---|---|---|
| Source state | Symmetric binary, heterogeneous flip rates | Independent binary, asymmetric/heterogeneous allowed | Finite-state Markov, heterogeneous allowed | Independent binary, homogeneous symmetric |
| Budget | At most K per slot | m per slot | m per slot | At most m; sufficient policy uses m |
| Successful report | Exact current state | Exact current state | Exact current state | BSC-corrupted state |
| Loss | Unreliable, including multi-state channels | Reliable | Source-specific delivery success | Fresh independent erasures |
| Belief timing | After receipt, current state | Predict next state | Predict next state | Predict next state |
| Objective | Discounted sum entropy | Long-run average sum entropy | Discounted or average sum entropy | Expected first crossing of fixed aggregate entropy target |
| Main result | Indexability and scheduling | Indexability, Whittle indices | Gain index and asymptotic optimality | Explicit necessary/sufficient duration bounds for named model/policy |

Wang and Ying already study the symmetric transition law, budget and unreliable communication; do not claim their combination as novel. Chen et al. already identify entropy as an information-quality measure and use an entropy-ranked myopic baseline. Chen and Liew already extend this setting to unreliable transmissions and more general sources. Neither the monitoring architecture nor the prediction operation nor the interpretation of entropy as freshness establishes novelty.

Chen et al. also use hitting time explicitly (Definition 5, PDF p. 9): the time for a single passively evolving belief to enter its sampling interval. This is a scheduling construction, not the expected first crossing of a fixed low aggregate entropy target under repeated acquisition. Do not claim that prior UoI literature lacks hitting-time analysis. Chen and Liew's discounted horizon interpretation (PDF p. 9) concerns a horizon independent of the monitor, unlike a belief-dependent stopping time.

## 3. Exact common-model reduction (internal algebra)

Use our pre-acquisition marginal p and q in (0, 1/2). Let F_q(p)=q+(1-2q)p. With exact reports (epsilon=0), a selected component that delivers its state has next prior q or 1-q; an unselected component or erased report has next prior F_q(p). This is the binary symmetric specialization of Chen and Liew (2024 preprint), eq. (3), with success probability r=1-rho. For rho=0 it agrees with Chen et al. (2022), Section II. Wang and Ying eq. (1) uses a current-state posterior convention; align update/prediction time before comparison. Therefore our filter and prediction floor N h(q) are elementary consequences of a known model, not independently novel discoveries.

After k transitions from the last successful exact report, uncertainty is h((1-(1-2q)^k)/2). For common q, this increases with age k; never-observed uniform priors have entropy 1. Consequently AGE and maximum marginal entropy select the same sets with compatible ties in the E01 positive control, including independent erasures. For heterogeneous q, age alone need not yield that ordering. With imperfect reports, last-observation age is generally insufficient to determine the belief. The E01 exact-report control recovers the established symmetric-source relation (Chen et al., Section VII, Corollary 2); it is not a novelty result. Their Whittle index is not generally identical to GREEDY.

For the exact-report overlap, the conditional expected next entropy can also be written as sum_i h(F_q(p_i)) minus r times sum_selected [h(F_q(p_i))-h(q)]. Thus immediate predicted-entropy minimization ranks the same components as marginal entropy for homogeneous q,r. This is an elementary derived comparison, not a theorem from their paper. Do not extrapolate that equivalence to BSC observations, heterogeneous channels, long-run optimality or first-passage optimality.

## 4. Why the objective changes the question

Long-run and discounted entropy objectives concern the whole trajectory. A04 concerns tau=inf{t>=0:H_t<=Hstar} and a requirement E[tau]<=D. Its associated per-slot cost before absorption is 1{sum_i h(p_i)>Hstar}, with termination on first hit; this is not a sum of independent marginal entropy costs. A policy or bound for average/discounted sum entropy does not automatically supply an expected first-passage upper bound or imply an optimal first-passage policy. Conversely A04 does not provide a long-run UoI guarantee, persistence below the target, or optimal policy. Index policies might be useful competitors, but no comparative superiority is asserted and no implementation is required to interpret the same-policy certificate comparison. An index-policy comparison becomes necessary if claiming scheduling superiority; do not make that claim.

## 5. A04 disposition

The exact matched BSC update plus symmetric prediction is a known Bayesian filtering construction. The expected information-versus-prediction decomposition is standard. The A04 chord inequality uses established Mrs. Gerber convexity, and stopped-potential reasoning is established drift analysis. The specific construction retained for review is the aggregate bound d_q(s)=(1-h(q))m(1-rho)g_epsilon(s/N)-h(q)(N-s), its positive region, and explicit target-specific sufficient expected-time bound U_q with bounded overshoot. No corresponding aggregate first-passage certificate was identified in the inspected sections of these three sources. This is a bounded source-specific finding, not proof of originality. The elementary prediction floor is a necessary obstruction, not the exact minimum reachable entropy. The sufficient positive-drift boundary is not a physical maximum tolerable transition rate. No statement about global optimality.

The E03/E05 evidence demonstrates use of this construction: q=.003, rho=.2, epsilon=.1, N=100, Hstar=60 and D=20; m=10 yields U_q=27.647 (inconclusive), m=20 gives 13.640 (certified). The m=10 observed mean is 10.683, so the bound is conservative. E02's strongest comparison remains 352 additional certifications over a constant-drift bound for the same GREEDY policy. These are synthetic grid results, not field prevalence. No new simulation required. Do not describe E05's minimum certified tested budget as an optimal or necessary budget.

## 6. Additional related-work checks and remaining scope

- [Krishnamurthy, How to Schedule Measurements of a Noisy Markov Chain in Decision Making?](https://doi.org/10.1109/TIT.2013.2253352), IEEE TIT 2013: publisher abstract concerns detecting a physical target state with sampling, false-alarm and delay costs. Adjacent sequential stopping literature; full theorem comparison outstanding.
- [A Framework for Characterizing the Value of Information in Hidden Markov Models](https://ieeexplore.ieee.org/document/9757236/): publisher abstract explicitly considers mutual information in a hidden-state/noisy-history model. Do not assert novelty of distinguishing report history from freshness or of noisy-state filtering. Full text not inspected in this step.
- TNSM venue screen (abstract/metadata only): [FINT](https://ieeexplore.ieee.org/document/10755181/), [AdapINT](https://ieeexplore.ieee.org/document/10601602/), [P4-Based Proactive Monitoring Scheme](https://ieeexplore.ieee.org/document/10623873/), and [Troubleshooting Data Plane With Rule Verification](https://ieeexplore.ieee.org/document/8068240/). These are candidate related-work anchors, not demonstrated closest mathematical comparators or verified calibration sources. Need examine full papers selectively before drawing substantive comparisons.
- Next: bounded active-diagnosis/sequential-testing and noisy-HMM review, then coauthor proof review and calibration disposition. Do not keep expanding experiments just to compensate for established mathematical overlap. No priority claim, no manuscript changes. Final related-work citations should be verified against publisher versions.

## 7. Provisional manuscript framing

Build on active binary testing and UoI scheduling rather than claim a new entropy-based monitoring paradigm. Focus on explicit assessment of a fixed aggregate uncertainty target and expected diagnostic duration under a named budgeted policy, using computable analytical bounds that include reporting errors, erasures and symmetric evolution. Distinguish establishment of a representation from continued maintenance; evaluate assumption violations as limitations rather than general guarantees. The manuscript must justify why aggregate uncertainty is relevant to the proposed management decision and not equate it with all-service correctness. Reviewers' operational parameter-grounding request remains outstanding.
