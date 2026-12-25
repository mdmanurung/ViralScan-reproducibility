"""Closed-form cell-rule model (PLAN L1): values checked against independent calculations."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import v3_lod_cellrule as cr


def test_one_cell_one_molecule_is_the_pooled_floor():
    # independent: 1 - exp(-mu) = 0.95 gives mu = -ln(0.05) = 2.9957, the package's LOD95 constant
    out = cr.per_cell_mu_at_level(n_inf=1, m=1, k=1)
    assert out["status"] == "ok"
    assert out["mu"] == pytest.approx(-math.log(0.05), rel=1e-9)
    assert out["total_expected_observed"] == pytest.approx(out["mu"])


@pytest.mark.parametrize("k", [1, 2, 3, 5])
def test_single_cell_matches_the_gamma_quantile(k):
    # independent: P(Poisson(mu) >= k) = P(Gamma(k, 1) <= mu), so mu = gamma.ppf(0.95, k)
    out = cr.per_cell_mu_at_level(n_inf=1, m=1, k=k)
    assert out["mu"] == pytest.approx(stats.gamma.ppf(0.95, k), rel=1e-9)


def test_two_of_three_cells_matches_the_polynomial_root():
    # independent: with p = 1 - exp(-mu) and k = 1, P(at least 2 of 3) = 3 p^2 - 2 p^3 = 0.95
    roots = np.roots([-2.0, 3.0, 0.0, -0.95])
    p = float(next(r.real for r in roots if abs(r.imag) < 1e-12 and 0 < r.real < 1))
    expected_mu = -math.log(1 - p)
    out = cr.per_cell_mu_at_level(n_inf=3, m=2, k=1)
    assert out["mu"] == pytest.approx(expected_mu, rel=1e-8)
    assert out["total_expected_observed"] == pytest.approx(3 * expected_mu, rel=1e-8)


def test_probability_reaches_the_level_at_the_solution_and_rises_with_mu():
    out = cr.per_cell_mu_at_level(n_inf=20, m=5, k=2)
    assert cr.detection_probability(out["mu"], 20, 5, 2) == pytest.approx(
        0.95, abs=1e-9
    )
    grid = [cr.detection_probability(x, 20, 5, 2) for x in (0.1, 0.5, 1, 2, 4, 8)]
    assert grid == sorted(grid)


def test_more_than_the_available_cells_is_unreachable():
    assert cr.detection_probability(50.0, n_inf=2, m=3, k=1) == 0.0
    out = cr.per_cell_mu_at_level(n_inf=2, m=3, k=1)
    assert out["status"] == "unreachable" and out["mu"] is None


def test_fractional_k_rounds_up_to_the_next_whole_molecule():
    # a cell with 2 molecules does not reach 2.5; it needs 3
    assert cr.detection_probability(1.7, 4, 2, 2.5) == pytest.approx(
        cr.detection_probability(1.7, 4, 2, 3)
    )


@pytest.mark.parametrize(
    "args",
    [
        (-1.0, 1, 1, 1),
        (math.nan, 1, 1, 1),
        (math.inf, 1, 1, 1),
        (1.0, 0, 1, 1),
        (1.0, 1, 0, 1),
        (1.0, True, 1, 1),
        (1.0, 1, 1, 0),
        (1.0, 1, 1, -2.0),
        (1.0, 1, 1, math.nan),
        (1.0, 1, 1, math.inf),
    ],
)
def test_bad_detection_probability_arguments_raise(args):
    with pytest.raises(ValueError):
        cr.detection_probability(*args)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"n_inf": 1, "m": 1, "k": 1, "level": 1.0},
        {"n_inf": 1, "m": 1, "k": 1, "level": math.nan},
        {"n_inf": 1, "m": 1, "k": 0},
        {"n_inf": 1, "m": 2, "k": 0},  # rejected even when m > n_inf
        {"n_inf": 1, "m": 1, "k": math.inf},
        {"n_inf": 0, "m": 1, "k": 1},
        {"n_inf": 1, "m": 0, "k": 1},
        {"n_inf": True, "m": 1, "k": 1},
    ],
)
def test_bad_per_cell_mu_arguments_raise(kwargs):
    with pytest.raises(ValueError):
        cr.per_cell_mu_at_level(**kwargs)
