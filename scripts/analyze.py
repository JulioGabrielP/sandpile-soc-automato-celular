"""Calcula tabelas a partir de results/ e grava summary.json e tables.md."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from sandpile import statistics as stats  # noqa: E402
from sandpile.simulation import RESULTS, available_sizes, load  # noqa: E402
from sandpile.theory import exact_mean_size  # noqa: E402

# Janelas de ajuste (smin, smax em função de L). Várias, para expor a sensibilidade.
WINDOWS = {
    "s in [1, L^2/4]": lambda L: (1, L * L // 4),
    "s in [1, L^2/20]": lambda L: (1, L * L // 20),
    "s in [10, L^2/4]": lambda L: (10, L * L // 4),
    "s in [1, 100] (fixa)": lambda L: (1, 100),
    "s in [1, L^2] (inclui corte)": lambda L: (1, L * L),
}
QS = [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4]


def mean_sem(values):
    v = np.asarray(values, dtype=float)
    return [float(v.mean()), float(v.std(ddof=1) / np.sqrt(v.size))]


def analyze():
    sizes = available_sizes()
    data = {L: load(L) for L in sizes}
    out = {"sizes": sizes, "per_L": {}, "tau": {}, "sigma": {}}

    for L in sizes:
        reps = data[L]["size"]
        pooled = reps.sum(0)
        s = np.arange(reps.shape[1])
        out["per_L"][L] = {
            "grains": int(pooled.sum()),
            "avalanches": int(pooled[1:].sum()),
            "mean_size": mean_sem([(r * s).sum() / r.sum() for r in reps]),
            "exact_mean_size": exact_mean_size(L),
            "max_size": int(np.nonzero(pooled)[0].max()),
            "density_final_grid": float(data[L]["grid"].mean()),
            "density_warmup_last_quarter": float(
                data[L]["density"][:, 3 * data[L]["density"].shape[1] // 4:].mean()),
        }

    for name, window in WINDOWS.items():
        out["tau"][name] = {}
        for L in sizes:
            smin, smax = window(L)
            reps = data[L]["size"]
            # O OLS é feito sobre o histograma agregado (como no livro);
            # as incertezas vêm das réplicas independentes.
            fits = [stats.mle_tau(r, smin, smax) for r in reps]
            tau_p, ks_p, n_p = stats.mle_tau(reps.sum(0), smin, smax)
            ols_reps = [-stats.ols_slope(r, smin, smax) for r in reps]
            out["tau"][name][L] = {
                "ols_pooled": -stats.ols_slope(reps.sum(0), smin, smax),
                "ols_replicas": mean_sem(ols_reps),
                "mle": mean_sem([f[0] for f in fits]),
                "ks_pooled": ks_p,
                "ks_critical_5pct": 1.36 / np.sqrt(n_p),
            }

    for obs in ["size", "area", "duration"]:
        out["sigma"][obs] = {}
        for label, subset in [("todos", sizes), ("L>=64", [L for L in sizes if L >= 64])]:
            if len(subset) < 3:
                continue
            per_rep = np.array([
                stats.sigma_q({L: data[L][obs][r] for L in subset}, QS)
                for r in range(data[subset[0]][obs].shape[0])])
            slope = np.diff(per_rep, axis=1) / np.diff(QS)
            out["sigma"][obs][label] = {
                "q": QS,
                "sigma": per_rep.mean(0).tolist(),
                "slope": slope.mean(0).tolist(),
                "slope_sem": (slope.std(0, ddof=1) / np.sqrt(len(slope))).tolist(),
            }
    return out


def markdown(out):
    lines = ["# Tabelas geradas por scripts/analyze.py", "",
             "## Validação: tamanho médio por grão", "",
             "| L | simulado (± erro padrão) | exato | avalanches | maior s |",
             "|---|---|---|---|---|"]
    for L, d in out["per_L"].items():
        m, e = d["mean_size"]
        lines.append(f"| {L} | {m:.3f} ± {e:.3f} | {d['exact_mean_size']:.3f} | "
                     f"{d['avalanches']} | {d['max_size']} |")
    for name, table in out["tau"].items():
        lines += ["", f"## Expoente (N ~ s^-tau), janela {name}", "",
                  "| L | OLS, histograma agregado | OLS, média das réplicas | MLE (média ± erro padrão) | KS agregado | KS crítico 5% (aprox.) |",
                  "|---|---|---|---|---|---|"]
        for L, d in table.items():
            lines.append(f"| {L} | {d['ols_pooled']:.3f} | {d['ols_replicas'][0]:.3f} ± {d['ols_replicas'][1]:.3f} | "
                         f"{d['mle'][0]:.4f} ± {d['mle'][1]:.4f} | {d['ks_pooled']:.4f} | {d['ks_critical_5pct']:.4f} |")
    lines += ["", "## Momentos: inclinação local de sigma(q)", ""]
    for obs, groups in out["sigma"].items():
        for label, d in groups.items():
            cells = ", ".join(f"{v:.3f}±{e:.3f}" for v, e in zip(d["slope"], d["slope_sem"]))
            lines.append(f"- **{obs}** ({label}), q de 0,5 a 4: {cells}")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    result = analyze()
    (RESULTS / "summary.json").write_text(json.dumps(result, indent=1))
    (RESULTS / "tables.md").write_text(markdown(result))
    print(markdown(result))
