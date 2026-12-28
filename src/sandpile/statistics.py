"""Ajuste de leis de potência e análise de momentos a partir de histogramas.

Um histograma é um vetor h em que h[x] é o número de avalanches com valor x.
"""
import numpy as np
from scipy.optimize import minimize_scalar


def ols_slope(hist, smin, smax):
    """Método do livro: reta no gráfico log-log de N(s), com bins unitários.

    Retorna a inclinação (negativa). Pontos com N(s) = 0 são ignorados.
    """
    s = np.arange(smin, min(smax, len(hist) - 1) + 1)
    n = hist[s]
    keep = n > 0
    return float(np.polyfit(np.log10(s[keep]), np.log10(n[keep]), 1)[0])


def mle_tau(hist, smin, smax):
    """Máxima verossimilhança para P(s) ~ s^-tau, discreta e truncada.

    Retorna (tau, distância de Kolmogorov-Smirnov, número de amostras).
    """
    smax = min(smax, len(hist) - 1)
    s = np.arange(smin, smax + 1, dtype=np.float64)
    n = hist[smin:smax + 1].astype(np.float64)
    total = n.sum()
    logs = np.log(s)
    mean_log = float((n * logs).sum() / total)

    def nll(tau):
        return tau * mean_log + np.log(np.exp(-tau * logs).sum())

    tau = minimize_scalar(nll, bounds=(0.01, 5.0), method="bounded",
                          options={"xatol": 1e-7}).x
    model = np.exp(-tau * logs)
    ks = np.abs(np.cumsum(model / model.sum()) - np.cumsum(n / total)).max()
    return float(tau), float(ks), int(total)


def log_binned_density(hist, bins_per_decade=10):
    """Densidade P(x) em bins logarítmicos, ignorando x = 0."""
    xmax = len(hist) - 1
    n_edges = int(np.ceil(np.log10(xmax + 1) * bins_per_decade)) + 1
    edges = np.unique(np.floor(np.logspace(0, np.log10(xmax + 1), n_edges)).astype(int))
    edges[-1] = xmax + 1
    total = hist[1:].sum()
    centers, density = [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        count = hist[lo:hi].sum()
        if count:
            centers.append(np.sqrt(lo * (hi - 1)))
            density.append(count / (total * (hi - lo)))
    return np.array(centers), np.array(density)


def moment(hist, q):
    """<x^q> condicionado a x > 0."""
    x = np.arange(1, len(hist), dtype=np.float64)
    n = hist[1:].astype(np.float64)
    return float((n * x**q).sum() / n.sum())


def sigma_q(hists_by_L, qs):
    """Expoentes sigma(q) em <x^q> ~ L^sigma(q), por regressão em log L."""
    Ls = sorted(hists_by_L)
    logL = np.log(Ls)
    return np.array([
        np.polyfit(logL, [np.log(moment(hists_by_L[L], q)) for L in Ls], 1)[0]
        for q in qs
    ])
