"""Figuras do artigo (PNG 300 dpi e PDF), gravadas em figures/."""
import json

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import ListedColormap  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from . import statistics as stats  # noqa: E402
from .simulation import FIGURES, RESULTS, available_sizes, load  # noqa: E402

INK, MUTED = "#0b0b0b", "#52514e"
BLUES = ["#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#0d366b"]  # ordinal: L
CAT = ["#2a78d6", "#1baf7a", "#eda100"]  # categórico
MARKS = ["o", "s", "^", "D", "v"]

plt.rcParams.update({
    "font.size": 9, "axes.titlesize": 9, "axes.spines.top": False,
    "axes.spines.right": False, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "legend.frameon": False,
    "lines.linewidth": 1.5, "pdf.fonttype": 42, "savefig.dpi": 300,
})


def comma(decimals):
    """Rótulos de eixo com vírgula decimal (texto em português)."""
    return FuncFormatter(lambda v, _: f"{v:.{decimals}f}".replace(".", ","))


def save(fig, name):
    for ext in ("png", "pdf"):
        fig.savefig(FIGURES / f"{name}.{ext}", bbox_inches="tight")
    plt.close(fig)


def fig_state(sizes):
    L = max(sizes)
    grid = load(L)["grid"]
    fig, ax = plt.subplots(figsize=(3.6, 3.4))
    cmap = ListedColormap(["#eef4fd", "#9dc3f2", "#3d86dc", "#0d366b"])
    im = ax.imshow(grid, cmap=cmap, vmin=-0.5, vmax=3.5, interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    cb = fig.colorbar(im, ax=ax, ticks=[0, 1, 2, 3], shrink=0.8)
    cb.set_label("grãos no sítio")
    ax.set_title(f"Estado estacionário, L = {L}")
    save(fig, "fig1_estado_critico")


def fig_book(sizes):
    Ls = [L for L in (20, 40) if L in sizes]
    fig, axes = plt.subplots(1, len(Ls), figsize=(6.8, 2.8), sharey=True, squeeze=False)
    for ax, L in zip(axes[0], Ls):
        h = load(L)["size"].sum(0)
        s = np.nonzero(h)[0]
        s = s[s > 0]
        ax.loglog(s, h[s], ".", ms=2.5, color=CAT[0], label="simulação")
        ref = np.array([1, L * L / 4])
        ax.loglog(ref, h[1] / ref, "--", color=INK, lw=1, label="inclinação −1")
        ax.set_title(f"{L} × {L}")
        ax.set_xlabel("tamanho s (tombamentos)")
        ax.set_ylim(0.7, h[1] * 2)
    axes[0][0].set_ylabel("número de avalanches N(s)")
    axes[0][0].legend()
    save(fig, "fig2_reproducao_livro")


def fig_distributions(sizes):
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 3.0))
    for i, L in enumerate(sizes):
        x, p = stats.log_binned_density(load(L)["size"].sum(0))
        color = BLUES[i % len(BLUES)]
        for ax, y in zip(axes, (p, p * x)):
            ax.loglog(x, y, color=color, marker=MARKS[i % 5], ms=2.5, label=f"L = {L}")
    axes[0].set_ylabel("densidade P(s)")
    axes[1].set_ylabel("P(s) × s  (horizontal se τ = 1)")
    for ax in axes:
        ax.set_xlabel("tamanho s")
    axes[0].legend()
    fig.tight_layout()
    save(fig, "fig3_distribuicoes")


def fig_tau(summary):
    sizes = [str(L) for L in summary["sizes"]]
    x = np.array(summary["sizes"])
    series = [("s in [1, L^2/4]", "janela [1, L²/4]"),
              ("s in [10, L^2/4]", "janela [10, L²/4]"),
              ("s in [1, 100] (fixa)", "janela fixa [1, 100]")]
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.8), sharey=True)
    for ax, key, title in zip(axes, ["ols_pooled", "mle"],
                              ["Reta no log-log (agregado)", "Máxima verossimilhança"]):
        for i, (name, label) in enumerate(series):
            vals = np.array([summary["tau"][name][L][key] for L in sizes])
            # OLS: um ajuste no histograma agregado (sem barra de erro).
            # MLE: média das réplicas com 2 erros padrão.
            y, err = (vals, None) if vals.ndim == 1 else (vals[:, 0], 2 * vals[:, 1])
            ax.errorbar(x, y, yerr=err, color=CAT[i], marker=MARKS[i], ms=4,
                        capsize=2, label=label)
        ax.axhline(1, color=INK, ls="--", lw=1)
        ax.set_xscale("log")
        ax.set_xticks(x, sizes)
        ax.minorticks_off()
        ax.set_xlabel("lado da grade L")
        ax.set_title(title)
    axes[0].yaxis.set_major_formatter(comma(3))
    axes[0].set_ylabel("expoente ajustado τ")
    axes[1].legend()
    fig.tight_layout()
    save(fig, "fig4_expoente_vs_L")


def fig_moments(summary):
    fig, ax = plt.subplots(figsize=(3.8, 2.9))
    for i, (obs, label) in enumerate([("size", "tamanho"), ("area", "área"),
                                      ("duration", "duração")]):
        d = summary["sigma"][obs]["todos"]
        q = np.array(d["q"])
        mid = (q[1:] + q[:-1]) / 2
        ax.errorbar(mid, d["slope"], yerr=2 * np.array(d["slope_sem"]), color=CAT[i],
                    marker=MARKS[i], ms=4, capsize=2)
        ax.annotate(label, (mid[-1], d["slope"][-1]), xytext=(6, 0),
                    textcoords="offset points", va="center", color=INK)
    ax.set_xlim(0.5, 4.5)
    ax.set_xlabel("ordem do momento q")
    ax.set_ylabel("dσ(q)/dq")
    ax.yaxis.set_major_formatter(comma(2))
    save(fig, "fig5_momentos")


def fig_transient(sizes):
    fig, ax = plt.subplots(figsize=(3.8, 2.6))
    for i, L in enumerate(sizes):
        d = load(L)
        y = d["density"].mean(0)
        t = np.arange(1, y.size + 1) * int(d["density_step"]) / L**2
        ax.plot(t, y, color=BLUES[i % len(BLUES)], label=f"L = {L}")
    ax.set_xlim(0, 10)
    ax.set_xlabel("grãos adicionados / L²")
    ax.set_ylabel("densidade média de grãos")
    ax.yaxis.set_major_formatter(comma(1))
    ax.legend(ncol=2)
    save(fig, "fig6_transiente")


def main():
    """Gera todas as figuras. Requer results/summary.json."""
    FIGURES.mkdir(exist_ok=True)
    summary = json.loads((RESULTS / "summary.json").read_text())
    sizes = available_sizes()
    fig_state(sizes)
    fig_book(sizes)
    fig_distributions(sizes)
    fig_tau(summary)
    fig_moments(summary)
    fig_transient(sizes)
    print("Figuras em", FIGURES)
