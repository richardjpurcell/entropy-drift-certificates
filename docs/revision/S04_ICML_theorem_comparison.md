# S04 — Theorem-level comparison with Chattopadhyay et al. (ICML 2024)

Date: 2026-12-02. Revision branch synchronized at `43ae13b`; E05 results `b99e0a0`. Prior A03/A04 derivations and E00–E05 results remain unchanged. This audit supersedes the abstract-only disposition for this particular paper in S02/S03. It is not literature-wide novelty clearance or an independent proof sign-off.

## Source and reading scope

A. Chattopadhyay, B. D. Haeffele, R. Vidal, and D. Geman, *Performance Bounds for Active Binary Testing with Information Maximization*, Proceedings of ICML, PMLR 235, pp. 6346–6371, 2024. https://proceedings.mlr.press/v235/chattopadhyay24a.html. Supplied published PDF (26 pages), SHA-256 `53105aa224056a7202d934b6b9396c2cc615c5f472745dd66f219803404ba275`. Page references below are PDF page numbers (printed 1–26). Read main results and Appendix A, including the stopping-time proof in A.4. Compared with v14 section 05 source and A03/A04 audit documents and calculation code. Appendix B is the application-specific query inventory, not a separate theorem.

## 1. What the prior work establishes

| Source location | Result | Relevance |
|---|---|---|
| Sec. 3, eq. (1), Def. 3.1, pp. 3–4 | Greedy conditional-MI selection; approximately balanced available binary tests until mode-confidence stopping or test exhaustion | Greedy and balanced-test assumption already established |
| Thm. 4.1, eq. (5), p. 5; A.1.1 pp. 12–14 | Noiseless expected test-count upper bound H(Y)/h(1/2+delta) | Same constant-information/stopped-entropy accounting; not a new technique |
| Sec. 4.3, pp. 7, 14–15 | Constructed example attaining oracle bound | Prior tightness is for their test-set class, not our first-passage envelope or a noisy tightness proof |
| Lemma 5.1, p. 8; A.2.1 eq. (22), p. 16 | Under homogeneous independent BSC, MI maximization selects the true test probability closest to 1/2 | Exact overlap with scalar BSC information and ranking |
| Lemma 5.2, p. 8; A.3 eqs. (26)–(29), pp. 16–17 | Affine mapping of noisy and true test probabilities and distances from 1/2 | Exact parameter translation below |
| Thm. 5.3, eq. (9), pp. 8–9; A.4 eqs. (31)–(35), pp. 17–18 | Expected test-count bound H(Y)/[h(1/2+delta)-h(alpha)] | Same constant-gap entropy accounting under different stopping and test-set model |
| Lemma 5.4, p. 9; A.5 pp. 18–19 | Reported confidence constraint involving noise and unpredictability | Related feasibility theme; not our prediction floor or expected-duration bracket |
| Limitations, p. 9 | A priori choice of delta unresolved; independent noise assumption; confidence not explicit in bound | Direct motivation for a computable model-derived floor and fixed target |

The paper studies a fixed finite discrete Y and a finite set of binary functions corrupted by independent BSC noise (oracle case also studied). The tests can be general functions of the whole Y, not only individual coordinates; the prior need not be product-form. Tests are not assumed indefinitely repeatable; distinct statistically identical tests may be included (Sec. 5 footnote 6). Their greedy method selects one test per iteration. Section 3 explicitly allows termination when tests are exhausted, as well as mode confidence. The bound on executed tests must not be interpreted as unconditional guaranteed achievement of confidence in every finite test inventory. We do not need to challenge the published proof to distinguish our objective. The appendix correctly relates output distance to input distance by (1-2 alpha); use this identity rather than the potentially confusing wording around the range of delta in Lemma 5.2. No reliance on Lemma 5.4 for our results.

## 2. Exact mathematical overlap with v14

Write p=P(D_T(Y)=1 | history), alpha=epsilon, output probability z=epsilon+(1-2 epsilon)p. Their Appendix A.2.1 eq. (22) gives I=h(z)-h(epsilon). Our v14 section 05 uses exactly this expression for p=P(X_i=1 | F_t). For p in [eta,1-eta], set

    delta = (1-2 epsilon)(1/2-eta).

Then h(1/2+delta)-h(epsilon) = h(epsilon+(1-2 epsilon)eta)-h(epsilon), by symmetry. This is precisely v14's c_noise. Their delta is an output balance parameter, not our per-slot drift gap. Independent erasure multiplies this information by (1-rho); m distinct coordinate tests give an additive sum under the product posterior/local kernels. Both are standard conditional-information arguments. In the no-erasure, single-test case the constant-gap form H0/c_noise is identical to their Theorem 5.3 bound after the parameter translation, subject to each result's own stopping/availability assumptions. In our repeated-coordinate system the pre-hit band eligibility argument provides a sufficient way of ensuring m informative tests, rather than presuming availability as a test-set property. This distinction does not justify claiming a novel scalar MI identity, first entropy-based performance guarantee, or new greedy strategy.

Their finite test-count proof sums information over tests using the tail-sum identity; our stopped-drift proof sums conditional entropy reductions. Same underlying conservation of information about a static latent state. The stopping objectives are different: max posterior mass >= gamma (or exhaustion) versus first entry into a fixed global entropy sublevel set. They are not generally equivalent. For example H<=Hstar implies only p_max>=2^(-Hstar) without further structure, and a fixed global entropy target can leave individual services uncertain. No claim that Hstar=60 guarantees fault localization accuracy or confidence comparable to their gamma. Repeated attempts and slotted acquisition change the design problem, not the underlying entropy accounting.

## 3. A03: model-derived entropy envelope and refinements

Under a product posterior, define u_i=h(p_i), s=sum u_i, g(u)=h(epsilon+(1-2 epsilon)h_inverse(u))-h(epsilon). The inverse uses [0,1/2]. The prior paper's scalar expression is g(u_i). At least one u_i>=s/N, so for m=1 the availability of a balanced coordinate test follows directly from total entropy and their BSC ranking: delta(s)=(1-2 epsilon)(1/2-h_inverse(s/N)). This already links the prior assumption to a checkable quantity in the restricted coordinate model. Do not claim the m=1 floor as independent of their result.

For the m highest entropies, Jensen using established scalar Mrs. Gerber convexity and mean(top m)>=s/N gives the full-batch envelope

    d(s)=m(1-rho)g(s/N).

The inequality is attained instantaneously at equal marginal entropies, not necessarily along a reachable trajectory from a fixed prior. The prior paper does not state this product-coordinate, budgeted aggregate-entropy envelope, or derive availability as a function of total entropy. Its general test family is broader in other respects, so do not claim ours supersedes its results. A single fixed balance constant discards changing entropy; d(s) avoids a fixed eta. No need to invent another acquisition strategy.

For fixed 0<Hstar<H0, b=max(0,Hstar-m), dstar=d(Hstar)>0, the sequence of valid upper bounds for GREEDY is

    U_plain = H0/dstar,
    U_const = (H0-b)/dstar,
    U_var = (Hstar-b)/dstar + integral[Hstar,H0] ds/d(s).

U_plain follows the prior paper's constant-information reasoning adapted to our own model/target (not a literal evaluation of their confidence-based theorem). U_const uses a pathwise bound on the crossing overshoot. U_var applies standard variable-drift reasoning to the explicit floor. No new general drift theorem. The policy-independent necessary capacity bound L=(H0-Hstar)/[m(1-rho)(1-h(epsilon))] is standard information accounting. Together the quantities permit explicit feasible-for-GREEDY / impossible-for-any-policy / inconclusive mean-duration assessment. Neither the three-way logic nor the capacity bound alone is novel.

At N=H0=100, m=10, epsilon=.1, rho=.2, Hstar=60, D=20: h_inverse(.6)=.1461024034; delta(Hstar)=.2831180773; dstar=2.2834990605 bits/slot. L=9.416118; U_plain=43.792442; U_const=21.896221; U_var=17.081457 slots (4096-panel left rectangles, floating point). Only U_var certifies the stated expected-duration requirement among these three same-policy sufficient bounds. This example is recomputed from A03, no simulation needed. E02 frozen grid already has the stronger comparator U_const and verifies 1209 vs 1561 certifications, 352 newly certified (34.3% of 1027 previously inconclusive). The prior work did not use this grid or endpoint; these results are internal incremental improvements, not a head-to-head victory over their algorithm or theorem. Do not alter E02 frozen protocol after seeing these results.

## 4. A04: moving latent state changes the information budget

Their Y is fixed; its total information is bounded by initial entropy. In our dynamic model the observation update and state prediction concern successive states. With independent symmetric flips q, a=h(q), post-arrival entropy Hplus and next predicted entropy Hnext, the exact conditional drift is prediction injection minus current-state delivered MI. The MGL convex chord gives Hnext <= N a+(1-a)Hplus, so

    d_q(s)=(1-a)d(s)-a(N-s).

This yields a finite variable-drift upper bound when d_q(Hstar)>0, using b=max(0,Hstar-m,N a), and a pathwise impossibility when Hstar<N a and initial state has not already hit. q=0 recovers A03. The capacity lower bound still applies because symmetric prediction cannot reduce entropy. This is not obtained by merely changing the delta or alpha in Theorem 5.3. A dynamic first-passage certificate with explicit replenishment of uncertainty is not stated in the ICML source. However, symmetric transition entropy, MGL, and variable drift are established; the exact form and decision-oriented use are candidate contributions only until compared against dynamic active sensing/UoI and related drift work.

## 5. Proof recheck (internal, not independent)

A03/A04 algebra rechecked against the audit source. Essential proof obligations remain: sequential causal product posterior with fresh local kernels; exact MI under action conditioning; homogeneity for greedy ordering; MGL convexity and symmetry; nondecreasing d and d_q; for positive gap the stopped potential is nonnegative and concave on [b,N], where b accounts for the maximum one-slot entropy decrement m and prediction floor; conditional tangent inequality gives at least one unit of potential decrease before first hitting; telescope at a finite truncation, then monotone convergence. Capacity lower bound uses bounded entropy and finite E[tau] (otherwise trivial). Strict floor obstruction applies only for initially unsatisfied targets; equality not ruled out. No assertion of pathwise monotonicity or guaranteed deadline, ongoing maintenance, arbitrary dynamic model, dependence, delay, or optimal hitting-time policy. Floating point quadrature is not interval-certified. No algebraic defect identified in this recheck; independent co-author/probability review still required. E04 shadow-reference experiments address consequences of invalid assumptions, not robustness guarantees. If delay result is retained, review separately.

## 6. Disposition and manuscript hierarchy

- Withdraw novelty claims for BSC MI, greedy probability balancing, entropy band as generic informativeness idea, constant-information drift bound, general stopping-time technique, capacity bound and generic warning about correlated errors. Cite ICML Lemma 5.1/5.2 and Theorem 5.3 directly where used. Demote v14 band to baseline/brief special construction.
- Retain as bounded candidate contribution the explicit product-coordinate entropy-dependent top-m floor, its target-specific overshoot/variable-drift refinement and their use to make fixed expected-duration requirement assessments. E02 same-policy comparison is the appropriate evidence. These are mathematically natural combinations of known results, not automatically sufficient novelty.
- Retain the prediction-aware extension as a separate candidate; E03/E05 distinguish useful, inconclusive and unreachable regions. Need full comparison with Chen/Liew/Shao and Chen/Liew (UoI), Rish (active diagnosis), and sequential/parallel testing and controlled sensing. Do not claim first entropy scheduling or first dynamic entropy bound. A bounded bibliographic search did not settle equivalence; no absence claim.
- Retain model-validity and design evaluation as supporting systems evidence; ICML p. 9 already identifies conditional noise dependence as a limitation. Distinct measured simulation consequences do not establish discovery of that limitation. E03/E04 isolate inference differences under same histories. E05 ties bounds to management configuration choices; all are model-based, not field-calibrated.
- Confidence/entropy target distinction is substantive and a limitation: justify illustrative global targets, no accuracy or SLA guarantee. A finite diagnostic phase rather than perpetual monitoring is the defensible certified objective. Long-run belief quality remains separate evaluation.

Gate: pass this paper-specific comparison with major narrowing of claimed novelty. Do not abandon the revision solely on this source. The central contribution survives as a plausible restricted-model extension/application, not a confirmed novel theorem. Remaining gates: independent proof review, theorem-level dynamic and diagnostic prior-art comparison, relevant TNSM literature, operational calibration disposition. No further broad simulations, no manuscript edits, no reviewer closure. Keep the evidence/claim ledger provisional until these gates receive recorded dispositions.
