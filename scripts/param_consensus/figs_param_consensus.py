"""PARAM-CONSENSUS-01: the planned figures (explore / development). One subcommand per figure.

Purpose: draw the figures of design section 8 from saved tables. Each figure writes its source table next to the png.
         Points are libraries, replicates or cells where they exist; bars or lines are named summaries. Open every
         figure before a conclusion cites it. Until then a conclusion is `unsupported: no inspected figure`.
Run:     python figs_param_consensus.py FIGURE --table TABLE.tsv --out ANALYSIS_DIR
         FIGURE: pareto | bleed | mock_fp | reliability | ablation | resolution | runtime | recall_load
Inputs:  pareto       arm, bleed, recall, fp_per_10k            (one row per arm; bleed lower, recall higher is better)
         bleed        arm, library, share                       (wrong-sibling or EBV-2/HHV-6A share; one point per library or replicate)
         mock_fp      arm, virus, kind, per_10k, lo, hi         (score_arms.py mock output)
         reliability  arm, confidence, accuracy, n              (consensus_fit.py calibration_bins.tsv)
         ablation     subset, log_loss, wrong_sibling_share     (consensus_fit.py ablation.tsv)
         resolution   library, resolution, small_thresh, share  (real-library resolution x small-thresh sweep)
         runtime      arm, elapsed_s, maxrss_gb                 (sacct export)
         recall_load  arm, load, recall, lo, hi                 (per-load recall with interval)
Outputs: ANALYSIS_DIR/fig_<name>.png and fig_<name>_source.tsv
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from common import LABEL
from score_arms import non_dominated

plt.rcParams.update({"font.size": 7, "axes.spines.top": False, "axes.spines.right": False})


def finish(fig, out, name, table, title):
    fig.suptitle(f"{title}  [{LABEL}]", fontsize=7)
    fig.tight_layout()
    fig.savefig(out / f"fig_{name}.png", dpi=150)
    table.to_csv(out / f"fig_{name}_source.tsv", sep="\t", index=False)
    plt.close(fig)


def pareto(t, out):
    t = t.assign(on_front=non_dominated(t, ["bleed", "fp_per_10k"], ["recall"]))
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.4))
    for a, y, lab in (
        (ax[0], "bleed", "sibling bleed (lower is better)"),
        (ax[1], "fp_per_10k", "mock FP per 10k cells (lower is better)"),
    ):
        a.scatter(t.recall, t[y], c=np.where(t.on_front, "tab:red", "grey"), s=18)
        for r in t.itertuples():
            a.annotate(r.arm, (r.recall, getattr(r, y)), fontsize=5)
        a.set(xlabel="recall at low load (higher is better)", ylabel=lab)
    finish(
        fig,
        out,
        "pareto_bleed_recall_fp",
        t,
        "Pareto view; red = not dominated on bleed, FP and recall (no arm is named best)",
    )


def bleed(t, out):
    order = t.groupby("arm").share.mean().sort_values().index.tolist()
    fig, ax = plt.subplots(figsize=(6, 3.2))
    mean = t.groupby("arm").share.mean().reindex(order)
    ax.bar(range(len(order)), mean.values, color="lightgrey", label="mean over libraries")
    for i, arm in enumerate(order):
        pts = t[t.arm == arm].share
        ax.scatter(np.full(len(pts), i) + np.linspace(-0.15, 0.15, len(pts)), pts, s=8, c="k")
    ax.set(
        xticks=range(len(order)),
        xticklabels=order,
        ylabel="minor-strain share of called molecules (bars from 0)",
    )
    ax.tick_params(axis="x", rotation=60)
    finish(
        fig, out, "sibling_bleed", t, "Sibling bleed per arm; points are libraries or replicates"
    )


def mock_fp(t, out):
    fig, ax = plt.subplots(1, 2, figsize=(8, 3.2), sharey=False)
    for a, kind in zip(ax, ("molecules", "cells")):
        sub = t[t.kind == kind].reset_index(drop=True)
        a.errorbar(
            range(len(sub)),
            sub.per_10k,
            yerr=[sub.per_10k - sub.lo, sub.hi - sub.per_10k],
            fmt="o",
            ms=3,
            lw=0.6,
        )
        a.set(
            xticks=range(len(sub)),
            xticklabels=sub.arm + ":" + sub.virus,
            ylabel=f"false {kind} per 10k cells (exact Poisson 95 %)",
            ylim=(0, None),
        )
        a.tick_params(axis="x", rotation=70, labelsize=5)
    finish(
        fig,
        out,
        "mock_fp_per_10k",
        t,
        "Mock libraries: upper bound on method FP (includes ambient RNA and barcode swapping)",
    )


def reliability(t, out):
    fig, ax = plt.subplots(figsize=(3.6, 3.4))
    ax.plot([0, 1], [0, 1], c="k", lw=0.5)
    for arm, g in t.groupby("arm"):
        ax.plot(g.confidence, g.accuracy, marker="o", ms=2, lw=0.7, label=arm)
    ax.set(
        xlabel="mean posterior of the called class",
        ylabel="observed accuracy",
        xlim=(0, 1),
        ylim=(0, 1),
        aspect=1,
    )
    ax.legend(fontsize=4)
    finish(fig, out, "calibration", t, "Reliability on viral-candidate molecules")


def ablation(t, out):
    fig, ax = plt.subplots(1, 2, figsize=(6, 3))
    for a, col, lab in (
        (ax[0], "log_loss", "held-out log-loss"),
        (ax[1], "wrong_sibling_share", "wrong-sibling share"),
    ):
        a.bar(t.subset, t[col], color="lightgrey")
        a.set(ylabel=lab)
        a.tick_params(axis="x", rotation=40)
    finish(fig, out, "ablation_families", t, "Family ablation: which family carries any gain")


def resolution(t, out):
    t = t.assign(small_thresh=t.small_thresh.astype(str))
    fig, ax = plt.subplots(figsize=(6, 3.2))
    for i, (key, g) in enumerate(t.groupby("small_thresh")):
        piv = g.pivot_table(index="resolution", columns="library", values="share")
        for lib in piv.columns:
            ax.scatter(
                np.arange(len(piv)) + 0.15 * i,
                piv[lib],
                s=12,
                label=f"{lib}, small-thresh {key}",
                marker="os"[i % 2],
            )
        ax.set_xticks(range(len(piv)))
        ax.set_xticklabels(piv.index, rotation=30)
    ax.set(ylabel="minor-strain share of viral molecules")
    ax.legend(fontsize=4)
    finish(
        fig,
        out,
        "resolution_x_smallthresh",
        t,
        "alevin-fry resolution x small-thresh on real libraries (shares, not accuracy)",
    )


def runtime(t, out):
    fig, ax = plt.subplots(1, 2, figsize=(7, 3.2))
    ax[0].barh(t.arm, t.elapsed_s / 60)
    ax[0].set(xlabel="elapsed minutes at 16 threads")
    ax[1].barh(t.arm, t.maxrss_gb)
    ax[1].set(xlabel="peak memory (GB)")
    finish(fig, out, "runtime_memory", t, "Runtime and peak memory (sacct)")


def recall_load(t, out):
    fig, ax = plt.subplots(figsize=(5, 3.2))
    for arm, g in t.groupby("arm"):
        g = g.sort_values("load")
        ax.errorbar(
            g.load,
            g.recall,
            yerr=[g.recall - g.lo, g.hi - g.recall],
            marker="o",
            ms=2,
            lw=0.6,
            label=arm,
        )
    ax.set(xscale="log", xlabel="viral molecules per cell", ylabel="recall", ylim=(0, 1.02))
    ax.legend(fontsize=4)
    finish(fig, out, "recall_by_load", t, "Recall by load")


FIGS = dict(
    pareto=pareto,
    bleed=bleed,
    mock_fp=mock_fp,
    reliability=reliability,
    ablation=ablation,
    resolution=resolution,
    runtime=runtime,
    recall_load=recall_load,
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("figure", choices=sorted(FIGS))
    ap.add_argument("--table", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)  # one analysis dir holds many figures
    FIGS[args.figure](pd.read_csv(args.table, sep="\t"), out)


if __name__ == "__main__":
    main()
