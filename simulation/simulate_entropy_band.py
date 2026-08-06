#!/usr/bin/env python3
"""Monte Carlo illustration for the entropy-band telemetry certificate.

The simulation matches the certified static/no-delay model used in the paper:
independent Bernoulli(1/2) managed-state components, a BSC report channel,
independent erasure loss, product-form Bayesian updates, and the entropy-band
acquisition rule with a deterministic lowest-index tie break.
"""

from __future__ import annotations

import csv
import math
from pathlib import Path

import matplotlib as mpl

mpl.rcParams["pdf.fonttype"] = 42
mpl.rcParams["ps.fonttype"] = 42

import matplotlib.pyplot as plt
import numpy as np


SEED = 20260804
RUNS = 5000
N = 100
M = 10
ETA = 0.1
EPSILON = 0.1
RHOS = (0.0, 0.2, 0.5)
HORIZON = 50


def binary_entropy_scalar(p: float) -> float:
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -p * math.log2(p) - (1.0 - p) * math.log2(1.0 - p)


def binary_entropy_array(p: np.ndarray) -> np.ndarray:
    out = np.zeros_like(p, dtype=float)
    mask = (p > 0.0) & (p < 1.0)
    out[mask] = -(
        p[mask] * np.log2(p[mask])
        + (1.0 - p[mask]) * np.log2(1.0 - p[mask])
    )
    return out


def simulate_loss_level(
    rho: float,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return entropy trajectories, hitting times, and pre-hit mean decrements."""
    states = rng.integers(0, 2, size=(RUNS, N), dtype=np.int8)
    beliefs = np.full((RUNS, N), 0.5, dtype=float)
    entropies = np.empty((RUNS, HORIZON + 1), dtype=float)
    entropies[:, 0] = float(N)
    hitting_times = np.full(RUNS, HORIZON + 1, dtype=int)

    threshold = (M - 1) + (N - M + 1) * binary_entropy_scalar(ETA)
    component_indices = np.arange(N)
    row_indices = np.arange(RUNS)[:, None]

    for t in range(HORIZON):
        eligible = (beliefs >= ETA) & (beliefs <= 1.0 - ETA)

        # Eligible variables receive lower priorities. Within each class, the
        # component index supplies a deterministic tie break.
        priorities = np.where(
            eligible,
            component_indices[None, :],
            N + component_indices[None, :],
        )
        selected = np.argpartition(priorities, M - 1, axis=1)[:, :M]
        selected_priorities = np.take_along_axis(priorities, selected, axis=1)
        selected_order = np.argsort(selected_priorities, axis=1)
        selected = np.take_along_axis(selected, selected_order, axis=1)

        current = beliefs[row_indices, selected]
        selected_states = states[row_indices, selected]
        delivered = rng.random((RUNS, M)) >= rho
        noise = rng.random((RUNS, M)) < EPSILON
        reports = np.logical_xor(selected_states.astype(bool), noise)

        numerator_one = (1.0 - EPSILON) * current
        denominator_one = numerator_one + EPSILON * (1.0 - current)
        posterior_one = numerator_one / denominator_one

        numerator_zero = EPSILON * current
        denominator_zero = numerator_zero + (1.0 - EPSILON) * (1.0 - current)
        posterior_zero = numerator_zero / denominator_zero

        updated = np.where(reports, posterior_one, posterior_zero)
        updated = np.where(delivered, updated, current)
        beliefs[row_indices, selected] = updated

        entropies[:, t + 1] = binary_entropy_array(beliefs).sum(axis=1)
        newly_hit = (hitting_times == HORIZON + 1) & (
            entropies[:, t + 1] <= threshold
        )
        hitting_times[newly_hit] = t + 1

    if np.any(hitting_times == HORIZON + 1):
        raise RuntimeError("Increase HORIZON: at least one run did not hit threshold")

    entropy_at_hit = entropies[np.arange(RUNS), hitting_times]
    mean_decrement_before_hit = (N - entropy_at_hit) / hitting_times
    return entropies, hitting_times, mean_decrement_before_hit


def main() -> None:
    script_dir = Path(__file__).resolve().parent
    root = script_dir.parent
    figure_dir = root / "figures"
    figure_dir.mkdir(parents=True, exist_ok=True)

    threshold = (M - 1) + (N - M + 1) * binary_entropy_scalar(ETA)
    eta_star_epsilon = ETA * (1.0 - EPSILON) + (1.0 - ETA) * EPSILON
    c_noise = binary_entropy_scalar(eta_star_epsilon) - binary_entropy_scalar(EPSILON)

    seed_sequence = np.random.SeedSequence(SEED)
    child_sequences = seed_sequence.spawn(len(RHOS))

    summary_rows: list[dict[str, float]] = []
    trajectories: dict[float, np.ndarray] = {}

    for rho, child in zip(RHOS, child_sequences):
        rng = np.random.default_rng(child)
        entropies, hitting_times, mean_decrements = simulate_loss_level(rho, rng)
        trajectories[rho] = entropies

        certified_gap = (1.0 - rho) * M * c_noise
        summary_rows.append(
            {
                "rho": rho,
                "certified_gap_bits_per_slot": certified_gap,
                "certified_hitting_time_bound_slots": N / certified_gap,
                "empirical_mean_hitting_time_slots": float(hitting_times.mean()),
                "empirical_hitting_time_p05_slots": float(
                    np.quantile(hitting_times, 0.05)
                ),
                "empirical_hitting_time_p95_slots": float(
                    np.quantile(hitting_times, 0.95)
                ),
                "empirical_mean_decrement_bits_per_slot": float(
                    mean_decrements.mean()
                ),
            }
        )

    summary_path = script_dir / "entropy_band_simulation_summary.csv"
    with summary_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=summary_rows[0].keys())
        writer.writeheader()
        writer.writerows(summary_rows)

    fig, ax = plt.subplots(figsize=(3.5, 2.45))
    line_styles = ("-", "--", "-.")
    slots = np.arange(HORIZON + 1)
    for rho, line_style in zip(RHOS, line_styles):
        mean_entropy = trajectories[rho].mean(axis=0)
        ax.plot(
            slots,
            mean_entropy,
            linestyle=line_style,
            linewidth=1.4,
            label=rf"$\rho={rho:.1f}$",
        )

    ax.axhline(
        threshold,
        linestyle=":",
        linewidth=1.1,
        label=rf"$h^\dagger={threshold:.1f}$ bits",
    )
    ax.set_xlim(0, 40)
    ax.set_ylim(20, 102)
    ax.set_xlabel("Time slot")
    ax.set_ylabel("Mean posterior entropy (bits)")
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    ax.tick_params(labelsize=7)
    ax.xaxis.label.set_size(8)
    ax.yaxis.label.set_size(8)
    fig.tight_layout(pad=0.35)

    fig.savefig(figure_dir / "entropy_band_simulation.pdf", bbox_inches="tight")
    fig.savefig(
        figure_dir / "entropy_band_simulation.png",
        dpi=300,
        bbox_inches="tight",
    )

    print(f"Wrote {summary_path}")
    print(f"Wrote {figure_dir / 'entropy_band_simulation.pdf'}")
    for row in summary_rows:
        print(row)


if __name__ == "__main__":
    main()
