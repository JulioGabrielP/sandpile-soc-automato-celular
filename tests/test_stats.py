import numpy as np
import pytest

from sandpile.statistics import log_binned_density, mle_tau, moment, ols_slope


def synthetic(tau, smax=2000, n=500_000, seed=0):
    s = np.arange(1, smax + 1)
    p = s**-tau
    x = np.random.default_rng(seed).choice(s, size=n, p=p / p.sum())
    return np.bincount(x, minlength=smax + 1)


@pytest.mark.parametrize("tau", [1.0, 1.2, 1.5])
def test_mle_recovers_exponent(tau):
    est, ks, n = mle_tau(synthetic(tau), 1, 2000)
    assert est == pytest.approx(tau, abs=0.01)
    assert ks < 0.005 and n == 500_000


def test_ols_on_exact_power_law():
    s = np.arange(0, 101, dtype=float)
    h = np.zeros(101)
    h[1:] = 1e6 * s[1:] ** -1.0
    assert ols_slope(h, 1, 100) == pytest.approx(-1.0, abs=1e-9)


def test_log_binned_density_normalises():
    h = np.zeros(11, dtype=int)
    h[1:] = 5
    x, p = log_binned_density(h, bins_per_decade=1)
    assert p[0] == pytest.approx(0.1)


def test_moment():
    assert moment(np.array([99, 1, 1]), 2) == pytest.approx(2.5)
