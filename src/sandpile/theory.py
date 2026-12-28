"""Valor exato usado para validar a simulação.

Cada tombamento move 4 grãos um passo cada, e cada grão faz um passeio aleatório
até sair pela borda. No estado estacionário, o número médio de tombamentos por
grão adicionado é o tempo médio de saída do passeio dividido por 4. Isso equivale
a resolver (4I - A) u = 1, onde A é a adjacência da grade, e tirar a média de u.
"""
import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve


def exact_mean_size(L):
    """<s> exato por grão adicionado (inclui avalanches de tamanho zero)."""
    path = sparse.diags([np.ones(L - 1), np.ones(L - 1)], [-1, 1])
    eye = sparse.identity(L)
    adj = sparse.kron(eye, path) + sparse.kron(path, eye)
    lap = (4 * sparse.identity(L * L) - adj).tocsc()
    return float(spsolve(lap, np.ones(L * L)).mean())
