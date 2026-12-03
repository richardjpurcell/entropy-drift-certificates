# S06 — Operational grounding and requirement interpretation

Date: 2026-12-02. Reference branch commit: `e295e93`. Companion records: S02_operational_grounding.md, S03_evidence_gates.md, S05_mathematical_review_packet.md and E00–E05. Status: bounded operational evidence review and proposed management interpretation; no deployment calibration or field validation. This document refines S02; it does not change the frozen experimental configurations or results.

## 1. Management problem and concrete example

Consider a staged configuration rollout to a population of separately testable service instances (e.g., distributed DNS or application-service instances). A subset may have an incorrect effective configuration. After detecting a suspected problem, a manager can pause further changes in the affected staging/canary population where safe, and conduct a finite diagnostic episode before the next investigation or remediation decision. The goal is to assess whether a given monitoring capacity can reduce uncertainty about the instances' specified local conditions to a required quality within an acceptable *expected* duration. The method is not a rollout admission test, root-cause localization algorithm, incident-response policy or safety certification. Urgent rollback and safety actions must not be delayed to complete this episode.

For concreteness, consider a read-only reference criterion for each instance: whether its effective configuration implements a specified transaction or access-policy behavior. An independent configuration audit/reference test suite determines this criterion during calibration. A cheaper local synthetic transaction is an imperfect diagnostic proxy, for example because it tests only a subset of relevant cases or encounters transient execution errors. A local agent records its generated binary result; a management collector receives the result via a separate export channel. This is a proposed architecture, not a claim that a particular deployed product has the assumed independence or error rates.

| Model element | Proposed implementation/meaning |
|---|---|
| N, i | Population and index of separately identified service instances |
| X_t(i) | Reference criterion failure indicator (1 = fails); not the result of the cheap probe |
| Z_t(i) | Local diagnostic proxy outcome (1 = indicates failure); generated independently of its subsequent transport |
| A_t, m | Selected distinct instances; at most m initiated tests per slot, with comparable test cost |
| R_t(i) | Generated binary outcome received by the cutoff, or explicit erasure for a known initiated test |
| F_t | Previous selections, timestamped accepted reports, known missing outcomes, prior, model and policy randomness |
| p_t(i) | Conditional probability that the reference criterion fails |
| H_t | Sum of marginal entropies; equals joint entropy only under the matched product model |
| K, D | Independently chosen residual uncertainty and maximum expected diagnostic duration |
| epsilon | Conditional probability that the proxy outcome disagrees with reference state; BSC assumes equal rates in both states |
| rho | Probability of a generated report being unavailable at cutoff given a known initiated test; not raw data-plane packet loss |
| q | Probability that a reference state flips between epochs, identical in both directions under the model |

A delivered failure indication is a report, not an erasure. A missing result is not automatically a failed service. An unselected instance is not a lost report. A failed command dispatch or test that never generated a result is outside the core generated-report model unless its mechanism is explicitly modeled; record it separately rather than silently conditioning it away. The example assumes known initiation and local generation; a preloaded schedule or acknowledged local dispatch can help establish this but does not guarantee independence. Late results are ignored by design in the retained model; delayed assimilation, clock ambiguity and interventions are out of scope.

## 2. Evidence supporting the setting, not its assumed probability laws

- ConfExp: Root-Cause Analysis of Service Misconfigurations in Enterprise Systems, JNSM 33, article 27 (2025), DOI 10.1007/s10922-024-09886-w, https://link.springer.com/article/10.1007/s10922-024-09886-w, Sections 2 and 4. The formulation assumes persistent faults until addressed and separate management networks; the evaluation uses enterprise services in an emulator. This supports a finite configuration-fault diagnostic episode as an established problem setting, not a finding that all service conditions remain fixed for five minutes or that their priors are independent.
- Google SRE, Effective Troubleshooting, https://sre.google/sre-book/effective-troubleshooting/; Testing for Reliability, https://sre.google/sre-book/testing-reliability/; Canarying Releases, https://sre.google/workbook/canarying-releases/ (especially canary evaluation and risk discussion). Synthetic transactions, monitoring evidence, per-version analysis and pause/rollback in response to adverse results are established operational practices. Our proposed triage assessment is not their actual release criterion, nor a replacement for SLOs, canary comparisons or rollback decisions.
- Kubernetes probes, https://kubernetes.io/docs/concepts/workloads/pods/probes/; Deployments, https://kubernetes.io/docs/concepts/workloads/controllers/deployment/. Binary-style checks and configurable periods provide a familiar example. Default period 10 s; readiness/liveness may change routing or trigger restarts, so do not identify native controller behavior with the no-intervention model. Prometheus configuration and example (S02 OP06) provide timing context (60 s default scrape period; 15 s example), not a joint calibration.
- Roughan, A Case Study of the Accuracy of SNMP Measurements (2010), DOI 10.1155/2010/812979, https://onlinelibrary.wiley.com/doi/10.1155/2010/812979, Table 1 and Sections 4.1–4.2. Across 23,498 intervals per listed directed link, Table 1 reports 1–178 missing data points (either end); dividing by the number of intervals gives 0.00426%–0.75751% in the paper's denominator convention. Section 4.1 documents bursts and cross-interface missingness. These measured data motivate the 0.5% and nearby 1% sensitivity cases and dependence tests. They are *not* estimates of independent per-attempt application-report erasure, and continuous link-load measurement errors are not binary proxy error rates. The source disclaims universal representativeness. No contemporary prevalence claim.
- Gupchup et al., Trustworthy Experimentation Under Telemetry Loss (CIKM 2018), https://www.microsoft.com/en-us/research/publication/trustworthy-experimentation-under-telemetry-loss/. Production experimentation context: telemetry loss can distort inference, and determining its absolute rate is challenging. Not a study of the proposed diagnostic architecture; supports the general inference concern, not its frequency or an impairment parameter.
- SOFI dataset v2 (DOI 10.17632/tc6ysmh5j8.2) and associated Computer Networks paper (DOI 10.1016/j.comnet.2022.109233): 649 h of monitoring, induced faults and network-level labels; S02 records 5–20 min injected fault windows and nominal 3-min polling. These are designed episodes, not measured natural persistence or transition rates.

All web sources accessed 2026-12-02. The cited sources establish specific examples of monitoring and measurement limitations, not that existing monitoring methods generally fail or that the proposed method improves production outcomes. Use a concise selection of sources in the paper; verify full bibliographic details when reconstructing references.

## 3. Static episode and dynamic applicability

A static state is an unknown but persistent property, not a known state requiring no observation. Even a fixed configuration may yield noisy local evidence. Freeze changes and remediation during the modeled diagnostic interval only when safe; confirm that the *reference condition*, not merely the configuration file, is stable. A live latency or load threshold need not be stable. No universal defensible duration follows from the literature. The 15 s slot and D=20 illustrate five minutes of expected acquisition time, excluding any unmodeled setup or remediation time. For q>0 under independent symmetric evolution, probability of no change anywhere over a fixed 20-transition window is (1-q)^(100*20): 0.3678 at q=.0005, 0.1352 at .001, 0.0024565 at .003. These are model calculations, not observations or probabilities evaluated at the random stopping time. Small per-instance change rates do not justify a static whole-system model. Dynamic certificate uses pre-acquisition prediction entropy. Real asymmetric, correlated, nonstationary changes remain outside the guarantee.

The product posterior is a modeling assumption appropriate for a restricted idealized setting, not guaranteed by separated instances or management paths. Shared configuration releases, common dependencies, and shared transport can violate it. E04 demonstrates that dependence can either hide useful cross-component evidence or produce overconfidence; it is not uniformly detrimental. Continuous/multiple metrics and multistate services can inform a proxy but are not automatically independent binary states. The general conditional information identity survives, not the particular BSC/MGL drift floor or its certificate. The budget requires roughly comparable tests and no additional informative unmodeled alerts; fair baselines use the same attempted-test budget.

## 4. Choosing a requirement: interpret K independently of the policy

The operator specifies a diagnostic quality criterion and expected-duration budget before comparing monitoring configurations. Two elementary interpretations (not additional novelty) are available under the correctly specified posterior:

1. For marginal probability forecasts p_i, conditional expected average base-2 log loss is sum_i h(p_i)/N = H/N. Under the product model, this is also normalized joint posterior entropy. At the first finite target crossing, H <= K therefore implies conditional expected marginal log loss <= K/N. This is a statement about the correct model and the crossing epoch; it is not a guarantee on the realized log score or later states. For a misspecified estimator, expected log loss is true marginal entropy plus KL divergence per component, so represented entropy alone does not establish that quality.
2. With equal-weight binary classification decisions using the posterior mode for each component, conditional expected number of incorrect labels R=sum_i min(p_i,1-p_i). Binary entropy concavity gives h(p)>=2 min(p,1-p), hence R<=H/2. This uses marginal entropy; do not substitute joint entropy in a dependent model. Thus if an operator specifies a tolerable conditional expected error count B, K=2B is a conservative sufficient target (when in the theorem's nontrivial domain). It is not a necessary target and the operator must justify B independently. It provides no bound on false negatives separately, particular critical components, sustained correctness or the realized number of errors. Unequal costs or criticality require an explicit decision loss and a different validation/assessment; do not use this unweighted target to authorize production service acceptance.

| Illustrative target K (N=100) | Conditional expected marginal log loss at most (bits/component) | Conservative conditional expected number of wrong component labels at most |
|---:|---:|---:|
| 80 | 0.8 | 40 |
| 60 | 0.6 | 30 |
| 40 | 0.4 | 20 |
| 20 | 0.2 | 10 |
| 5 | 0.05 | 2.5 |

None of these thresholds has been elicited from an operator or validated as sufficient for a real management decision. K=60 is deliberately a coarse triage illustration, not adequate evidence to accept all 100 services. K=20 is a stricter example; K=5 appears in E02's synthetic grid. A uniform initial prior yields H0=100 and is a stress/ignorance starting point, not a claim that half of deployed services fail. E02 sparse and heterogeneous priors demonstrate sensitivity to this choice. Do not compare different absolute targets as if equivalent.

## 5. Configuration assessment from existing evidence

Set N=H0=100, epsilon=.1, rho=.2, K=60, D=20 slots. These are illustrative design inputs, not measured parameters. E05 analytical_grid.csv records the following values (rounded for exposition):

| q | m | L (slots) | U (slots) | Disposition |
|---:|---:|---:|---:|---|
| 0 | 5 | 18.832 | 29.784 | Inconclusive |
| 0 | 10 | 9.416 | 17.081 | Certified |
| .003 | 10 | 9.416 | 27.647 | Inconclusive |
| .003 | 20 | 4.708 | 13.640 | Certified |
| 0 | 5 | 37.664 | 107.787 | Infeasible for K=20 (stricter target) |
| 0 | 10 | 18.832 | 62.307 | Inconclusive for K=20 |

A decision workflow is: define reference condition, select quality and duration criteria, determine affordable m and slot length, obtain candidate prior/impairment estimates, assess L and U for each configuration, investigate unresolved configurations rather than relabel them infeasible, and validate model suitability before applying a sufficient certificate. At 15 s per slot, m=10 is 40 attempted tests/min under the equal-cost full-budget idealization, not a measured rate or guarantee of service capacity. If the named policy meets E[tau]<=20, its expected attempts through stopping are <=200 under full-budget operation. D is a mean-time constraint, not a deadline; if a deadline probability is required it is a different criterion (no claim made here). The smallest certified budget among examined choices is not a proven minimum feasible or cost-optimal budget.

At the stricter K=20 target, E05 certifies none of 40 tested configurations, yet 12 of 24 analytically inconclusive configurations had all runs reach the target and observed mean below 20 slots. Retain this negative evidence. E02 demonstrates 352 additional certifications for the variable-drift versus constant-drift GREEDY certificate with unchanged policy. Neither the grid fraction nor the five-minute illustration is deployment prevalence or validated improvement. E04's same-history mismatches illustrate why assumption checks precede interpretation.

## 6. Parameter provenance and bounded calibration disposition

| Input | Evidence level | Treatment in manuscript |
|---|---|---|
| N=100, m=2/5/10/20/30 | Synthetic capacity sweep | Relative budget, no recommended universal m |
| 15 s slot | Documentation-informed illustration | Actual timing and test completion require measurement |
| rho=.005/.01 | Literature-motivated low-missingness sensitivity | Not fitted rho; cite Roughan's denominator and dependence limitations |
| rho=.2/.5 | Synthetic impairment stress / original baseline | Not typical rates |
| epsilon=.01/.05/.1/.2 etc. | Synthetic error sweep | BSC is proxy classification error, not bit error or continuous measurement error |
| q=0 and positive sweep | Conditional static case and synthetic symmetric dynamics | Not fitted q; state criterion and horizon matter |
| eta=.01–.4 | BAND policy tuning | Not a network parameter; no universal recommended value; revised GREEDY certificate avoids eta |
| p_0, K, D | Synthetic prior and externally specified illustrative requirements | Not fitted or operator-elicited |

Revisited SOFI's public dataset description; it provides network-level labels but the file list was not exposed by the retrieved page. Revisited RCAEval's public case-index schema and layout (https://huggingface.co/datasets/phamquiluan/RCAEval, 735 cases; `cases.parquet`, metric/log/trace and injection metadata). The inspected schema identifies root cause, injected fault and collection coverage, not the per-instance independent reference state and joined local-test generation/arrival history required here. Root cause cannot label every dependent service as healthy/faulty; missing metric rows cannot identify attempted/generated reports. OpenStack-RCA-Bench remains metadata-screened only (S03). No raw archive inspected, no full-field absence claim, no direct calibration of epsilon/rho/q. A trace-processing exercise using these records would require a new observation/ground-truth definition; do not do that merely to call the parameters measured.

If suitable deployment access becomes available, use the following bounded evidence collection procedure before parameter fitting:

- Record stable instance/episode/test identifiers and epoch, independently assessed reference state at generation and next prediction epochs, initiated tests including failures to generate, local generated binary outcomes including undelivered ones, and collector arrivals with cutoff/timing and duplicates. Record interventions separately. Join one-to-one by test identity and preserve missingness reasons; no imputation of failed generation as a report erasure.
- Estimate false-positive and false-negative rates separately using all generated outcomes against the independent reference (not only arrivals); estimate erasure among generated reports within the known initiated test population. Stratify by reference state, generated result, instance and time; compare conditional rates, temporal runs and cross-instance clustering. Estimate both transition directions from independently observed consecutive reference epochs, not from noisy proxy changes or deliberate injection schedules. Compare homogeneity and independence, and estimate uncertainty with appropriate independent episodes or dependence-aware analysis. No-event samples do not prove zero impairment. Missing independent reference data means the corresponding parameter is not identified.
- Validate prior and probability model against held-out labeled episodes (proper scores, reliability by group/time); select K/D from independent management decision costs and constraints. Failure to reject dependence/asymmetry in a small sample is not proof of model validity. Do not plug upper confidence limits into the matched-model theorem and advertise a robust guarantee for a misspecified filter. Sensitivity across candidate matched models is descriptive conditional assessment, not a uniform real-system assurance.
- If using a small controlled testbed, explicitly distinguish measured setup-specific timings/transport outcomes from deliberately imposed error/evolution schedules. A synthetic process with injected probabilities is not calibration of a deployed service. Report sample denominators, definitions and uncertainty; do not claim operational benefit from the testbed alone.

Disposition: literature-grounded timing and missingness context, concrete model mapping, requirement interpretation and sensitivity are available. Direct empirical calibration and operational validation are not. No new broad experiment or calibration harness recommended absent a suitable independent reference dataset. Continue to final claim/evidence audit; reopen if a relevant trace or coauthor input becomes available. The manuscript must state this limitation, rather than treating literature context as a completed real-system calibration.
