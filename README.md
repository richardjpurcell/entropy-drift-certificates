# Entropy-Drift Certificates

Reproduction code and numerical outputs for the Monte Carlo illustration accompanying the manuscript:

> **From Telemetry Delivery to Belief Maintenance: Entropy-Drift Certificates for Impaired Networked Monitoring**

The manuscript develops an entropy-drift certificate connecting telemetry loss, reporting noise, and acquisition budget to improvement in a monitoring manager's maintained posterior belief.

This repository reproduces the manuscript's Monte Carlo illustration of that certificate. It does not reproduce the analytical derivations and is not an operational validation of a deployed monitoring system.

![Mean posterior-entropy trajectories](figures/entropy_band_simulation.png)

## Simulation model

The simulation follows the certified static, no-delay model used in the manuscript:

- `N = 100` independent binary managed-state components;
- static component states sampled independently from `Bernoulli(1/2)`;
- uniform product prior;
- acquisition budget `m = 10` variables per slot;
- entropy-band parameter `eta = 0.1`;
- BSC crossover probability `epsilon = 0.1`;
- independent telemetry-loss probabilities `rho = 0.0, 0.2, 0.5`;
- `5,000` independent Monte Carlo runs per loss level;
- exact marginal Bayesian updates;
- deterministic lowest-index tie breaking;
- simulation horizon of `50` slots;
- pseudorandom seed `20260804`.

The entropy-band threshold is

\[
h^\dagger(0.1,10)
=
9 + 91h(0.1)
\approx 51.7\ \text{bits}.
\]

The analytical certificate applies while posterior entropy remains above this threshold. Values below the threshold are included in the figure for context but are outside the region of uniform drift certification.

## Repository structure

```text
.
├── CITATION.cff
├── README.md
├── environment.yml
├── requirements.txt
├── figures/
│   ├── entropy_band_simulation.pdf
│   └── entropy_band_simulation.png
├── results/
│   └── entropy_band_simulation_summary.csv
└── simulation/
    ├── entropy_band_simulation_summary.csv
    └── simulate_entropy_band.py
```

The two summary files have different roles:

- `results/entropy_band_simulation_summary.csv` is the fixed result snapshot associated with the manuscript.
- `simulation/entropy_band_simulation_summary.csv` is regenerated whenever the simulation is run.

## Reproduce with Conda

### 1. Clone the repository

```bash
git clone https://github.com/richardjpurcell/entropy-drift-certificates.git
cd entropy-drift-certificates
```

### 2. Create the Conda environment

```bash
conda env create -f environment.yml
conda activate entropy-drift-certificates
```

### 3. Run the simulation

```bash
python simulation/simulate_entropy_band.py
```

The script regenerates:

```text
simulation/entropy_band_simulation_summary.csv
figures/entropy_band_simulation.pdf
figures/entropy_band_simulation.png
```

### 4. Compare the regenerated results

```bash
diff -u \
  results/entropy_band_simulation_summary.csv \
  simulation/entropy_band_simulation_summary.csv
```

No output from `diff` indicates an exact numerical match.

The reported manuscript values are rounded. Small differences in final printed digits may occur when substantially different versions of Python, NumPy, or Matplotlib are used.

## Reported results

| Loss probability `rho` | Certified rate (bits/slot) | Empirical mean decrement (bits/slot) | Certified hitting-time bound (slots) | Empirical mean hitting time (slots) | Empirical 5–95% range |
|---:|---:|---:|---:|---:|---:|
| 0.0 | 2.111 | 3.816 | 47.4 | 13.3 | 12–15 |
| 0.2 | 1.689 | 3.033 | 59.2 | 16.5 | 15–18 |
| 0.5 | 1.055 | 1.902 | 94.8 | 26.2 | 23–30 |

The simulation reproduces the qualitative impairment dependence predicted by the certificate: increasing telemetry loss slows posterior-entropy reduction and increases the time required to reach the certificate threshold.

The analytical hitting-time bounds are conservative because the certified information floor uses the least informative belief at the edge of the admissible entropy band, while the stopped-drift argument uses only limited information about behaviour at and below the threshold.

## Reproducibility scope

This repository is intended as a compact numerical check of the analytical model.

It assumes:

- a static binary managed state;
- no telemetry delay;
- independent state-independent loss;
- binary symmetric reporting noise;
- product-form beliefs;
- exact Bayesian updating.

The experiment does not represent:

- a deployed telemetry system;
- an application-specific network-management workload;
- a general delayed or evolving-state model;
- coupled managed-state variables;
- missing-not-at-random telemetry loss.

## Software requirements

The Conda environment is defined in `environment.yml`.

The direct Python dependencies are also recorded in `requirements.txt`:

```text
numpy
matplotlib
```

The simulation was developed and checked using Python 3.11.

## Citation

Citation metadata is provided in [`CITATION.cff`](CITATION.cff). GitHub displays this metadata through its **Cite this repository** feature.

A versioned citation and archival DOI will be added when the repository is released and archived.

The associated manuscript citation will be added after publication.

## License

A software license has not yet been assigned. A license will be added after confirmation with the manuscript coauthors and applicable institutional requirements.

## Contact

Richard Purcell  
Faculty of Computer Science  
Dalhousie University  
Halifax, Nova Scotia, Canada
