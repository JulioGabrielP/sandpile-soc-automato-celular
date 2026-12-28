import numpy as np
import pytest

from sandpile.model import Sandpile
from sandpile.reference import relax_sequential, relax_synchronous
from sandpile.theory import exact_mean_size


def load(pile, grid):
    pile.z.reshape(pile.width, pile.width)[1:-1, 1:-1] = grid


def test_single_topple_center():
    p = Sandpile(3)
    g = np.zeros((3, 3), int)
    g[1, 1] = 3
    load(p, g)
    assert p.add_at(1, 1) == (1, 1, 1)
    np.testing.assert_array_equal(p.grid, [[0, 1, 0], [1, 0, 1], [0, 1, 0]])


def test_open_boundary_loses_grains():
    p = Sandpile(3)
    g = np.zeros((3, 3), int)
    g[0, 0] = 3
    load(p, g)
    p.add_at(0, 0)
    assert p.grid.sum() == 2  # 4 grãos: 2 ficam, 2 caem fora
    assert p.z[~p.inside].sum() == 0  # sorvedouros permanecem em 0


@pytest.mark.parametrize("L", [1, 2, 5, 16])
def test_always_stable_after_drive(L):
    p = Sandpile(L, seed=1)
    p.add_random(20 * L * L)
    assert p.grid.min() >= 0 and p.grid.max() <= 3


def test_matches_reference_avalanche_by_avalanche():
    L = 12
    p = Sandpile(L, seed=2)
    rng = np.random.default_rng(3)
    shadow = np.zeros((L, L), dtype=np.int64)
    for _ in range(3000):
        r, c = rng.integers(L, size=2)
        shadow[r, c] += 1
        shadow, s, a, t = relax_synchronous(shadow)
        assert p.add_at(r, c) == (s, a, t)
    np.testing.assert_array_equal(p.grid, shadow)


def test_abelian_order_independence():
    rng = np.random.default_rng(4)
    for _ in range(20):
        g = rng.integers(0, 8, size=(8, 8))
        z_sync, s_sync, _, _ = relax_synchronous(g)
        z_seq, s_seq = relax_sequential(g, rng)
        np.testing.assert_array_equal(z_sync, z_seq)
        assert s_sync == s_seq


def test_reproducible_with_seed():
    a = Sandpile(16, seed=7).add_random(2000)
    b = Sandpile(16, seed=7).add_random(2000)
    for x, y in zip(a, b):
        np.testing.assert_array_equal(x, y)


@pytest.mark.parametrize("L", [10, 20, 40])
def test_mean_size_matches_exact_value(L):
    p = Sandpile(L, seed=5)
    p.add_random(10 * L * L)
    size, _, _ = p.add_random(200_000)
    assert size.mean() == pytest.approx(exact_mean_size(L), rel=0.02)
