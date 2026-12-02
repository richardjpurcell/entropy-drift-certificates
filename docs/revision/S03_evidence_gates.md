# S03 — Evidence gates before manuscript reconstruction

Date: 2026-12-02. Follow-up to completed E00-E05. The remaining work is to establish defensible scope, not generate another broad simulation grid. This is a provisional gate register, not a closed audit.

## Calibration: bounded metadata screen

The following source records were screened on 2026-12-02. They support the practical diagnosis setting but do not establish the joined attempt/generation/arrival/state evidence needed to estimate the model parameters. No raw dataset files downloaded or analyzed in this screen.

| Candidate | What the available description establishes | Evidence gap |
|---|---|---|
| SOFI v2, DOI 10.17632/tc6ysmh5j8.2, https://data.mendeley.com/datasets/tc6ysmh5j8/2; paper DOI 10.1016/j.comnet.2022.109233 | 12971 instances, 34 attributes, network-level healthy/faulty label, ~649 hours with ~10 hours of induced faults | Network-level labels and receiver-collected metrics do not identify per-service latent states, attempted probe denominators, generated outcomes before transport or conditional loss. |
| RCAEval (WWW 2025), https://huggingface.co/datasets/phamquiluan/RCAEval | Dataset description: 735 injected failure cases, three microservice systems, metrics/logs/traces; root-cause service and fault label encoded in cases | Injection target is not an independent acceptance-state label for every service/slot. Source description does not establish matched attempts and pre-delivery reports. |
| OpenStack-RCA-Bench, DOI 10.1145/3832783.3834650 | Abstract: 64 incidents, 37 services; controlled injection and log collection, metadata-based root cause | No joined attempted diagnostic tests, generated binary outcomes and arrivals established by abstract. No natural transition rate inferred from fault injection. |

Retain SOFI and earlier operational sources for motivation; these newer sources can inform the related-work review if their full papers support the intended statements. Do not claim dataset-wide absence of fields based on metadata alone; no candidate has yet demonstrated the required join. No natural epsilon, rho or q estimates obtained. The timing and low-loss sensitivity anchors in S02 remain documentation/literature-informed, not direct calibration. Do not relabel synthetic settings as measurements.

## Calibration decision

A bounded trace inspection is preferable to a new large testbed. For any candidate raw dataset, require four joinable evidence streams: (1) independently assessed state for the same component/time, (2) attempted test IDs and times, (3) locally generated binary result including undelivered reports, (4) receiver arrival/cutoff record. If absent, no calibration of the corresponding mechanism. Estimate conditional FP/FN separately, arrival conditional on state/outcome, transition frequencies by preceding state and timing, dependence and uncertainty. A root-cause label is not necessarily the state variable. A missing record is not necessarily erasure. Do not infer transition rates from injected schedules.

If a short controlled service-probe run is feasible with these four logs, it can demonstrate the mapping and report setup-specific measured values, with denominators and uncertainty; deliberately injected impairments are controlled settings, not natural rates. A localhost or synthetic UDP loop alone cannot establish deployment calibration. If no independently labeled data is available, state the calibration limitation explicitly and accept that the real-parameter reviewer request is only partly addressed. Do not add another broad simulator study to compensate.

## Closest-work gate

The ICML 2024 paper by Chattopadhyay, Haeffele, Vidal and Geman, *Performance Bounds for Active Binary Testing with Information Maximization*, PMLR 235:6346-6371, https://proceedings.mlr.press/v235/chattopadhyay24a.html, remains a priority threat to the novelty claim. Publisher abstract verified: greedy InfoMax, near-balanced available binary tests, BSC extension and expected test-count guarantees for confidence-based prediction. A cached anonymous ICLR submission with the same title was found (https://openreview.net/pdf?id=qcigbR1UYA); this is not verified as the final version. Published PDF and final OpenReview PDF could not be retrieved; screenshot of cached submission redirected to verification. Obtain the published PDF locally and compare exact theorem statements and assumptions before asserting novelty. Do not claim first entropy-based or noisy InfoMax stopping bound. Compare Rish, Chen/Liew/Shao, Chen/Liew, Naghshvar/Javidi, and relevant TNSM work; verify bibliographic metadata and theorem endpoints. No comprehensive literature clearance in this screen.

## Independent mathematical review and manuscript decision

Prioritize A03/A04: product posterior under causal selection; BSC capacity and conditional MI; MGL convexity and top-m lower envelope; concave stopped variable-drift potential; bounded overshoot; prediction injection/chord bound; initial satisfaction, strict prediction floor and positivity domain; expected-duration versus deadline semantics. Verify delayed statement separately if retained. Independently review the actual proofs with a co-author or qualified reader; numerical screens do not substitute. Do not expand theory unless a review exposes a defect that threatens the contribution.

Once these gates have a recorded disposition, prepare a final claim/evidence ledger (C1-C5, support and counterevidence, exact artifact, scope and intended manuscript location). Reconstruct a concise paper around fixed-requirement assessment, not a new acquisition algorithm. Select a small number of figures/tables; retain negative results and model validity limits. Keep reviewer correspondence private. No manuscript changes or reviewer closure yet.
