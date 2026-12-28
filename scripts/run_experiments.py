"""Roda as réplicas de cada tamanho de grade e grava results/L###.npz.

Uso:  python scripts/run_experiments.py                 (experimento completo)
      python scripts/run_experiments.py --quick         (teste rápido)
"""
import argparse
import sys
import time
from multiprocessing import Pool, cpu_count
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sandpile.simulation import RESULTS  # noqa: E402
from sandpile.simulation import run_replica, warmup_grains  # noqa: E402

SIZES = [20, 40, 64, 128, 256]
BASE_SEED = 20262


def _job(args):
    return run_replica(*args)


def _stack(hists):
    n = max(len(h) for h in hists)
    return np.stack([np.pad(h, (0, n - len(h))) for h in hists])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sizes", type=int, nargs="+", default=SIZES)
    p.add_argument("--replicas", type=int, default=10)
    p.add_argument("--grains", type=int, default=200_000, help="grãos por réplica")
    p.add_argument("--quick", action="store_true", help="L pequeno, poucos grãos")
    p.add_argument("--workers", type=int, default=cpu_count())
    a = p.parse_args()
    out = RESULTS
    if a.quick:
        a.sizes, a.replicas, a.grains = [20, 40], 4, 20_000
        out = RESULTS / "quick"
    out.mkdir(parents=True, exist_ok=True)

    with Pool(a.workers) as pool:
        for L in a.sizes:
            t0 = time.time()
            seeds = [BASE_SEED * 1000 + 100 * L + r for r in range(a.replicas)]
            reps = pool.map(_job, [(L, a.grains, s) for s in seeds], chunksize=1)
            np.savez_compressed(
                out / f"L{L:03d}.npz",
                size=_stack([r["size"] for r in reps]),
                area=_stack([r["area"] for r in reps]),
                duration=_stack([r["duration"] for r in reps]),
                density=np.stack([r["density"] for r in reps]),
                density_step=reps[0]["density_step"],
                grid=reps[0]["grid"],
                seeds=seeds,
                grains=a.grains,
                warmup=warmup_grains(L),
            )
            print(f"L={L}: {a.replicas} x {a.grains} grãos em {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
