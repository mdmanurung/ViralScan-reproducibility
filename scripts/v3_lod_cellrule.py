"""Closed-form detection model for the cell rule (PLAN L1, cross-check for the empirical LOD).

The package reports a pooled-library LOD95 (`2.996 / depth`). A call needs at least `m` called cells
(`--detection-min-cells`) that each hold at least `k` molecules (`infected_min_molecules`). This module
answers one question under one stated assumption, and nothing else: how many expected observed
molecules per infected cell give the stated detection probability?

Assumption (user-approved as a cross-check only, 2026-12-25): `n_inf` infected cells each receive the same
expected number `mu` of observed molecules, drawn independently from a Poisson law. Then

    p_k(mu) = P(Poisson(mu) >= k)            a cell is infected
    P(detect) = P(Binomial(n_inf, p_k(mu)) >= m)

With n_inf = m = k = 1 this is `1 - exp(-mu)`, so the total expected observed molecules at 95 % is
`-ln(0.05) = 2.996`, the package's pooled floor. The model has no data in it. Whether it matches the planted
truth is decided by the empirical probit (`v3_lod.py`), not here.
"""

from __future__ import annotations

import math
from typing import Any

from scipy import optimize, stats

LEVEL = 0.95  # LOD95, as in v3_lod.LOD_LEVEL
MU_UPPER = 1.0e6  # search bracket for the per-cell mean, far above any realistic value


def _validate_counts_and_k(n_inf: int, m: int, k: float) -> None:
    if isinstance(n_inf, bool) or isinstance(m, bool) or n_inf < 1 or m < 1:
        raise ValueError("n_inf and m must be integers >= 1")
    if isinstance(k, bool) or not math.isfinite(k) or k <= 0:
        raise ValueError("k must be a finite number > 0")


def detection_probability(mu: float, n_inf: int, m: int, k: float) -> float:
    """P(at least `m` of `n_inf` cells hold at least `k` molecules) with Poisson(`mu`) per cell."""
    if isinstance(mu, bool) or not math.isfinite(mu) or mu < 0:
        raise ValueError("mu must be a finite number >= 0")
    _validate_counts_and_k(n_inf, m, k)
    if m > n_inf:
        return 0.0
    # k may be fractional (infected_min_molecules 2.0 is a float): a count reaches k when it reaches ceil(k)
    threshold = int(-(-k // 1))
    p_cell = float(stats.poisson.sf(threshold - 1, mu))
    return float(stats.binom.sf(m - 1, n_inf, p_cell))


def per_cell_mu_at_level(
    n_inf: int, m: int, k: float, level: float = LEVEL
) -> dict[str, Any]:
    """Smallest per-cell mean `mu` with detection probability `level`, and the implied totals.

    `status` is "ok", or "unreachable" when `m > n_inf` (no mean can satisfy the rule).
    """
    _validate_counts_and_k(n_inf, m, k)
    if isinstance(level, bool) or not math.isfinite(level) or not 0 < level < 1:
        raise ValueError("level must be a finite number in (0, 1)")
    if m > n_inf:
        return {"status": "unreachable", "mu": None, "total_expected_observed": None}
    mu = optimize.brentq(
        lambda x: detection_probability(x, n_inf, m, k) - level, 0.0, MU_UPPER
    )
    return {
        "status": "ok",
        "mu": float(mu),
        "total_expected_observed": float(mu * n_inf),
    }
