# Step 02.3 — Closest prior art and contribution discrimination

Date: 2026-12-02
Research baseline: 085a820
Status: targeted literature comparison; conditional proceed to protocol, not a novelty clearance.

## 1. Scope and source access

Compare A03–A05, not merely v14, against earlier active diagnosis, uncertainty-of-information scheduling, active testing and controlled sensing. This is a targeted comparison, not a systematic literature review. The following records distinguish inspected text from abstracts. The full ICML paper was not accessible in this search; its exact theorems remain a priority for author-side reading. Do not infer the absence of a theorem from an abstract or inaccessible text.

## 2. Evidence and implications

| Work | Material inspected | Relevant results | Implication for this revision |
|---|---|---|---|
| Rish, Brodie and Ma, Accuracy vs. Efficiency Trade-offs in Probabilistic Diagnosis, AAAI 2002 | Full proceedings PDF, especially Accuracy of diagnosis, Eqs. (8)–(11), printed p. 563 | Necessary probe-resource conditions for asymptotically error-free diagnosis under noisy probes; links resource needs to prior and noise | Diagnostic feasibility and necessary resource bounds are established concepts. Different endpoint: MPE error rather than expected first passage to entropy target. |
| Rish et al., Adaptive Diagnosis in Distributed Systems, IEEE TNN 2005 | IBM publication record and accessible article text, especially Sections II, V, VI, VIII and conclusion | Active information-maximizing tests, Bayesian inference, noisy probes, dynamics, simulations and practical demonstrations; tests can depend on multiple components | Do not claim new adaptive diagnosis, greedy policy, binary fault representation or treatment of dynamics. Our component-local independent model is narrower. |
| Chen, Liew and Shao, Uncertainty-of-Information Scheduling, IEEE TIT 2022 | Author preprint v2, Sections II, VII–VIII, Corollary 2 | Independent binary Markov sources; budgeted exact-state updates on reliable channels; average entropy minimization; Whittle index; in symmetric case UoI is a nondecreasing function of age | Very close model. Age-based polling is a meaningful positive control in homogeneous symmetric exact-report case. Do not claim entropy-based scheduling novelty. |
| Chen and Liew, An Index Policy for Minimizing the Uncertainty-of-Information of Markov Sources, IEEE TIT 2024 | Author preprint v2, Sections II–III and average-cost results, Eqs. (3)–(7), (12), (41), Theorem 6 | Finite-state Markov sources, erasures, exact-state successful updates, discounted and long-run costs, gain-index scheduling, asymptotic optimality | Dynamic lossy entropy-based monitoring is established. Our BSC evidence model and finite first-passage requirements differ. No generalization to multistate sources claimed. |
| Chattopadhyay, Haeffele, Vidal and Geman, Performance Bounds for Active Binary Testing with Information Maximization, ICML 2024 | Publisher abstract only; proceedings PDF requests unsuccessful | Expected test-count bounds for InfoMax, with conditional binary test outcomes near balanced | High-priority unresolved theorem-level overlap with entropy-band and finite-time guarantees. Do not claim first InfoMax stopping-time bound. |
| Naghshvar and Javidi, Active Sequential Hypothesis Testing, IEEE TIT 2013 | Author abstract | Lower bounds on optimal cost/information rates and upper bounds for adaptive sensing policies with wrong-declaration penalty | Necessary/sufficient brackets and capacity-style reasoning are not new ideas. Need distinguish exact assumptions and endpoint; theorem-level reading outstanding. |
| Krishnamurthy, How to Schedule Measurements of a Noisy Markov Chain in Decision Making?, IEEE TIT 2013 | Publisher abstract | Noisy finite-state Markov measurements and joint delay, sampling cost and false alarm objectives | Related controlled-sensing precedent; noisy dynamic monitoring alone cannot be a novelty claim. |

### Source register

- https://cdn.aaai.org/AAAI/2002/AAAI02-084.pdf
- https://research.ibm.com/publications/adaptive-diagnosis-in-distributed-systems
- https://www.academia.edu/5975004/Adaptive_diagnosis_in_distributed_systems (accessible text mirror; check final publication for exact citations)
- https://arxiv.org/abs/2102.06384 (2022 journal paper preprint)
- https://arxiv.org/abs/2212.02752 (2024 journal paper preprint)
- https://proceedings.mlr.press/v235/chattopadhyay24a.html
- https://arxiv.org/abs/1203.4626
- https://ieeexplore.ieee.org/abstract/document/6482232

This comparison does not complete the editor's requested comprehensive TNSM review. Carry forward the TNSM operational sources from S02_operational_grounding.md and A02, verify final bibliographic metadata, and search for additional close TNSM work during manuscript reconstruction. Do not conflate the preprint versions with the final versions without checking.

## 3. Candidate contribution and limits

Assess an independently specified posterior entropy target and maximum expected first-passage duration under explicit homogeneous per-component reporting error, erasure, budget and (known symmetric) evolution assumptions. The proposed contribution is a computable two-sided requirement assessment, using policy-independent capacity constraints, a policy-specific entropy-dependent sufficient drift bound and a prediction floor. Show which decisions change when these bounds are refined and when the model assumptions cease to apply. The tools (mutual information identity, BSC capacity, MGL, Jensen, variable drift, Bayes and greedy acquisition) are established. Neither first-passage assessment generally nor noisy dynamic monitoring generally is novel. No claim of optimal greedy hitting time, universal applicability, SLA deadline guarantee, accurate fault localization, or literature-wide priority.

Primary falsification conditions: equivalent prior theorem for the same model/endpoint; little decision discrimination beyond simple bounds; useful region confined to unrealistic assumptions or targets; empirically observed contradiction of valid guarantees; poor operational relevance of entropy targets. Failure to certify is not infeasibility. Distinguish policy-independent necessary lower bound L from upper bound U for the named policy; L <= inf_policy E[tau] <= E_greedy[tau] <= U. Unreachable prediction floor is a separate impossibility result. Bounds must be independently proof-reviewed.

## 4. Experimental consequences to carry into Step 02.4

- Compare round-robin, age since last successful observation, original entropy-band, and max-information (myopic) polling under identical attempted-report budget and matched Bayesian filter. Do not label the myopic policy as our novel algorithm. Include exact-report homogeneous symmetric dynamic case as a positive control: after a successful exact report, marginal entropy is h((1-(1-2q)^k)/2) after k transitions. Equal initialization (uniform prior for never observed sources), identical q and consistent ties imply age and entropy rankings agree, allowing ties (q=0 or .5 are degenerate). Confirm same selected actions under shared tie-breaking where rankings are strict, or equal information scores where ties are intrinsic. Use q strictly between 0 and .5 for main equivalence check.
- Noisy-evidence discrimination: same age and count do not establish equal uncertainty. With static uniform binary prior, two independent BSC(.1) reports that agree yield minority posterior 1/82 and entropy h(1/82)=0.095017 bits; conflicting reports yield posterior .5 and entropy 1 bit. This is an exact history example, not policy superiority. Compare age-based and greedy polling under noisy evidence, and test whether the difference actually improves fixed-target outcomes.
- A03/A04 analytical results: compare original fixed band, optimized band, constant greedy and variable drift bounds at identical target, budget, starting beliefs and model; compare sufficient and necessary classification across predeclared expected-duration requirements. Include equal-entropy worst-case control and cases where tightened bounds still leave inconclusive decisions. Avoid counting an unavailable certificate as a failed policy.
- A03/A04 first-passage results are not steady-state scheduling results. Record target-reaching fraction and restricted mean E[min(tau,T)] for censored trials. Do not compare a censored mean as an estimate of unrestricted E[tau]. In certified regimes use an appropriate tail bound or high-completion experiments with explicit uncertainty and residual-tail qualification. For uncertified dynamics do not presume finite expected hitting time.
- Small-model oracle: if tractable, enumerate finite-horizon belief transitions for a few components and compare greedy and best admissible action for a specified truncated cost E[min(tau,T)]. This is an independent implementation check and possible policy-suboptimality discriminator, not a new optimization contribution. The truncated objective is not the unrestricted expected hitting time. Do not require a full RMAB solver or claim comparison to Chen's index policies unless faithfully implemented and applicable to the same model/objective. For an optional direct index comparison use their exact-report setting and explicitly separate its average-cost endpoint.
- Report matched versus misspecified estimators, marginal scores and exact small joint-state controls from A05. Correlation, selective delivery and unknown dynamics must not be labeled as covered by the certificate. Correlated loss experiment at fixed marginal loss should be included if feasible, with matched report history and known erasures.
- Hold operational target and duration fixed across policies; for heterogeneous/sparse initial priors use a predeclared target below initial entropy or report trivial initial satisfaction separately. A global entropy target does not imply each component is sufficiently well diagnosed. Explain illustrative targets and practical limitations.
- Avoid tuning eta or choosing targets using the same evaluation results used to claim an advantage; predeclare selection or use separate tuning cases. Use common exogenous randomness indexed by component, slot and replicate, paired uncertainty intervals and fixed budget; archive full configuration and seeds.

## 5. Gate decision

Conditionally proceed to Step 02.4 protocol design. No new theoretical expansions needed unless proof review exposes a problem. Close neither novelty nor operational calibration. Obtain/read full ICML 2024 paper and check theorem overlap with A03/A04 before finalizing contribution claims. The new comparator/control requirements are proposed, not executed. No manuscript edits, empirical experiments or new claims of operational validity completed in this step.
