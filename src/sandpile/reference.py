"""Implementação ingênua, só em NumPy, usada como oráculo nos testes."""
import numpy as np


def relax_synchronous(grid):
    """Relaxa a grade L x L varrendo-a inteira a cada passo.

    Retorna (grade estável, tamanho, área, duração).
    """
    z = np.array(grid, dtype=np.int64)
    toppled = np.zeros(z.shape, dtype=bool)
    size = duration = 0
    while (z >= 4).any():
        u = z >= 4
        toppled |= u
        size += int(u.sum())
        duration += 1
        p = np.pad(u.astype(np.int64), 1)  # borda aberta
        z += p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] - 4 * u
    return z, size, int(toppled.sum()), duration


def relax_sequential(grid, rng):
    """Tomba um sítio instável por vez, em ordem aleatória (teste abeliano)."""
    z = np.array(grid, dtype=np.int64)
    L = z.shape[0]
    size = 0
    while True:
        unstable = np.argwhere(z >= 4)
        if len(unstable) == 0:
            return z, size
        r, c = unstable[rng.integers(len(unstable))]
        z[r, c] -= 4
        size += 1
        for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= rr < L and 0 <= cc < L:
                z[rr, cc] += 1
