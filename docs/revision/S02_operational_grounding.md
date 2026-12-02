# Step 02.1–02.2: Operational scenario and preliminary parameter provenance

Date: 2026-12-02
Research baseline: 414ff3f
Status: proposed scenario and evidence register; empirical calibration not completed.

## 1. Operational question

After a configuration rollout or reported service problem, a network/service manager must identify which independently testable service instances fail a specified local acceptance criterion. Diagnostic tests consume resources. Some tests yield misleading outcomes and some generated results are not received by the collector before the polling slot closes. Can the available acquisition configuration reduce uncertainty about the instance conditions to a prescribed target within an acceptable expected number of slots?

This is a finite diagnostic/verification episode, not a claim that continuous monitoring of an immutable, known state is useful. The unknown state and the evidence describing it are separate. The certificate assesses a configuration conditional on the model, rather than detecting whether the model is valid or prescribing remediation.

## 2. Candidate concrete scenario

A central management controller verifies a population of service instances following a configuration change. Each instance has a local diagnostic agent capable of executing a short acceptance test (for example, a synthetic local transaction exercising a specified configuration-dependent function). A separately identified management channel carries the generated result to the controller. In the static scenario the configuration and latent acceptance condition are held fixed during diagnosis, before repair/reconfiguration. In the dynamic scenario the latent condition can change between slots. The local test is an imperfect indicator of the latent condition; it is not the definition of that condition. The test outcome and its export/arrival are separate events.

| Model object | Operational mapping |
|---|---|
| N, i | Number of service instances and instance index |
| X_t(i) | Latent pass/fail condition of a specified reference acceptance criterion (1 = defective) |
| Z_t(i) | Local diagnostic result (1 = indicates defect), not raw packet bits |
| a_t, m | Selected instances and maximum attempted tests per slot; one test per instance per slot |
| Y_t(i) | Result 0/1 received before cutoff, or erasure if a selected result is unavailable |
| F_t | History of selected tests, timestamped accepted results and known missing outcomes, prior and model parameters |
| omega_t(i) | Manager's conditional probability instance i is defective |
| H_t | Joint conditional entropy in the matched product model; sum of marginal entropies only under factorization |
| Hstar, D | Independently specified uncertainty target and maximum expected duration in slots |
| epsilon | Probability of incorrect local binary test result conditional on state, assumed symmetric |
| rho | Probability of unavailable report by cutoff for an attempted test, assumed independent of state and noise |
| q | Symmetric independent per-instance transition probability between slots |
| eta | Band-policy tuning parameter, not an empirically measured network parameter |

The manager knows which tests were attempted; an unqueried component is not a lost report. An application-level failed test can be a successfully delivered result. An unavailable report is not automatically a failed service. A direct timeout at the central controller cannot in general separate these mechanisms; use local result records and independent reference checks if calibrating. Late reports may be discarded by a deliberately defined cutoff; this is a modelling decision and does not establish independence of effective erasures or validate delayed use of reports.

## 3. Assumption boundaries

- Static: freeze changes and remediation during the diagnostic episode; only claim a persistent criterion if evidence supports it. A frozen configuration does not imply that all performance indicators remain static.
- Product prior: independent local conditions may be a tractable approximation for isolated instances, not a property guaranteed by separate servers. Shared releases, common dependencies and common cause faults can violate it.
- Independent observation and delivery: independent local tests and separated management transport are design candidates, not proof of statistical independence. Shared agents, collectors, routing paths and workload may induce correlated or state-dependent losses/errors.
- Binary: the specific decision criterion is pass/fail. CPU, latency and other signals may inform a binary diagnostic test but do not automatically constitute independent binary components. Multistate and vector observations retain the conditional entropy identity, not the specific BSC floor, MGL bound or product guarantees without additional arguments.
- Evolution: q=0 is a conditional episode model. Known independent symmetric flips are a sensitivity model, not an estimate of asymmetric fault/repair dynamics.
- No delay: slot includes execution and reporting cutoff; late results are ignored for this core experiment. Equal slot durations and comparable per-test costs are assumed. A real asynchronous or multi-cost policy is out of scope.
- Hstar is a global uncertainty target, not confirmation that every instance is healthy, all failures are localized or service is safe to restore. Ground-truth scoring and component-level decisions must be assessed separately. D is a mean-time criterion, not a hard deadline.

## 4. Literature evidence register

| ID | Source and location | Supported fact | Limitation / use |
|---|---|---|---|
| OP01 | RFC 9232, Network Telemetry Framework, https://www.rfc-editor.org/rfc/rfc9232.html | Telemetry supports management and service assurance; data quality, volume and timing matter. | Standards motivation, not prevalence or parameter estimates. |
| OP02 | ConfExp, https://doi.org/10.1007/s10922-024-09886-w, Sec. 2.2–2.3 | Diagnostic framework considers persistent faults, sequential tests and robust separate management networks. | Assumptions of another study, not proof of independence or empirical persistence for our scenario; explicitly considers dependencies. |
| OP03 | M. Roughan, A Case Study of the Accuracy of SNMP Measurements, 2010, https://doi.org/10.1155/2010/812979, Sec. 3, 4.1, 4.3 | Abilene link traffic study: nominal 5-min measurements, 23,498 intervals per link, missing-record counts below 0.8% of intervals; temporally clustered and cross-interface missingness, and measurement errors. | Missing records at either end of a link, not per-attempt report erasure in our model. Relative magnitude of continuous measurement error is not binary classification error. No universal prevalence inference. |
| OP04 | A. Vargas-Arcila et al., SOFI dataset: Symptom-fault relationship for IP-network, Computer Networks 216 (2022), 109233, https://doi.org/10.1016/j.comnet.2022.109233, Sec. 2.1.1–2.1.2, 2.2.3; accessible author text https://www.researchgate.net/publication/362261916_SOFI_dataset_Symptom-Fault_relationship_for_IP-Network | Emulated network, 37 induced faults of 5–20 min; nominal 3-min SNMP collection, with dispersed timestamps; labels identify network-level fault intervals. | Designed injection durations, not observed real-world fault lifetimes or estimates of q. Network-level label cannot establish independent local state or binary reporting error. |
| OP05 | SOFI dataset v2, https://doi.org/10.17632/tc6ysmh5j8.2 | Public dataset metadata: 12,971 instances, about 649 h total and 10 h with induced faults, network-level binary class. | Metadata screened, data not downloaded or inspected. Do not assume it contains attempted-test and generated-result records. |
| OP06 | Prometheus configuration documentation, https://prometheus.io/docs/prometheus/3.7/configuration/configuration/ and example https://github.com/prometheus/prometheus/blob/main/documentation/examples/prometheus.yml | Default 60-s scrape interval, 10-s timeout; example config uses 15-s interval. | Timing anchors only; scrape jobs are not our adaptive local test architecture. No measured delay/loss distribution. |
| OP07 | Kubernetes probe documentation, https://kubernetes.io/docs/concepts/workloads/pods/probes/ | Local binary-style health checks with configurable timing; default probe period 10 s. | Probe result and state criterion differ; actual liveness/readiness actions may change the system. No claim of certificate validation. |
| OP08 | Troubleshooting Data Plane With Rule Verification in Software-Defined Networks, TNSM, https://doi.org/10.1109/TNSM.2017.2763187 | Out-of-band active per-hop verification addresses visibility of data-plane rule behaviour. | Publisher abstract screened; precedent for separating management paths, not proof of independent losses or a full novelty comparison. |
| OP09 | Rish et al., Adaptive Diagnosis in Distributed Systems, 2005, https://research.ibm.com/publications/adaptive-diagnosis-in-distributed-systems | Active probing, noisy tests and dynamic Bayesian diagnosis are established. | Closest prior art; full comparison still needed. |
| OP10 | Gupchup et al., Trustworthy Experimentation Under Telemetry Loss, 2018, https://www.microsoft.com/en-us/research/publication/trustworthy-experimentation-under-telemetry-loss/ | Telemetry loss can bias downstream conclusions and absolute loss can be hard to measure. | Online experiment context; already cited in v14; not direct calibration or frequency estimate for diagnostic networks. |
| OP11 | Gill, Jain and Nagappan, Understanding Network Failures in Data Centers, 2011, https://www.microsoft.com/en-us/research/publication/understanding-network-failures-data-centers-measurement-analysis-implications/ | Operational failures include short-lived software faults, and failures can affect control/keepalive traffic. | Abstract screened; motivates dynamic and dependence tests, not transition-probability calibration. |

Accessed 2026-12-02. The literature supports the existence of the problem and the need for calibrated assumptions, not a universal failure rate or inadequacy of all existing methods. No complete novelty search is claimed. Sources OP08–OP11 need fuller reading as relevant.

## 5. Parameter register (provisional, before protocol freeze)

| Quantity | Candidate values | Evidence classification |
|---|---|---|
| N | 100 baseline; 20, 100, 500 optional scale checks | Synthetic design, not observed population |
| m | 2, 5, 10, 20, 30 at N=100 | Synthetic equal-attempt budgets; not measured costs |
| slot duration | 15 s illustrative; 10 s and 60 s timing context | Documentation-informed example; not measured round duration; validate test completion/concurrency separately |
| rho | 0, .005, .01, .05, .2, .5 | .005 is a low-loss sensitivity case motivated by OP03; .01 nearby contrast; not fitted erasure rates. .2 and .5 reproduce v14/stress tests, not typical loss. |
| epsilon | .01, .05, .1, .2; .5 boundary control | Synthetic error and stress levels; no supported binary confusion rate identified |
| q | 0, .0005, .001, .003, .005, .01, .02; .15 unreachable control if appropriate | Synthetic symmetric transition sweep informed by A04 boundaries, not measured q |
| eta | .01, .05, .1, .2, .3, .4 | Policy sensitivity only; no universal recommended band |
| prior | Uniform baseline and heterogeneous/sparse-fault sensitivity | Synthetic; separate prior knowledge from ground truth |
| Hstar, D | 60 bits and 20 slots at N=100, additional fixed positive targets | Illustrative requirements, not a service-level agreement |

All sweeps need not form a full Cartesian product. Decide conditions before running comparisons. Preserve the original experiment independently. Include matched static/dynamic and deliberate violation scenarios. Report assumption and evidence classification beside parameter values in the manuscript.

## 6. Timing interpretation and analytical illustration

At a chosen 15-second slot, D=20 slots corresponds to a five-minute expected duration. This is an illustrative conversion, not evidence that a five-minute static episode is valid, nor a hard deadline. OP04's 5–20 min injected fault windows support the concept of finite episodes but its actual 3-min polling interval provides only about 1.7–6.7 nominal intervals per such window, not 20 observations in five minutes. Do not combine separate source timings as though from one deployment.

For independent flips, probability of no state change in N components over T transitions is (1-q)^(N*T). At N=100,T=20,q=.001, this is .13520 (expected number of flips 2); a low per-instance change probability does not make the whole vector static. Fault durations do not determine q without an appropriate transition and observation model.

Illustrative static A03 calculation (N=H0=100, m=10, Hstar=60, epsilon=.1), using existing A03 script:

| rho | Necessary lower bound (slots) | Variable-drift upper bound (slots) |
|---:|---:|---:|
| 0 | 7.5329 | 13.6652 |
| .005 | 7.5707 | 13.7338 |
| .01 | 7.6090 | 13.8032 |
| .05 | 7.9294 | 14.3844 |
| .2 | 9.4161 | 17.0815 |
| .5 | 15.0658 | 27.3303 |

Analytical calculations only, not calibrated real-system predictions. Under the ideal static model loss scales the bounds by 1/(1-rho). Low average missingness can still mask correlated outages, motivating equal-marginal-rate correlation controls; the iid scaling is not asserted there.

## 7. Calibration gate and next steps

To obtain directly usable parameters, collect or locate joined records of attempted tests, locally generated outcomes (including undelivered results), arrival timestamps/cutoff status, and independently established latent reference condition. Estimate conditional false-positive and false-negative rates and test the symmetry assumption; estimate report non-arrival conditional on state and test result, cross-instance and temporal dependence, and transition probabilities with uncertainty intervals. Record collection regime, test definition, denominator and time unit. A single network-level alarm stream or ordinary ping-loss percentage does not identify these quantities. If using conservative parameter bounds in a certificate, justify the channel/model assumptions and monotonic substitution; do not plug in estimated values as if known exactly.

Preferred next step: a bounded feasibility assessment of a small controlled service/network testbed or existing trace with this provenance. It would be a calibration/illustration exercise, not proof of deployed performance. If unavailable within revision schedule, document the evidence gap, retain evidence-informed timing and low-loss sensitivity plus synthetic stress levels, and state that full R2 parameter calibration is only partially addressed. SOFI can support motivation/limitations; do not force it into the N-component model or present its network-level labels as local ground truth. No trace replay or new testbed has been performed.

Step 02.3: compare full closest-work results (Rish, UoI, ICML active binary testing, sequential stopping) against the fixed-requirement certificate. Step 02.4: freeze E00–E05 experiments, metrics, controls and claim acceptance criteria. No further theory expansion by default.
