# S05 — Mathematical review packet: fixed diagnostic requirement certificates

Date: 2026-12-02. Research branch: `tnsm-round01-revision`, reference commit `11d57bb` (before this packet). Status: internally reconstructed candidate proofs; independent review requested, not yet obtained. This packet consolidates A01, A03, A04 and the S04 attribution audits; it does not replace experimental records or assert publication priority.

## 1. Question and review scope

For a matched probabilistic monitor with a fixed target of residual uncertainty and an expected diagnostic-duration requirement, can the acquisition budget and channel/state parameters establish impossibility or sufficiency? Review the two model-specific drift envelopes and their conversion to a fixed-target certificate. Standard information identities, channel capacity, Mrs. Gerber's lemma (MGL), greedy selection and variable-drift stopping theory are foundations, not claimed innovations. No optimal-policy, operational calibration, general-dependence, delay or hard-deadline claim is made.

## 2. Model, filtration and notation

- N >= 1 components, state X_t in {0,1}^N at slot t; initial distribution is a specified product of Bernoulli probabilities. Initial entropy H_0 is deterministic. All logarithms in entropy are base 2; h(p) is binary entropy, h(0)=h(1)=0, and h^{-1} is the inverse restricted to [0,1/2].
- Let F_t be the manager's pre-acquisition information, including past actions, received reports and known erasures, and any policy randomness already revealed. The initial product assumption is conditional on the initial information. An action A_t of at most m distinct coordinates, 1 <= m <= N, is F_t-measurable (or chosen with fresh independent randomization revealed before acquisition; enlarge F_t accordingly). No access to latent state or unobserved outcomes. The fresh randomization carries no additional state information conditional on the previous history.
- Each attempted coordinate i produces Z_{t,i}=X_{t,i} XOR E_{t,i}, with fresh Bernoulli(epsilon) error, 0 <= epsilon < 1/2. Its delivery indicator S_{t,i} is fresh Bernoulli(1-rho), 0 <= rho < 1. The received symbol R_{t,i} is Z_{t,i} when delivered and an explicit erasure otherwise. The manager knows the attempted set and observes the erasure status at slot end. Conditional on the current state, history and action, the fresh error and delivery variables have the stated independent laws, across coordinates, slots and mechanisms; independent of state and policy randomness. There are no delayed reports, duplicates or interventions during a diagnostic episode.
- After observing R_t on A_t, update the posterior for X_t. Then X_{t+1,i}=X_{t,i} XOR B_{t,i} with independent fresh Bernoulli(q) flips, 0 <= q <= 1/2. Flips are independent of past and current information, including reports and selection. q=0 is static. The manager knows the correct model. Define F_{t+1} by adding the received history and any next independent policy randomization, not the hidden flips.
- p_{t,i}=P(X_{t,i}=1 | F_t), p^+_{t,i}=P(X_{t,i}=1 | F_t,R_t). The entropy of each realized conditional distribution is a random variable, H_t=sum_i h(p_{t,i}) before acquisition and H_t^+=sum_i h(p^+_{t,i}) after receipt. Do not confuse these with the unconditional average conditional entropy notation H(X_t|F_t)=E H_t. Conditional information I_t below denotes a history-specific value, not a global average. Entropies equal joint posterior entropy only under the factorization proved below.
- Fix K=Hstar with 0 < K < H_0 <= N and D >= 0 finite, independent of the policy and observed outcomes. Define tau=inf{t>=0:H_t<=K}, with inf empty set=infinity. This is an F_t stopping time at pre-acquisition epochs. The requirement is E tau <= D (slots). If H_0<=K, tau=0, outside the nontrivial theorem. No guaranteed deadline, sustained target, or guarantee on particular components is implied.

## 3. Lemma P1 — Product filtering under causal local acquisition

**Statement.** Under Section 2, the pre-acquisition and post-arrival conditional distributions are product-form at every slot, almost surely.

**Proof.** Induct on time from the stipulated initial posterior. On any positive-probability realized discrete observation/action history (or almost surely via regular conditional probabilities for external randomization), A_t is known. Its choice introduces no additional state likelihood once the history and independent policy randomness are conditioned on. The fresh observation kernel for the selected coordinates is the product of local likelihoods L_i(r_i|x_i), with L_i(erasure|x_i)=rho and L_i(z|x_i)=(1-rho) P(x_i XOR E_i=z). Multiplying the product prior by this product and normalizing factor by factor gives a product posterior. Unqueried and erased coordinates retain their marginals; queried delivered coordinates use the usual local Bayes update. Zero-probability histories are excluded. Independent Markov prediction multiplies local transition kernels, giving p_{t+1,i}=q+(1-2q)p^+_{t,i}; the product structure is preserved. Adding fresh independent policy randomness leaves the posterior unchanged. QED.

**Review issue.** Conditioning instead on a complete future adaptive action sequence can reveal information about earlier observations; do not use that conditioning to assert product form. Nor is independence of observations unconditional on the latent state assumed. Dependence or state-dependent erasures invalidate the factorization/local-update argument in general. A05/E04 include examples, not a general theorem for such models.

## 4. Lemma P2 — Conditional information and a sharp aggregate floor

At a realized F_t history, an attempted coordinate contributes conditional mutual information

    I_t(X_i;R_i) = (1-rho) [h(epsilon+(1-2epsilon)p_i)-h(epsilon)].

To see this, use I(X_i;S_i,Z_i when S_i=1)=I(X_i;S_i)+P(S_i=1)I(X_i;Z_i|S_i=1). The first term vanishes and delivery is independent of X_i and E_i. The BSC output has probability epsilon+(1-2epsilon)p_i; its conditional entropy given X_i is h(epsilon). Product filtering and the product observation kernel make the joint information the sum over selected coordinates. The history-specific information identity is therefore

    E[H_t-H_t^+ | F_t] = (1-rho) sum_{i in A_t} g(h(p_{t,i})),
    g(u)=h(epsilon+(1-2epsilon)h^{-1}(u))-h(epsilon).

Symmetry makes this expression independent of the inverse-entropy branch. The formula is established BSC information (cf. Chattopadhyay et al., eq. 22), with standard independent-erasure scaling and additivity. The capacity per attempted report is C=(1-rho)(1-h(epsilon)), an upper bound, since h<=1. Thus every admissible policy has E[H_t-H_t^+|F_t]<=m C.

**Aggregate floor.** Scalar MGL establishes convexity on [0,1] of u -> h(epsilon+(1-2epsilon)h^{-1}(u)). Subtracting h(epsilon) preserves convexity. Monotonicity follows from both h and its restricted inverse increasing on their relevant ranges. Hence g is nonnegative, strictly increasing for epsilon<1/2, positive for u>0, and g(0)=0. GREEDY queries exactly the m largest marginal entropies; because the channel is homogeneous, this maximizes immediate conditional information. Order u_(1)>=...>=u_(N), s=sum u_i. By top-m averaging and Jensen,

    (1-rho) sum_{j=1}^m g(u_(j))
      >= m(1-rho) g((sum_{j=1}^m u_(j))/m)
      >= m(1-rho) g(s/N) = d(s).

Equality is attained for every s in [0,N] by a product distribution with all marginal entropies s/N. Thus d(s) is the sharp uniform *one-step* lower envelope for immediate information under exact GREEDY over all product distributions of total entropy s. No claim of reachability of the equality case from a particular prior, of sharp time bounds, or of optimality for the stopping objective. Since conditional information cannot exceed entropy, 0<=d(s)<=s; alternatively g(u)<=u by the scalar information identity. For epsilon=0, d(s)=m(1-rho)s/N. QED.

**Reviewer focus:** Is the top-m MGL specialization correctly derived and attributed? Are there existing equivalent envelopes? The literature audits S04 establish substantial overlap with the scalar formula and conventional test ranking, not priority for this aggregate specialization.

## 5. Lemma P3 — Prediction-aware envelope and obstruction

Let a=h(q). For any post-arrival marginal entropy u, the predicted entropy is f_q(u)=h(q+(1-2q)h^{-1}(u)). Prediction cannot decrease entropy: for p in [0,1/2], the transition moves p toward 1/2, and symmetry covers the other half. The image lies in [q,1-q], so each predicted entropy is at least a. MGL convexity and f_q(0)=a, f_q(1)=1 imply the *upper* chord bound f_q(u)<=a+(1-a)u, not a lower bound. Therefore

    H_{t+1} >= H_t^+,
    H_{t+1} >= N a,
    H_{t+1} <= N a+(1-a)H_t^+.

Using P2 and the nonnegative coefficient 1-a,

    E[H_t-H_{t+1}|F_t] >= (1-a)d(H_t)-a(N-H_t) = d_q(H_t)

for GREEDY. It follows for all policies from prediction nondecrease and P2 that E[H_t-H_{t+1}|F_t]<=m C. d_q is continuous and increasing on [0,N] (strict under the stated model); d_0=d. Since d(s)<=s, d_q(s)<=s-Na. Compared with the coarse envelope d(s)-Na, the improvement is a(s-d(s))>=0. This is not a proof of sharpness of the dynamic envelope. The observation policy is still an immediate-information maximizer, not claimed optimal after prediction.

For 0<K<N, d_q(K)>0 iff a<d(K)/(N-K+d(K)); equivalently q<h^{-1}(d(K)/(N-K+d(K))). This is the positive-gap boundary, not a necessary condition for attainability or for satisfying D. If H_0>K and K<Na, tau=infinity for every policy because all t>=1 have H_t>=Na. Equality K=Na is not settled by this argument. At q=1/2, H_t=N for t>=1, and every nontrivial target K<N is unreachable. QED.

## 6. Theorem P4 — Necessary mean-time bound

For any causal admissible policy and any q in the specified range,

    E tau >= L = (H_0-K)/(m C).

Proof: for finite integer k, tau_k=min(tau,k), and {tau>t} is F_t-measurable. The finite telescoping identity gives

    H_0-E H_{tau_k}
      = sum_{t=0}^{k-1} E[1_{tau>t}(H_t-H_{t+1})]
      <= m C sum_{t=0}^{k-1} P(tau>t) = m C E tau_k.

If E tau=infinity, the claim is immediate. Otherwise tau is finite almost surely, H_{tau_k}->H_tau almost surely, and 0<=H_t<=N allows dominated convergence. Monotone convergence for tau_k and H_tau<=K yield the result. No monotonic sample paths, independence of tau and observations, or optional-stopping integrability assumption is needed. QED. This rate argument is established in active sequential testing (Naghshvar and Javidi, Sec. 4.1); the present expression specializes it.

## 7. Theorem P5 — Sufficient fixed-target mean-time bound

Assume d_q(K)>0 and define b=max(0,K-m,Na). For exact GREEDY,

    E tau <= U_q = (K-b)/d_q(K) + integral_K^{H_0} ds/d_q(s)
          <= U_const = (H_0-b)/d_q(K).

**Proof.** A local Bayesian update can change at most m marginal entropies, each in [0,1], so H_t^+>=H_t-m pathwise. Prediction does not reduce entropy, and H_{t+1}>=Na. Before crossing (H_t>K), both H_t and H_{t+1} therefore lie in [b,N]; d_q(K)<=K-Na implies b<K under the positive-gap condition (also m>=1, K>0). The same interval contains every stopped value H_{tau_k}. Define V(s)=integral_b^s dv/d_q(max(v,K)). This is finite, nonnegative, increasing and concave on [b,N], since the integrand is positive, continuous and nonincreasing. For H_t>K its derivative is 1/d_q(H_t). The tangent inequality applies to arbitrary upward or downward jumps, giving

    E[V(H_{t+1})-V(H_t)|F_t] <= E[H_{t+1}-H_t|F_t]/d_q(H_t) <= -1

on {tau>t}. Multiply by its indicator, telescope up to tau_k, use V>=0: E tau_k<=V(H_0). Monotone convergence yields E tau<=V(H_0)<infinity, which itself proves almost sure finite attainment. Evaluating V(H_0) gives U_q. The integral is at most (H_0-K)/d_q(K), yielding U_const. q=0 recovers A03 with b=max(0,K-m). QED.

This is an instance of established variable-drift theory (Kötzing and Krejca, 2019, Theorem 10); the self-contained proof avoids relying on a potentially different target/stopping convention in the reference. The overshoot term is essential: integrating only from K to H_0 ignores the possible jump below K. Neither H_t nor V(H_t) is assumed pathwise decreasing. Drift is only required before first passage, not after it.

## 8. Corollary P6 — Operational classification and comparator

For a nontrivial requirement, first check K<Na (unreachable); otherwise D<L excludes every admissible policy. If d_q(K)>0 and U_q<=D, the specified exact GREEDY policy satisfies the model-based expected-time requirement. Otherwise return inconclusive. The proof implies L<=E tau_GREEDY<=U_q whenever the upper bound exists. Unreachable is a specific form of infeasibility. No positive drift or an upper bound above D does not establish infeasibility. The minimum certified budget among a tested set is not the minimum feasible or cost-optimal budget. Markov's inequality gives only the conservative P(tau>T)<=U_q/(T+1) for integer T>=0 (cap at one), not a hard deadline guarantee. A crossing may be followed by increasing entropy.

Static comparator: for 0<eta<1/2, band eligibility is p in [eta,1-eta]. If fewer than m are eligible, H_t<=(m-1)+(N-m+1)h(eta); hence H_t>K with K at least this threshold ensures m eligible. Band-first selection then gives a constant information gap m(1-rho)g(h(eta)). The original H_0/gap bound and overshoot-adjusted (H_0-b)/gap apply to the static model with the corresponding assumptions. Optimize the sufficient gap by setting h(eta)=(K-m+1)/(N-m+1) if K>m-1; otherwise unavailable. This optimizes the bound, not the policy. The E02 fixed-target comparators retain their recorded definitions; no changes to E00-E05. Do not transfer the static band result to evolving states without a separate derivation.

## 9. Interpretation and non-transfer conditions

For a matched posterior, conditional expected componentwise MAP Hamming error R=sum_i min(p_i,1-p_i)<=sum_i h(p_i)/2=H_t/2, by the two chords of binary entropy. Expected marginal log loss is H_t/N bits/component. For a misspecified marginal estimate r_i, expected log loss is h(p_i)+D_KL(Bern(p_i)||Bern(r_i)); the entropy of the estimator is not that score. These are standard identities. Under dependence, use the sum of marginal entropies for the Hamming/log-loss interpretations, not the joint entropy. No claim of all-component correctness or service acceptance; e.g. K=60 at N=100 implies only a conservative upper bound of 30 expected errors at crossing. Requirements need external justification; S06 must distinguish parameter calibration from choice of target. Delays, correlated reports/loss, dependent components, unknown or asymmetric evolution, adaptive interventions and incorrect priors are outside P1-P6. The v14 on-time-delay argument is not included in this retained certificate; any delay claim requires separate proof with generation/arrival histories and assumptions. Keep model-validity experiments as boundaries, not validation of these extensions.

## 10. Numerical verification and implementation boundary

Re-executed the existing `A03_feasibility.py` and `A04_dynamic_feasibility.py` in the review environment on 2026-12-02. Both passed; A04 enumerated 15,552 one-slot cases. These are finite checks, not mathematical or independent review. No new Monte Carlo experiment is necessary.

For N=H_0=100, m=10, epsilon=.1, rho=.2, K=60: L=9.416118; d(K)=2.283499; static U_const=21.896221, U_0=17.081457. For q=.003, d_q(K)=1.037656, U_q=27.646994. For q=.01, d_q(K)<0 (inconclusive absent another obstruction); q=.15 gives Na=60.984030 (unreachable). At D=20 the static refinement changes the assessment relative to its same-policy constant bound. The positive-gap q boundary at K=60 is approximately .00614813, not a maximum admissible rate in practice. E02/E03 reproduce these calculations. Values rounded for presentation; use exact mathematics for classifications.

The analytic scripts use 4096 left rectangles for the decreasing reciprocal integrand. In exact arithmetic this upper-approximates the integral. Ordinary binary floating-point inverse entropy, logarithms, summation and gap checks are not directed-rounded interval arithmetic. E02 uses a 1e-8-slot classification tolerance; A04 uses a 1e-12 positive-gap numerical guard. Do not represent these as formally validated floating-point bounds. No near-equality cells were flagged in E02; that is a numerical observation, not proof of robust classification for arbitrary inputs.

The theorem assumes exact top-m ranking; the E00-E05 `core.py` ranks absolute natural log odds rounded to 12 decimal places for deterministic numerical ties and permits 1e-12 tolerance on band endpoints. This is a numerical implementation of the policy, not literal exact maximization on all real inputs. For insight only, if exact real log odds are rounded to nearest multiples of w=1e-12 and the ranking is otherwise exact, any inverted selected/unselected pair differs by at most w. Write z=|log(p/(1-p))|, p=1/(1+exp(z)), r=epsilon+(1-2epsilon)p. The derivative magnitude of h(r) with respect to z is <= z p(1-p)/ln(2) <= 1/(e ln(2)), because r>=p, r<=1/2, and p(1-p)<=exp(-z). Match missed ideal top-m members to replacement members; at most m pairs. Thus immediate-information loss due solely to ideal rounding is <= m(1-rho)w/(e ln(2)) (about 4.25e-12 bits/slot at m=10,rho=.2). This is *not* a bound on all floating-point filtering errors. For a mathematically specified approximate ranking with a proven error bound e0, the proofs would use d(s)-e0 (and d_q(s)-(1-a)e0) whenever the corrected gap is positive. No such implementation-level certificate is asserted here; the actual simulations remain numerical evidence. Exact BAND theorem likewise excludes tolerance-induced boundary violations. No change to existing code or numerical outputs is proposed.

## 11. Independent reviewer checklist

Return one of PASS / CORRECTION REQUIRED / OUTSIDE REVIEW for each item; identify equation/section and a counterexample or correction if possible. A PASS concerns validity under the stated model, not novelty or publication acceptance.

| ID | Review item | Disposition (reviewer) |
|---|---|---|
| P1 | Filtration, causal actions, independent randomization and product filtering | Pending |
| P2a | BSC-erasure conditional information, capacity and additivity | Pending |
| P2b | Scalar MGL direction, top-m ordering, sharp instantaneous envelope | Pending |
| P3a | Symmetric prediction chord, conditional drift and capacity ceiling | Pending |
| P3b | Positive-gap boundary and unreachable-target obstruction | Pending |
| P4 | Stopped lower bound, finite/infinite expectations, convergence | Pending |
| P5 | Overshoot interval, tangent inequality, stopping and convergence | Pending |
| P6 | Classification logic, expected-time vs probability, static comparators | Pending |
| P7 | Matched entropy interpretation and exclusions | Pending |
| P8 | Numerical implementation qualification; no unverified transfer to delay or approximate filters | Pending |

Suggested edge checks: N=m=1; m=N; epsilon=0; rho=0; q=0 and q=1/2; degenerate individual priors; target immediately satisfied; target just below, at and above Na; d_q(K)=0; a posterior entropy increase after a conflicting noisy report; randomized adaptive selection with independent randomness. Excluded channel limits epsilon=1/2 and rho=1 have C=0 and no informative observations, so the finite lower-bound division is inapplicable. Zero target is excluded: with epsilon>0, nondegenerate static marginal priors cannot be collapsed to zero in finitely many observations. Independent review should challenge assumptions, not simply compare simulations with a bound.

## 12. Attribution and scope disposition

Foundations and closest sources (see S04 audits for details):

- A. D. Wyner and J. Ziv, *A Theorem on the Entropy of Certain Binary Sequences and Applications: Part I*, IEEE TIT 19(6), 769–772, 1973. https://doi.org/10.1109/TIT.1973.1055107 (scalar MGL convexity).
- A. Chattopadhyay, B. D. Haeffele, R. Vidal and D. Geman, *Performance Bounds for Active Binary Testing with Information Maximization*, ICML, PMLR 235, 6346–6371, 2024. https://proceedings.mlr.press/v235/chattopadhyay24a.html (eq. 22, Lemma 5.1, Theorem 5.3; exact scalar overlap).
- M. Naghshvar and T. Javidi, *Active Sequential Hypothesis Testing*, Annals of Statistics, 2013. https://arxiv.org/abs/1203.4626 (Sec. 4.1 information-rate lower-bound reasoning).
- T. Kötzing and M. S. Krejca, *First-hitting times under drift*, TCS 796, 51–69, 2019. https://doi.org/10.1016/j.tcs.2019.08.021 (standard variable-drift result).
- G. Chen, S. C. Liew and Y. Shao, *Uncertainty-of-Information Scheduling: A Restless Multiarmed Bandit Framework*, IEEE TIT, 2022. https://arxiv.org/abs/2102.06384; Chen and Liew, *An Index Policy for Minimizing the Uncertainty-of-Information of Markov Sources*, IEEE TIT, 2024. https://arxiv.org/abs/2212.02752 (established evolving-state uncertainty scheduling; preprint references reviewed).

The S04 comparison with Wang and Ying (2020) and Rish et al. (2002/2005) also establishes substantial model and diagnostic overlap. Bibliographic details and publisher numbering should be verified during reconstruction. Candidate contribution is the model-specific aggregate and prediction-aware envelope construction and its fixed-requirement assessment, not discovery of a general information or drift principle. An independent mathematical review and operational calibration disposition remain open. No reviewer comment is closed by this packet; no manuscript change or new simulation is included.
