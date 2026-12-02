# A04 — Dynamic-state diagnostic feasibility

Date: 2026-12-02
Baseline: c449a2c; A01: a1ef117; A02: f1ddad9; A03: 27f4d16.
Status: candidate proof and deterministic checks; independent proof review, simulation, novelty comparison and calibration pending.

## 1. Model and timing

Extend A03 to independent symmetric binary Markov components. Given X_t, let X_(t+1)(i)=X_t(i) XOR B_t(i), where B_t(i) are fresh independent Bernoulli(q), 0<=q<=1/2, independent of all current and past state, reporting, delivery and policy randomization (except the state dependence of X_(t+1) through X_t). The manager knows q and the homogeneous reporting model and performs exact filtering. The initial posterior is product-form; the causal local observation update and independent prediction preserve that form. There is no delay. At most m distinct components are queried each slot. Define H_t before acquisition, H_t^+ immediately after receipt and Bayesian update about X_t, and H_(t+1) after prediction to X_(t+1). Target 0<Hstar<H0<=N is fixed and applies to pre-acquisition entropy, not post-arrival entropy. H0 is fixed. Let tau=inf{t>=0:H_t<=Hstar}. No claim about continued maintenance after first hitting, exact diagnosis, or probability of deadline success.

The exact expected drift decomposition is

    E[H_(t+1)-H_t | F_t]
      = E[H_(t+1)-H_t^+ | F_t] - I_t(X_t; Y_t^arr | a_t).

With a posterior marginal p after update, the next prior is q+(1-2q)p. Prediction increases or preserves its entropy (q<=1/2). The entropy increase is at most h(q), from H(X XOR B)<=H(X,B)=H(X)+H(B). Hence the coarse sufficient gap for A03 greedy acquisition is d(s)-N h(q), where

    d(s)=m(1-rho)g_epsilon(s/N),
    g_epsilon(u)=h(epsilon+(1-2 epsilon)h_inverse(u))-h(epsilon).

This coarse gap ignores the existing uncertainty of each component and is often excessively conservative.

## 2. Stronger prediction-aware gap

Let a=h(q) and f_q(u)=h(q+(1-2q)h_inverse(u)). By the scalar convexity in Mrs. Gerber's lemma (same established result used in A03), f_q is convex, f_q(0)=a, f_q(1)=1. Its endpoint chord is an upper bound:

    f_q(u) <= a+(1-a)u,  0<=u<=1.

By symmetry the formula holds for either branch of the marginal probability at entropy u. Applying it to every post-arrival marginal and summing gives the pathwise prediction bound

    H_(t+1) <= N a+(1-a)H_t^+.

A03 greedy polling still maximizes immediate conditional information about X_t under homogeneous BSC and erasure channels. Its expected post-arrival entropy is at most H_t-d(H_t). It is not claimed optimal for predicted entropy, long-run UoI, or hitting time. Combining the two inequalities yields

    E[H_t-H_(t+1) | F_t] >= d_q(H_t),
    d_q(s)=(1-a)d(s)-a(N-s).

This improves the coarse gap by a(s-d(s))>=0, since d(s)<=s (e.g. the equal-entropy configuration attains d(s) and cannot remove more than its current entropy). The gap is nondecreasing in s and strictly increasing for the stated nondegenerate channels. For q=0, d_q=d; for q=1/2, d_q(s)=s-N. Positive gap is sufficient, not necessary, for negative expected drift. The chord bound need not be sharp.

For a fixed positive target, d_q(Hstar)>0 exactly when

    h(q) < d(Hstar)/(N-Hstar+d(Hstar)),
    q < q_cert = h_inverse(d(Hstar)/(N-Hstar+d(Hstar))).

This is the boundary of this sufficient test, not the physical maximum tolerable transition rate. The requirement for a specified mean duration D is stronger than positivity of the gap.

## 3. Necessary and sufficient hitting-time bounds

Prediction cannot decrease entropy under this symmetric transition model. The per-slot conditional expected entropy decrease is therefore at most m(1-rho)(1-h(epsilon)), for every admissible policy. The A03 stopped capacity argument remains valid:

    L=(H0-Hstar)/(m(1-rho)(1-h(epsilon))) <= E[tau].

This bound is not necessarily tight with dynamics. A separate pathwise obstruction holds: every predicted marginal has probability in [q,1-q], so H_t>=N h(q) for t>=1. If Hstar<N h(q), and H0>Hstar, tau=infinity for every policy. Equality is not classified as unreachable by this argument.

Local no-delay observations change at most m marginal entropies by at most one bit each, and prediction never decreases entropy. Therefore H_(t+1)>=H_t-m. Before crossing, H_(t+1)>=b=max(0,Hstar-m,N h(q)). If d_q(Hstar)>0 then b<=Hstar (indeed d_q(s)<=s-N h(q)); no certificate is issued below the floor.

Define V(s)=integral_b^s 1/d_q(max(v,Hstar)) dv on [b,N]. When d_q(Hstar)>0 this is nonnegative, increasing and concave. Before tau, the tangent inequality and drift gap give E[V(H_(t+1))-V(H_t)|F_t]<=-1. Stop at tau, telescope at a finite horizon, then use monotone convergence. The resulting policy-specific bound is

    U_q=(Hstar-b)/d_q(Hstar)+integral_Hstar^H0 1/d_q(s) ds,
    E[tau_greedy]<=U_q<infinity.

The first term accounts for bounded overshoot. A simpler constant-gap bound is (H0-b)/d_q(Hstar). Both recover A03 at q=0. If d_q(Hstar)<=0 the sufficient result is unavailable, not a proof of infeasibility. If D<L or target is below the prediction floor, the requirement is infeasible under this model; if D>=U_q it is certified for the specified policy; otherwise inconclusive. Expected duration is not a guaranteed deadline.

## 4. Deterministic analytical results

Synthetic settings N=H0=100, m=10, epsilon=.1, rho=.2, Hstar=60. Units: q is probability per component per slot; gaps in bits per slot; floors in bits; time bounds in slots. D=20 for illustration only.

| q | Prediction floor | Coarse gap | Chord gap | Lower | Upper | Assessment for D=20 |
|---:|---:|---:|---:|---:|---:|---|
| 0 | 0 | 2.283499 | 2.283499 | 9.416118 | 17.081457 | Certified |
| .0005 | .620406 | 1.663093 | 2.021170 | 9.416118 | 18.407049 | Certified |
| .001 | 1.140776 | 1.142723 | 1.801139 | 9.416118 | 19.748853 | Certified |
| .002 | 2.081407 | .202092 | 1.403407 | 9.416118 | 22.990665 | Inconclusive |
| .003 | 2.946405 | -.662906 | 1.037656 | 9.416118 | 27.646994 | Inconclusive |
| .005 | 4.541469 | -2.257970 | .363207 | 9.416118 | 53.928693 | Inconclusive |
| .01 | 8.079314 | -5.795815 | -1.132717 | 9.416118 | unavailable | Inconclusive |
| .02 | 14.144054 | -11.860555 | -3.697102 | 9.416118 | unavailable | Inconclusive |
| .15 | 60.984030 | -58.700531 | -23.502683 | infinity | infinity | Unreachable target |

For Hstar=60 the coarse positive-gap limit is q<.00222749; the chord test extends it to q<.00614813 (approximately 2.76 times the transition probability). This is not a claim about empirically achievable rates. A positive gap alone does not certify D=20.

| Hstar | Coarse q limit | Chord q limit |
|---:|---:|---:|
| 5 | .00007419 | .00007842 |
| 20 | .00047626 | .00060813 |
| 40 | .00125351 | .00220396 |
| 60 | .00222749 | .00614813 |
| 80 | .00335734 | .01965822 |

The sufficient region contracts for stricter targets. These values are not operational parameter estimates. Under the model Nq is the expected number of component flips per slot, not the probability of at least one flip or the duration of a physical event. Relating q to seconds requires an explicit sampling interval and justified transition model.

## 5. Reproduction and checks

Run `python scripts/A04_dynamic_feasibility.py` beside `scripts/A03_feasibility.py`. Only standard library dependencies. The script enumerates all possible erasure and report outcomes for three components on a fixed grid of initial probabilities, budgets, noise, loss and transition parameters (15,552 cases); it checks the expected drift lower bound, capacity upper bound, pathwise prediction floor and overshoot, and probability normalization. It checks q=0 recovery of A03 at four targets, root residuals and unreachable/no-gap examples. These checks passed in the assistant environment. This is finite-grid enumeration, not proof or Monte Carlo. Left rectangle quadrature upper-approximates the integral in exact arithmetic; floating-point values are not interval-certified. A conservative near-zero gap guard is used. Do not use rounded boundary values for exact feasibility decisions.

## 6. Implications and boundaries

- R1's objection is substantive: the static model is a special case of an evolving-state diagnostic model. Retain static diagnosis as a persistent-fault approximation, not a general model of networks.
- Symmetric flips, known transition law, independent components and channels, no delay and exact Bayesian beliefs are still restrictive. Asymmetric failure/repair, shared faults, correlated noise, unknown dynamics and delayed telemetry are not certified here. Entropy under a wrong model can be misleading. Do not silently use the symmetric overshoot or prediction bound with asymmetric transitions.
- Preserve distinction between first hitting and steady-state tracking. Evaluate fixed-target first passage (with censoring), finite-horizon entropy and accuracy, and optionally post-hit evolution as a separate outcome.
- Design matched experiments spanning q=0, finite-bound, no-positive-gap and unreachable cases; compare policies under the same transition model and budgets. Include a misspecified static manager as a separate estimator condition. Do not equate failure to certify with failure to monitor.
- Chen, Liew and Shao (2022), Uncertainty-of-Information Scheduling: A Restless Multiarmed Bandit Framework (https://arxiv.org/abs/2102.06384), and Chen and Liew (2024), An Index Policy for Minimizing the Uncertainty-of-Information of Markov Sources (https://arxiv.org/abs/2212.02752), already study entropy-based scheduling of evolving sources. Compare finite-target impairment-aware guarantees against their actual results before asserting novelty. Standard MGL convexity and drift arguments are not new. See A03 for MGL/variable-drift sources.
- Retain no-delay for the new dynamic result; do not extend the v14 on-time argument to evolving states without a separate proof. No manuscript changes or operational validation performed.
