"""Réplica independente (aquecimento, medição, histogramas) e leitura de dados."""
from pathlib import Path

import numpy as np

from .model import Sandpile

CHUNK = 20_000
ROOT = Path(__file__).resolve().parents[2]
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"


def warmup_grains(L):
    """Grãos descartados antes de medir (transiente até o estado crítico)."""
    return max(10 * L * L, 20_000)


def run_replica(L, grains, seed):
    """Simula `grains` grãos após o aquecimento.

    Retorna histogramas de tamanho, área e duração, a série da densidade média
    durante o aquecimento e a configuração final.
    """
    pile = Sandpile(L, seed=seed)
    density = []
    left = warmup_grains(L)
    step = max(1, left // 400)
    while left > 0:
        k = min(step, left)
        pile.add_random(k)
        left -= k
        density.append(pile.grid.mean())

    hists = [np.zeros(1, dtype=np.int64) for _ in range(3)]
    left = grains
    while left > 0:
        k = min(CHUNK, left)
        for i, values in enumerate(pile.add_random(k)):
            new = np.bincount(values, minlength=len(hists[i]))
            new[: len(hists[i])] += hists[i]
            hists[i] = new
        left -= k
    return {"size": hists[0], "area": hists[1], "duration": hists[2],
            "density": np.array(density), "density_step": step,
            "grid": pile.grid}


def load(L):
    """Carrega o arquivo de resultados de um tamanho L."""
    with np.load(RESULTS / f"L{L:03d}.npz") as data:
        return {k: data[k] for k in data.files}


def available_sizes():
    return sorted(int(p.stem[1:]) for p in RESULTS.glob("L*.npz"))
