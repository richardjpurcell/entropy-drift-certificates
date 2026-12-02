# A01 — Mathematical audit of the v14 baseline

Date: 2026-12-02  
Baseline: `tnsm-v14-baseline` (`c449a2c`); reproduction record: `1fda662`.

## Scope and status

This is a working mathematical review of the submitted model and its proofs, not a claim of independent formal verification or novelty. Source: v14 Sections III–VII (LaTeX and submitted PDF). Numerical formula checks were performed separately using binary entropy and direct enumeration of the ternary observation channel. No manuscript or simulation source has been changed.

## A01.1 — Sequential observation model (Section III)

The statement that report noises are independent conditional on the managed state and realized acquisition actions is ambiguous and can be false if the entire adaptive action history, including future actions, is conditioned upon. For example, a future action chosen using an earlier received bit can reveal the earlier noise given the true state. Specify instead that, conditional on the current full state, pre-action history, and current causal action, fresh noises and loss indicators have the independent per-component kernels specified by the model. Private policy randomness must be independent of the hidden state and channel innovations (or its information must be accounted for in the posterior). Require a product initial posterior conditional on initial manager information, not merely an unconditional product prior.

For a selected component, the delivered observation has likelihood K_i(y|x_i): rho for erasure, (1-rho)(1-epsilon) for a matching bit, and (1-rho)epsilon for a flipped bit. This makes the conditional model explicit. State-independent erasure does not update a marginal belief; it is not evidence of a healthy component.

## A01.2 — Posterior factorization and additivity (Sections III–IV)

Fix a realized pre-action history and its causal action. The prior posterior is a product over components by induction. The joint observation likelihood is the product of the selected component kernels, each depending only on its corresponding state. Multiplication by the product prior and normalization yields another product distribution; unselected factors remain unchanged. Static state then identifies the post-arrival posterior with the next pre-action posterior, provided any additional policy randomization introduces no state information.

Equation (12), the conditional entropy/MI identity, is standard and does not require a product posterior. It requires the posterior to be defined under the actual conditional law and the action to be known from the history. An individual realized entropy change can be positive even when its conditional expectation is nonpositive.

Corollary IV.2 is correct in the intended model. Make explicit that the observation kernel conditioned on the full state depends only on selected coordinates and factorizes across them. Then I(X;Y | history) = I(X_selected;Y | history), by conditional independence, and the selected pairs factorize, yielding the sum of marginal MI terms. Without the locality assumption, factorization of selected pairs alone does not establish the first equality. Without independent selected states, the sum need not be valid.

## A01.3 — Information floor and eligibility (Section V-A/B)

Lemma V.1: correct with fresh BSC noise and state-independent erasure. Output probability is omega*(1-epsilon)+(1-omega)*epsilon; subtracting h(epsilon) gives content MI. Delivery multiplies this MI by 1-rho because the indicator is independent of state and content. Symmetry and monotonicity give the minimum over the band at its endpoints. A positive uniform per-component floor requires beliefs bounded away from certainty (for the homogeneous channel), not necessarily the particular band rule as a policy.

Lemma V.2: correct. If fewer than m beliefs are in the band, the sum of marginal entropies is bounded above by (m-1)+(N-m+1)h(eta). This is a sufficient global eligibility threshold, not a necessary threshold or an operational target.

Theorem V.3: correct given the sequential kernel and product posterior above. Include the initial product assumption in the explicit theorem assumptions. The bound is conditional expected entropy decrease, not a pathwise guarantee, accuracy guarantee, or optimality result. In the homogeneous channel, largest marginal entropy gives largest one-step expected delivered information, so maximum-information polling is a strong comparator; finite-horizon optimality is not established by this observation.

## A01.4 — Delay (Section V-C)

Corollary V.4 is supportable under an explicit generative model with jointly state- and content-independent loss and delay innovations across attempted reports, current innovations independent of the past history, identifiable generation times and components, and a static state. Include the product prior and the full arrival/history update in the delayed model. Explain why factorization is preserved with delayed arrival and nonarrival evidence under the independent timing mechanism. An on-time observation vector (including absence for attempted queries) is a function of the full arrival collection and known action. Data processing gives the lower bound; the current on-time channel has delivery probability p0*(1-rho). The calculation ignores delayed reports for the lower bound, not necessarily for posterior updating. Strict negative drift requires p0>0. Do not claim a general certificate for delayed dynamic states. If the full delayed model cannot be justified compactly, narrow its treatment rather than assert the drift claim without assumptions.

## A01.5 — Finite-time consequences (Section VI)

Theorem VI.1: valid for a nonnegative integrable adapted process and a positive conditional gap above the target. The stopped compensated process is a supermartingale; the original hitting-time, pre-target AUC and stopped AUC bounds follow. The stopped AUC is a hypothetical trajectory frozen at the first crossing, not a bound on the continuing process after crossing. An expected hitting time is not a deterministic deadline guarantee.

Corollary VI.2: valid, but a stronger bound follows from the original static no-delay product model. For a fixed initial entropy H0>Hstar and a target Hstar>=h_dagger, at most m marginal entropies can change per slot and each lies in [0,1]. Hence H_(t+1)>=H_t-m. At the first crossing tau, H_tau>=L=max(0,Hstar-m); the same lower bound holds for H_(t wedge tau). Stopped-drift inequality gives

    delta E[t wedge tau] <= H0 - E[H_(t wedge tau)] <= H0 - L.

Monotone convergence gives the candidate strengthened result

    E[tau] <= (H0 - max(0,Hstar-m))/delta.

If H0<=Hstar, tau=0. For random H0, one may condition on the initial history and average the bound with an indicator H0>Hstar. This argument does not assume pathwise monotonicity. It does require a bound on maximum one-slot decrease, which may fail under delayed batches or coupled updates; do not transfer this formula automatically. The original generic theorem remains valid. AUC bounds can substitute the tightened bound where its assumptions hold.

The improvement is a standard bounded-overshoot refinement; do not claim novelty without prior-art review. Treat it as a candidate manuscript addition pending author review and tests.

### Numerical checks (baseline parameters)

N=100, m=10, eta=0.1, H0=100, epsilon=0.1, Hstar=h_dagger=51.6785990166 bits. L=41.6785990166 bits. Independent calculation gives:

| rho | Original upper bound (slots) | Candidate tightened upper bound (slots) | Reproduced empirical mean (slots) |
|---:|---:|---:|---:|
| 0.0 | 47.3750767709 | 27.6298084897 | 13.3126 |
| 0.2 | 59.2188459636 | 34.5372606122 | 16.5402 |
| 0.5 | 94.7501535418 | 55.2596169795 | 26.1984 |

All nine analytical rows of Table I were checked by direct binary-entropy calculation; rounded results agree. The tighter bounds are analytical calculations, not newly simulated data or empirical verification. Reduction relative to original bound is approximately 41.68% for these parameters.

## A01.6 — State-dependent loss (Section VII)

Proposition VII.1 is correct. With independent fair report content, the observation reveals state information only through the delivery indicator. The independent and state-dependent delivery laws have identical aggregate loss, but different MI. The proposition uses epsilon=1/2 explicitly outside the strict positive-floor core; retain this distinction. Direct enumeration confirms the additional nondegenerate example with prior P(X=1)=0.1 and epsilon=0.1: independent loss gives 0.1055407261 bits, state-dependent delivery probabilities 0.55 and 0.05 give 0.0902923608 bits, both with aggregate loss 0.5. This establishes non-identifiability from aggregate loss, not that selective loss is always harmful. Specify whether the estimator knows the delivery law in future experiments.

## Disposition and next steps

- Retain the core certificate; correct sequential conditioning, factorization and locality, explicit assumptions, and delay scope in the next manuscript pass.
- Preserve the generic drift theorem; evaluate the bounded-overshoot refinement as a candidate technical improvement, with proof review and deterministic tests.
- A02: investigate closest prior art, distinguishing standard information-theoretic identities, sequential drift tools and any distinctive design use of their composition.
- A03: develop independently specified uncertainty target and diagnostic deadline requirements, including probability of reaching the target, and determine when a certificate can or cannot support them. A mean-time guarantee alone is not a high-probability deadline guarantee.
- A04: separately audit dynamic-state prediction and observation indexing and investigate a bounded evolution term.
- A05: distinguish correct posterior and misspecified estimator, joint and marginal entropy, and uncertainty and accuracy.

No new experiments have been run, no manuscript edits have been applied, and no publication novelty has been established by this audit.
