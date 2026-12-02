# A05 — Model validity and misspecification

Date: 2026-12-02
Baseline: c449a2c; A03: 27f4d16; A04: 7dcc351.
Status: exact finite examples and deterministic checks; author-side reproduction, proof review, full empirical evaluation and operational grounding pending.

## 1. Scope and evaluation principle

A03 and A04 apply to the true conditional distribution under the specified known, product-form model. Do not apply their certificates to the entropy of an arbitrary estimator. Write P_t for the true conditional distribution and Q_t for the manager's maintained distribution, both conditional on the manager's same realized history. For a misspecified manager, H(Q_t) need not equal H(P_t). The standard conditional log-loss decomposition is

    E_P[-log2 Q_t(X_t) | F_t] = H(P_t) + KL(P_t || Q_t).

If Q_t assigns zero mass to an event with positive true posterior mass, expected log loss is infinite. Do not silently clip this away. The usual expected entropy reduction identity holds for the true posterior of the same state before/after observation, not for arbitrary Q_t. Under evolution, distinguish observation of X_t from prediction of X_(t+1). All expected scores below are averaged over the true evidence distribution. The Brier score is the mean over components of (Q_t(X_i=1)-X_i)^2 (binary convention, range [0,1]); accuracy uses a marginal MAP threshold of 0.5, with ties classified as 1. Joint logarithmic loss is in bits. A sum of marginal log losses is a different metric from joint log loss under dependence. A proper-scoring reference is Gneiting and Raftery, JASA 102(477), 359–378 (2007), doi:10.1198/016214506000001437. These identities and scores are established, not novelty claims.

## 2. Exact controls (synthetic, not operational data)

Run `python scripts/A05_model_validity.py` (standard library only). It enumerates the true joint law of state and evidence and the assumed joint law, obtains matched and mismatched conditional distributions, and averages scores over true evidence. It prints 48 data rows and checks matched KL=0, mass normalization, analytical endpoints, joint-versus-marginal entropy inequality and selected published-baseline numerical expressions. Zero-probability histories under the true law are skipped; the selected examples avoid model support failures. A general engine will need explicit support-failure reporting.

### B1. Underestimated reporting error

One static fair binary component; one delivered BSC report; actual crossover e varies .1 to .5; manager assumes .1. The true posterior entropy is h(e); represented entropy remains h(.1). Accuracy equals 1-e for both matched and misspecified managers (ties at e=.5 do not affect expected accuracy). Expected logarithmic loss under assumed .1 is -(1-e)log2(.9)-e log2(.1). Prior entropy and log loss are 1 bit; prior Brier=.25.

| True e | True posterior entropy | Represented entropy | Misspecified log loss | Misspecified Brier |
|---:|---:|---:|---:|---:|
| .1 | .468996 | .468996 | .468996 | .090000 |
| .3 | .881291 | .468996 | 1.102981 | .250000 |
| .5 | 1.000000 | .468996 | 1.736966 | .410000 |

At e=.5 no information is acquired but the manager reports an apparent .531-bit reduction. Proper scoring reveals harm even where classification accuracy is unchanged. At e=.3 the report is genuinely informative, yet the wrong posterior worsens expected logarithmic loss relative to the uniform prior.

### B2. Ignored state evolution

One fair component, current-state report with e=.1, then independent symmetric transition q. Score the predicted next state. The matched posterior uncertainty is h(e+q-2eq); the static estimator always reports h(.1). For q=.5 the report conveys no information about the next state even though it conveys .531 bits about the current state. This is a mismatch example, not a violation of A04 when q is known and used correctly. Use separate matched and mismatched arms in simulation.

### B3. Correlated reporting errors

One static fair component, two reports, no loss. With probability gamma both errors are a single shared Bernoulli(.1); otherwise the errors are independent Bernoulli(.1). Marginal crossover remains .1. Manager assumes independence. gamma=0 recovers iid; gamma=1 repeats the same noisy evidence. For gamma=1 true posterior entropy is .468996, while the iid estimator represents .095017 bits and has expected log loss .651687 versus .468996 matched. MAP accuracy remains .9 in both. This is a finite two-report dependence model, not a calibrated temporal process. For longer simulation explicitly define whether a persistent error is episode-specific, block-specific, or Markov; do not silently reuse iid likelihoods in a claimed matched filter.

### B4. Dependent components

Two fair binary states; P(X2=X1)=(1+c)/2, c in [0,1]. One BSC(.1) report of X1 only. True prior joint entropy is 1+h((1-c)/2); true post-arrival joint entropy is h(.1)+h((1-c)/2). True MI is .531004 bits for every c in this one-report control. Information about X2 propagates through state dependence in a matched filter. At c=1, true joint posterior entropy=.468996, true marginal sum=.937991, but the independent estimator represents 1.468996 and joint log loss=1.468996. At c=0, all three entropies coincide at 1.468996. Dependence does not necessarily worsen diagnosis; it can allow one report to update multiple components. Compare joint entropy only on the same state space; use true prior entropy or fixed normalized target explicitly when varying dependence. Do not use the marginal sum as an oracle joint entropy or reuse the A03 per-slot overshoot bound under dependence.

### B5. State-dependent loss at fixed aggregate delivery

Revisit v14 Section VII: prior P(X=1)=.1, BSC(.1); delivery probabilities l0=.5+.05 alpha and l1=.5-.45 alpha for alpha in [0,1]. Aggregate loss remains .5 for this fixed prior. The iid estimator assumes l0=l1=.5. The matched estimator incorporates erasure likelihood, P(L=0|X=x), and delivered bit likelihood. Erasure is an observed outcome, not automatically zero evidence. Conditional MI decomposes into I(X;L)+P(L=1)I(X;Z|L=1); report noise independent of delivery conditional on state here.

| alpha | True delivered MI | Represented entropy (iid) | True posterior entropy | iid log loss |
|---:|---:|---:|---:|---:|
| 0 | .105541 | .363455 | .363455 | .363455 |
| .5 | .079581 | .347165 | .389415 | .402832 |
| 1 | .090292 | .330875 | .378703 | .442209 |

At alpha=1 the manager's apparent entropy drop is .138121 bits, greater than the .105541 under iid delivery, while true MI falls to .090292. This extends the v14 counterexample by evaluating the misspecified receiver. It does not establish monotone degradation, and the exact control exhibits nonmonotonic true MI. In sequential experiments fixed l0/l1 do not ensure equal realized or posterior-conditional aggregate loss after the belief changes; measure and report the denominator (attempts), state mix and realized delivery separately. No guarantee of equal aggregate rate across entire adaptive episodes.

## 3. Scope of the candidate certificate

- Matched independent static and symmetric dynamic models: A03/A04 remain applicable subject to proof and numerical review.
- Correctly modeled dependence or MNAR: the true conditional MI identity still holds, but the local factorization, scalar erasure composition and global entropy-only certificate are not established. A true joint posterior may be computationally expensive.
- Unknown or incorrect impairment parameters: no automatic transfer of A03/A04 to a misspecified estimator, even if using pessimistic error/loss limits in an analytical bound. Parameter robustness for a matched filter is a different question from unknown-model inference.
- Delayed reporting, asymmetric transition rates, multi-state and multimetric components: discuss exact identity/general representation as applicable; no claim of a directly transferable binary certificate. Avoid further theoretical expansion before experiments.

## 4. Requirements for experimental protocol

Freeze candidate theory A01–A04 and these controls subject to proof and novelty review. E00 must recover original simulation results with documented stochastic-equivalence criteria (exact stream match only if explicitly replicated). E01 compare fixed-band, round-robin, age since last successful report and max-information policies at identical attempt budgets, common targets and matched filters. E02 vary m and eta independently at fixed target; include heterogeneous priors and impairment levels. E03 sweep q with matched prediction, compare policies and bounds; separate misspecified static predictor on the same dynamic process. E04 use matched and mismatched filters with a controlled correlation strength and same traces (for fixed actions; adaptive policies require a common potential-outcome generator and may diverge in histories). Use exact small joint-state oracles and the B1–B5 controls before larger experiments. Include state dependence and correlated errors; selective loss is a retained boundary control, not an additional full-scale research programme. E05 assess a fixed target and permitted expected duration using predeclared feasibility classifications and empirical results.

Record per-slot pre-acquisition entropy and post-arrival entropy separately, ground-truth states, attempted/delivered counts, model parameters, policies, seeds, and conditional MI where exact computation is available. Log loss and Brier are lower-is-better; include marginal MAP accuracy and calibration if sample sizes support it. In the matched product model report joint entropy and joint log loss as sums of marginals; outside that model label them precisely. Do not treat realized entropy decrement as conditional MI. Handle right censoring explicitly: report hit fraction and restricted mean min(tau,T); never report mean of successful runs alone as E[tau]. Certified mean-time bound is not a probability deadline. Empirical mean estimates require justified tail treatment or adequate follow-up, and confidence intervals quantify simulation uncertainty, not proof validity. Compare exact controls against the implementation, not just plots.

## 5. Decision and outstanding gates

The examples justify an evaluation contract, not a new general theory or a novelty claim. Retain the original band result as a comparator and A03/A04 as candidate primary technical results. Before launching large simulations, complete a focused operational scenario and parameter-evidence audit, full closest-prior-art reading (particularly Rish, Chen/Liew and Chattopadhyay et al. ICML 2024), and a written experiment protocol. Ground reporting misclassification separately from transport bit errors, report loss separately from loss of monitored traffic, and q separately from incident rate. No unsupported claim that synthetic parameters represent real networks. No manuscript changes or reviewer closures yet. This audit is methodological preparation, not the full requested evaluation.
