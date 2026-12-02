# A02 — Closest-prior-art and contribution audit

Date: 2026-12-02
Baseline: c449a2c; reproduction: 1fda662; mathematical audit: a1ef117.
Status: preliminary literature screening and research decision, not a comprehensive review or established novelty claim.

## Purpose

Determine which claims survive comparison with established network diagnosis, uncertainty-based scheduling, sequential testing and drift analysis. The candidate contribution must be useful to network management, not merely a renamed composition of standard identities. No manuscript changes or new experiments are reported here.

## Search scope and evidence level

Targeted searches combined active probing, network fault diagnosis, noisy probes, posterior entropy, uncertainty-of-information scheduling, unreliable links, sequential hypothesis testing, adaptive submodular cover, additive drift/overshoot and telemetry loss. Publisher/author/repository abstracts and metadata were screened; the accessible IJCAI text and SNMP article text were also consulted. Full proofs and comprehensive citation chaining have not yet been audited. Absence of an equivalent result in this screening is not evidence of novelty. The following URLs are stable reading leads; verify bibliographic details before adding citations to the manuscript.

## Closest work and consequences

| Source | Established overlap | Consequence for our claims | Evidence |
|---|---|---|---|
| Rish et al., Real-time problem determination in distributed systems using active probing, NOMS 2004 | Active information-based probe selection, belief updating, faster localization | Do not claim adaptive diagnostic acquisition or finite diagnosis as new | https://research.ibm.com/publications/real-time-problem-determination-in-distributed-systems-using-active-probing (also https://ijcai.org/proceedings/2003/189 for 2003 precursor) |
| Rish et al., Adaptive diagnosis in distributed systems, IEEE Transactions on Neural Networks, 2005 | Information-based probing, noisy tests, dynamics via DBNs, real-system comparisons | Closest network diagnosis threat; read full technical results before claiming a different guarantee | https://pubmed.ncbi.nlm.nih.gov/16252819/ |
| Efficient Active Probing for Fault Diagnosis in Large Scale and Noisy Networks, INFOCOM 2010 | Conditional-independence structure and efficient informative probe selection | Independence and tractable acquisition alone are not novel | https://ieeexplore.ieee.org/abstract/document/5462041 |
| Chen, Liew and Shao, Uncertainty-of-Information Scheduling, IEEE TIT 2022 | Entropy of binary Markov beliefs, budgeted updating, long-run policy optimization | Posterior entropy, budgeted updating and dynamic states are established; distinguish finite-target assurance from average-cost scheduling | https://doi.org/10.1109/TIT.2022.3177891 |
| Chen and Liew, An Index Policy for Minimizing the Uncertainty-of-Information of Markov Sources, IEEE TIT 2024 | Finite-state sources and entropy scheduling | Do not claim multi-state extension or dynamic entropy as new | https://research.cuhk.edu.hk/en/publications/an-index-policy-for-minimizing-the-uncertainty-of-information-of--2/ |
| Naghshvar and Javidi, Active sequential hypothesis testing, Annals of Statistics 2013 | Adaptive actions, stopping, time/error trade-offs, performance bounds | Finite-time guarantees for noisy diagnosis are not a new problem; compare objectives and assumptions, not just application domains | https://arxiv.org/abs/1203.4626 |
| Golovin, Krause and Ray, Near-Optimal Bayesian Active Learning with Noisy Observations, NeurIPS 2010 | Adaptive noisy tests with expected-cost competitiveness guarantees | Do not claim first noisy acquisition guarantee; compare the target, information structure, and bound | https://proceedings.neurips.cc/paper_files/paper/2010/hash/1e6e0a04d20f50967c64dac2d639a577-Abstract.html |
| Kötzing and Krejca, First-hitting times under drift, TCS 2019; Kötzing et al., Multiplicative Up-Drift, Algorithmica | Additive drift and overshoot refinements | Cite standard drift tools; A01 refinement is an application, not new probability theory | https://www.sciencedirect.com/science/article/pii/S0304397519305109 ; https://doi.org/10.1007/s00453-020-00775-7 |
| Tang, Al-Shaer and Boutaba, Efficient fault diagnosis using incremental alarm correlation and active investigation for internet and overlay networks, TNSM 2008 | Integrating passive alarms and active investigation | Relevant journal precedent; alert-driven comparator requires a common alert-information model | https://pure.kfupm.edu.sa/en/publications/efficient-fault-diagnosis-using-incremental-alarm-correlation-and/ |
| Troubleshooting Data Plane With Rule Verification in Software-Defined Networks, TNSM 2018 | Out-of-band per-hop probing for rule verification | Supports a concrete candidate diagnostic episode; not evidence that our stochastic assumptions hold | https://doi.org/10.1109/TNSM.2017.2763187 |
| Tan et al., A Packet Loss Monitoring System for In-Band Network Telemetry, TNSM 2021 | Packet-loss detection, localization, diagnosis and recovery | Relevant telemetry literature; inspect full methods to determine whether their losses are our report erasures or monitored-state phenomena | https://doi.org/10.1109/TNSM.2021.3125012 |
| ConfExp: Root-Cause Analysis of Service Misconfigurations in Enterprise Systems, 2025 | Service misconfiguration diagnosis and review of active probing | Modern operational context and citation-chain lead | https://doi.org/10.1007/s10922-024-09886-w |

## Operational motivation: distinct from novelty

- RFC 9232 (https://www.rfc-editor.org/rfc/rfc9232.html): establishes telemetry's role in network operations and multiple collection mechanisms, not prevalence of a posterior-entropy assurance failure.
- RFC 9940 (https://datatracker.ietf.org/doc/rfc9940/): use established network fault/problem-management vocabulary; do not conflate telemetry collection, monitoring and diagnosis.
- Roughan, A Case Study of the Accuracy of SNMP Measurements, 2010 (https://doi.org/10.1155/2010/812979): Abilene link-load measurement artifacts and missing polls. Evidence that measurement delivery/recording can undermine inference, not a calibration of binary report error or independent erasure probabilities.
- Gupchup et al., Trustworthy Experimentation Under Telemetry Loss, CIKM 2018 (https://www.microsoft.com/en-us/research/publication/trustworthy-experimentation-under-telemetry-loss/): loss can bias conclusions in online experimentation, an adjacent rather than identical application. Already cited in v14. Do not infer network-wide frequency or claim the same diagnosis problem.

No source screened so far establishes a representative joint distribution of per-slot loss, binary classification error, state-change rate or independence for the proposed diagnostic episode. A claim of practical calibration remains open.

## Disposition of v14 claims

- Standard foundations: posterior-entropy/MI identity, product Bayesian updating, BSC/erasure MI, additive drift, information-gain selection.
- Retain as model-specific derivations: entropy-band eligibility threshold, uniform delivered-information floor and their composition, assumption-explicit counterexample for selective loss. The current novelty of these derivations has not been established.
- Band selection is sufficient to achieve a bound, not an optimal policy. Greedy expected MI is a strong comparator and in the homogeneous independent model achieves at least the same one-step floor when the band guarantee holds.
- A finite diagnostic episode is operational framing, not novelty. Dynamic-state extension is relevant but does not independently establish novelty.

## Candidate technical direction for A03

Evaluate an independently chosen diagnostic requirement: entropy target Hstar, horizon D in slots, and (if needed) allowable failure probability alpha. Given the model, initial posterior, budget and channel assumptions, derive a sufficient certificate for meeting this requirement. Compare different designs at identical Hstar and D. Distinguish certified, not certified (inconclusive) and provably infeasible only if a separate necessary condition is violated.

A simple starting point: for H0>Hstar>=h_dagger, the A01 overshoot bound gives U=(H0-max(0,Hstar-m))/delta_eff. If U<=D, the expected-time requirement is certified. If U>D, no conclusion about feasibility follows. Markov's inequality gives P(tau>D)<=min(1,U/(D+1)) for integer D>=0 and integer hitting time; this is sufficient but can be extremely loose. Do not confuse first crossing with continuing low entropy or with diagnostic correctness.

Candidate necessary bound under the original static no-delay model: each slot provides at most m(1-rho)(1-h(epsilon)) bits of conditional expected information. For fixed H0>Hstar, any causal policy with finite mean hitting time must satisfy E[tau]>=(H0-Hstar)/[m(1-rho)(1-h(epsilon))]. This follows by summing the conditional expected reduction before stopping; bounded entropy and finite mean permit the limiting argument. If this lower bound exceeds D, an expected-time requirement is impossible within the model. If it does not, feasibility is not established. Both bounds are standard techniques applied to this model; proof audit and tests required.

Potential strengthening: optimize the sufficient bound over eta at fixed operational target, budget and impairment conditions; allow k<=m guaranteed eligible components instead of requiring all m. This could reduce avoidable non-certification. Investigate before claiming usefulness. Also compare with a direct posterior-dependent expected-information calculation and a stronger global lower bound, not only the original loose certificate.

## Claim-discrimination gates

| Candidate claim | Required test / comparator | Falsifier or limitation |
|---|---|---|
| Certificate adds actionable design information | Fixed target/deadline; compare analytic sufficient/necessary bounds and empirical crossing times, with direct MI and simple loss-only metrics | Certificate is vacuous throughout relevant parameter range, or a trivial alternative provides equivalent guidance |
| Certificate supports monitoring beyond static case | Independently evolving binary state; bound evolution term and compare with exact prediction entropy change | Net bound nonpositive in relevant conditions; no guarantee of long-run accuracy |
| Aggregate loss is insufficient | Matched aggregate loss under independent/selective loss, compare true MI and correctly specified vs misspecified posteriors | Does not imply selective loss is always harmful; cannot infer channel law from aggregate loss |
| Policy is a practical achievability construction | Equal-budget round-robin, age-based and greedy MI; fixed targets and identical estimators | No superiority claim if greedy MI or standard polling performs better |

## Next actions and limits

1. A03: derive and test an explicit fixed-target design-feasibility bracket and optimize the certificate where justified.
2. Complete full-paper examination of Rish 2005, Chen/Liew 2022/2024, noisy active learning and sequential testing; compare exact objectives, guarantees and channel assumptions. Check newer citing papers, including TNSM literature. Record equivalences even if they undermine our contribution.
3. Identify one defensible diagnostic scenario and distinguish calibration evidence from hypothetical parameters. Do not infer BSC classification error from packet BER or generic packet-loss rates.
4. Continue A04 and A05 only within scope and with evidence. No reviewer item closed; no claims of novelty or operational validation established. Public research documentation should omit private reviewer quotations and identifiers.
