# A03 — Fixed-target diagnostic feasibility and stronger information floors

Date: 2026-12-02
Baseline: c449a2c; reproduction: 1fda662; A01: a1ef117; A02: f1ddad9.
Status: candidate derivations and deterministic numerical checks; author review, independent proof review, novelty comparison and experiments pending.

## Scope and decision problem

Retain the original static, no-delay, independent binary state/product posterior model, with fresh per-component independent BSC noise (0 <= epsilon < 1/2) and state-independent erasure (0 <= rho < 1), and causal actions of at most m distinct components per slot (1 <= m <= N). The history and actions follow the sequential conditioning correction in A01. The manager knows the model and uses exact Bayesian updates. All entropy quantities are in bits. Fix initial entropy H0 and independent target 0 < Hstar < H0 <= N, and maximum acceptable expected hitting time D. Define tau = inf{t >= 0: H_t <= Hstar}. If H0 <= Hstar the hitting time is zero. A positive target is intentional: zero posterior entropy is generally unreachable in finite time with nonzero BSC noise and nondegenerate initial beliefs. The target is not a proof of correct diagnosis, and the mean-time requirement is not a deterministic deadline or a reliability probability.

## A03.1 — Policy-independent necessary bound

Let C = (1-rho)(1-h(epsilon)), where h is binary entropy. The conditional expected entropy reduction in one slot is at most m C for every admissible policy: each selected component contributes at most BSC capacity times delivery probability. Summing conditional reductions for t < tau, stopping first at tau wedge k, gives

    H0 - E[H_(tau wedge k)] <= m C E[tau wedge k].

If E[tau] is finite, tau is finite almost surely; bounded entropy permits dominated convergence and monotone convergence applies to the stopped time. At hitting, H_tau <= Hstar. Therefore

    L = (H0-Hstar)/(m C) <= E[tau].

For infinite mean the inequality is trivial. If D < L, no admissible policy satisfies the expected-time requirement within this model. This is necessary, not sufficient. It uses standard information accounting and channel capacity, not a novel capacity result.

## A03.2 — Original band certificate at a fixed target

For eta in (0,1/2), define

    h_dagger = m-1 + (N-m+1) h(eta)
    d_band = m (1-rho) [h(epsilon + (1-2 epsilon) eta)-h(epsilon)].

A uniform gap holds while H_t > Hstar if Hstar >= h_dagger. Let b = max(0,Hstar-m). The A01 bounded-overshoot argument gives U_band = (H0-b)/d_band. The strongest such fixed-target band bound uses

    u_band = (Hstar-m+1)/(N-m+1)
    eta_opt = h_inverse(u_band)

when Hstar > m-1. Otherwise no strictly positive band parameter qualifies. This optimizes the certified gap, not policy performance. Compare all designs at the same Hstar. Never compare times to different band-defined targets as though they were the same task.

## A03.3 — Direct greedy information floor, no band parameter

Define h_inverse on [0,1], taking values in [0,1/2], and

    g(u) = h(epsilon + (1-2 epsilon) h_inverse(u))-h(epsilon).

The scalar convexity in Mrs. Gerber's lemma establishes that g is convex on [0,1]; it is also increasing because the binary convolution and h on [0,1/2] are increasing. For epsilon < 1/2, g(u)>0 for u>0. At epsilon=0, g(u)=u. Under the original model, the exact conditional expected entropy reduction is

    (1-rho) sum_{i in a_t} g(h(p_i)),

where p_i is the component posterior probability. Thus selecting the m highest marginal entropies maximizes one-step expected information under homogeneous channels. Ties may be resolved by a fixed index order. This is not a claim of optimal hitting time.

Let u_i = h(p_i), ordered decreasingly. The mean of the largest m values is at least H_t/N. Jensen's inequality and monotonicity give

    sum_{i=1}^m g(u_i) >= m g((sum_{i=1}^m u_i)/m) >= m g(H_t/N).

Consequently, for greedy acquisition,

    E[H_t-H_(t+1) | F_t] >= d(H_t)
    d(s) = m (1-rho) g(s/N).

This is a positive bound whenever H_t>0, and the lower bound is attained in the conditional one-step problem when all marginal entropies are equal. It is therefore sharp as a global-entropy-only uniform instantaneous floor over all product posteriors at a given total entropy. That does not prove sharpness along trajectories from a fixed prior. A band-free sufficient upper bound follows:

    U_g = (H0-b)/d(Hstar).

This covers every positive target, including those not covered by any positive eta at the same budget. It is no weaker than the optimized band bound, because Hstar/N >= (Hstar-m+1)/(N-m+1) for Hstar<=N. Greedy also achieves at least the band floor whenever the band certificate applies. This is a substantive challenge to keeping the original band construction as the main contribution. Retain the original policy and derivation for comparison; consider demoting it to a simpler sufficient construction. Do not claim novelty for greedy polling, Jensen, or Mrs. Gerber's lemma.

## A03.4 — State-dependent drift refinement

The constant gap d(Hstar) discards stronger progress at higher entropy. Define a potential on [b,N] by

    V(s) = integral_b^s 1/d(max(v,Hstar)) dv.

It is nonnegative, increasing and concave (the integrand is positive and nonincreasing). Before the first crossing, H_t>Hstar and H_(t+1)>=H_t-m>=b. This last inequality follows from locality of the product Bayesian update; entropy need not decrease pathwise. The concave tangent inequality gives

    E[V(H_(t+1))-V(H_t) | F_t]
        <= (1/d(H_t)) E[H_(t+1)-H_t | F_t] <= -1.

Apply the inequality only before tau; after tau stop the process. Summation yields E[tau wedge k] <= V(H0), and monotone convergence gives

    U_v = (Hstar-b)/d(Hstar) + integral_Hstar^H0 1/d(s) ds.
    E[tau_greedy] <= U_v <= U_g.

This is standard variable-drift reasoning with an explicit overshoot allowance; do not claim the mathematical technique itself as novel. Numerical integration is optional, and U_g remains a simpler closed expression involving inverse binary entropy. Delayed arrivals, dependent updates and dynamics may violate the overshoot or drift assumptions; no transfer without proof.

## A03.5 — Feasibility classification

For a fixed mean-time requirement D:

- INFEASIBLE within the model: D < L, for every admissible policy.
- CERTIFIED within the model: U_v <= D, for the specified greedy policy (or any independently justified policy-specific upper bound <= D).
- INCONCLUSIVE: neither condition holds. This does not mean impossible or that the system is faulty.

The theoretical classifications use exact bounds. Floating-point calculations are illustrations, not interval-certified decisions near a boundary. If a probability requirement P(tau<=T)>=1-alpha is needed, Markov gives a conservative sufficient condition U/(T+1)<=alpha for integer T>=0; it does not convert a mean-time upper bound U<=T into a guarantee by time T. Do not add a probability claim without dedicated analysis. The first hitting time is not persistence below target.

## A03.6 — Deterministic calculation and design exercise

Companion script: A03_feasibility.py (proposed path scripts/A03_feasibility.py). It uses only Python standard library, bisection for inverse entropy, a 4096-panel left rectangle approximation to the decreasing integrand (upper Riemann sum in exact arithmetic), and numerical self-checks. Executed successfully in the assistant's working environment; user-side run pending. Checks cover inverse entropy, epsilon=0, discrete convexity and bound ordering across budgets/targets/noise. The checks are not proofs or Monte Carlo experiments. Tables below are rounded illustrative analytical values.

N=100, H0=100, m=10, epsilon=0.1, rho=0.2; fixed eta=0.1 for original band.

| Hstar | Necessary L | Fixed band U | Optimized band U | Greedy U_g | Variable-drift U_v |
|---:|---:|---:|---:|---:|---:|
| 5 | 22.36 | unavailable | unavailable | 889.03 | 144.06 |
| 20 | 18.83 | unavailable | 278.99 | 151.44 | 62.31 |
| 40 | 14.12 | unavailable | 61.37 | 50.39 | 31.06 |
| 51.678599 | 11.38 | 34.54 | 34.54 | 30.66 | 21.95 |
| 60 | 9.42 | 29.61 | 23.80 | 21.90 | 17.08 |
| 80 | 4.71 | 17.77 | 9.54 | 9.25 | 8.46 |

The row at 51.678599 uses the unrounded original threshold. Its reproduced mean 16.5402 refers to the original band policy, not greedy; do not compare as matched empirical trajectories. The original v14 upper bound there is 59.21884596 slots.

Design example: independently choose Hstar=60 bits and D=20 expected slots, N=H0=100, epsilon=0.1, rho=0.2. At m=2, L=47.08, infeasible. At m=5, L=18.83 and U_v=29.78, inconclusive. At m=10, L=9.42 and U_v=17.08, certified for greedy; both fixed and optimized band bounds are inconclusive (29.61 and 23.80). At m=20, U_v=10.73; at m=30, U_v=8.61 (original fixed eta=0.1 band not applicable). This is evidence that the refinement changes a model-based assessment, not evidence that these are realistic network values or that greedy outperforms other policies in measured time. A target of 60 bits has not been justified as an operationally acceptable uncertainty level.

## A03.7 — Consequences for the revision

1. Reconsider certificate hierarchy: necessary bound, sufficient greedy floor, variable-drift refinement (if space permits), original band as comparator/alternative. No final manuscript claim until author review and prior-art check.
2. E01: compare greedy, original band, round robin and age-based under equal budgets, common initial beliefs and fixed targets; include empirical hitting-time intervals, censoring, and diagnostic correctness. Distinguish certificate validity from empirical competitiveness.
3. E02: evaluate width of feasibility bracket and decision changes against fixed targets/durations; sweep m, epsilon, rho, eta for original policy. Include equal budget and target, not shifting band thresholds. Report inconclusive regions, especially low entropy targets.
4. A04: with independent Markov flips, investigate d(H_t)-N h(q) as sufficient net drift, compare to sharper prediction-dependent bounds, and preserve distinction between hitting a target and sustained tracking. Re-derive overshoot if necessary.
5. A05: investigate failures of model assumptions; do not apply these results to misspecified posterior entropy or correlated telemetry without justification.
6. Novelty remains unresolved. Examine closely related active binary testing work and prior applications of MGL/variable drift to monitoring and sequential diagnosis. The contribution candidate is the assumption-explicit requirement assessment, not discovery of standard inequalities.

## References / reading leads

- A. D. Wyner and J. Ziv, A Theorem on the Entropy of Certain Binary Sequences and Applications: Part I, IEEE TIT 19(6), 769–772, 1973. https://doi.org/10.1109/TIT.1973.1055107
- S. Asoodeh and F. P. Calmon, Bottleneck Problems: An Information and Estimation-Theoretic View, Entropy 22(11), 1325, 2020. https://doi.org/10.3390/e22111325 (scalar MGL discussion; check author initials before bibliography insertion).
- T. Kötzing and M. S. Krejca, First-hitting times under drift, Theoretical Computer Science, 2019. https://www.sciencedirect.com/science/article/pii/S0304397519305109
- A. Chattopadhyay et al., Performance Bounds for Active Binary Testing with Information Maximization, ICML 2024. https://proceedings.mlr.press/v235/chattopadhyay24a.html (new closest-prior-art lead, abstract screened, full technical comparison pending).

No new simulations, operational parameter calibration, manuscript edits or reviewer closures. A03 is a candidate technical development and deterministic illustration, not a completed validation or publication novelty claim.
