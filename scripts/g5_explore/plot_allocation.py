"""G5-EXPLORE-ALLOC-01: figures for the allocation-arm comparison. EXPLORE / DEVELOPMENT only.

Purpose: draw sibling bleed (truth = 0) and planted-molecule recovery (truth = 1) per arm and level from the
         tables that score_allocation.py wrote. Each point is one planted cell block; bars are the 95 % cell
         bootstrap interval. Plotting only: no numbers are computed here beyond axis limits.
Run:     python scripts/g5_explore/plot_allocation.py --root DATA/runs/round_2026-12-02_g5explore_allocation
Inputs:  ROOT/score/bleed.tsv     [score_allocation.py]
         ROOT/score/recovery.tsv  [score_allocation.py]
Outputs: ROOT/score/fig_sibling_bleed.png  bleed per arm x level, one panel per block strain
         ROOT/score/fig_recovery.png       EBV-1 and EBV-2 recovery vs level, per arm
         ROOT/score/fig_recovery_other.png the five other planted genomes
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

EBV1, EBV2 = "NC_007605.1", "NC_009334.1"
NAMES = {EBV1: "EBV-1 (NC_007605.1)", EBV2: "EBV-2 (NC_009334.1)"}
ARM_ORDER = [
    "host-conservative",
    "em-cell",
    "em-cell-af",
    "host-conservative-em-cell-af",
    "em-global",
    "unique-weighted",
    "em-cell-af_parsimony",
    "host-conservative-em-cell-af_parsimony",
]
COLOURS = dict(zip(ARM_ORDER, plt.get_cmap("tab10").colors[: len(ARM_ORDER)], strict=True))
LEVELS = [10, 100, 1000]

ap = argparse.ArgumentParser()
ap.add_argument("--root", type=Path, required=True)
ROOT = ap.parse_args().root / "score"
bleed = pd.read_csv(ROOT / "bleed.tsv", sep="\t")
recovery = pd.read_csv(ROOT / "recovery.tsv", sep="\t")


def dodge(arm: str, level: int) -> float:
    """x position on a log axis: the level, shifted a little per arm so the intervals do not overlap."""
    return level * 10 ** ((ARM_ORDER.index(arm) - (len(ARM_ORDER) - 1) / 2) * 0.03)


def draw(ax, frame: pd.DataFrame, value: str, lo: str, hi: str) -> None:
    for arm, d in frame.groupby("arm"):
        x = np.array([dodge(arm, lv) for lv in d["level"]])
        ax.errorbar(
            x, d[value], yerr=[d[value] - d[lo], d[hi] - d[value]], fmt="o", ms=3.5, lw=0.8,
            color=COLOURS[arm], label=arm, capsize=1.5,
        )
    ax.set_xscale("log")
    ax.set_xticks(LEVELS, [str(v) for v in LEVELS])
    ax.minorticks_off()
    ax.set_xlabel("planted molecules per genome (level)")


# Bleed -----------------------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, (direction, d) in zip(axes, bleed.groupby("direction", sort=False), strict=True):
    draw(ax, d, "estimate", "ci_lo", "ci_hi")
    ax.axhline(0, color="black", lw=0.8, ls="--")
    ax.set_title(direction.replace(" blocks -> ", " blocks: ").replace(" share", " (wrong sibling)"), fontsize=8)
axes[0].set_ylabel("wrong-sibling share of planted-cell EBV molecules\n(planted minus twin; truth = 0)", fontsize=8)
axes[1].legend(fontsize=6, loc="upper right", frameon=False)
fig.suptitle("EXPLORE / development only: one library, exact planted reads, one block per point", fontsize=8)
fig.tight_layout()
fig.savefig(ROOT / "fig_sibling_bleed.png", dpi=150)
plt.close(fig)


# Recovery --------------------------------------------------------------------------------------
def recovery_figure(genomes: list[str], name: str, ncols: int) -> None:
    nrows = int(np.ceil(len(genomes) / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(4.6 * ncols, 3.6 * nrows), sharey=True, squeeze=False)
    for ax, genome in zip(axes.ravel(), genomes, strict=False):
        draw(ax, recovery[recovery["genome"] == genome], "recovery", "ci_lo", "ci_hi")
        ax.axhline(1, color="black", lw=0.8, ls="--")
        ax.set_title(NAMES.get(genome, genome), fontsize=8)
    for ax in axes.ravel()[len(genomes):]:
        ax.set_visible(False)
    for ax in axes[:, 0]:
        ax.set_ylabel("recovered / planted molecules\n(planted minus twin; truth = 1)")
    axes[0, -1].legend(fontsize=6, loc="best", frameon=False)
    fig.suptitle("EXPLORE / development only: one library, exact planted reads, one block per point", fontsize=8)
    fig.tight_layout()
    fig.savefig(ROOT / name, dpi=150)
    plt.close(fig)


recovery_figure([EBV1, EBV2], "fig_recovery.png", 2)
others = sorted(set(recovery["genome"]) - {EBV1, EBV2})
recovery_figure(others, "fig_recovery_other.png", 3)
