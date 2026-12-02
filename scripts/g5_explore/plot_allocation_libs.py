"""G5-EXPLORE-ALLOC-02: three figures from aggregate_allocation.py tables. EXPLORE / DEVELOPMENT only.

Purpose: (1) L1 error per arm, one point per library with the library-bootstrap mean and CI; (2) paired L1
         difference from host-conservative-em-cell-af per library with the library-bootstrap CI; (3) wrong-sibling
         and absent-sibling share by planted level, one line per library. Plotting only.
Run:     python scripts/g5_explore/plot_allocation_libs.py --agg OUTDIR
Inputs:  AGG/l1_by_library.tsv, l1_arm_summary.tsv, paired_by_library.tsv, paired_vs_default.tsv, sibling_by_library.tsv
Outputs: AGG/fig1_l1_by_arm.png, AGG/fig2_paired_vs_default.png, AGG/fig3_sibling_share.png
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REFERENCE = "host-conservative-em-cell-af"
ARM_ORDER = [
    "host-conservative", "em-cell", "em-cell-af", "host-conservative-em-cell-af", "em-global",
    "unique-weighted", "em-cell-af_parsimony", "host-conservative-em-cell-af_parsimony",
]
LEVELS = ["all", "10", "100", "1000"]
LEVEL_TITLE = {"all": "all levels (molecule-weighted)", "10": "level 10", "100": "level 100", "1000": "level 1000"}

ap = argparse.ArgumentParser()
ap.add_argument("--agg", type=Path, required=True)
AGG = ap.parse_args().agg
l1 = pd.read_csv(AGG / "l1_by_library.tsv", sep="\t", dtype={"level": str})
summ = pd.read_csv(AGG / "l1_arm_summary.tsv", sep="\t", dtype={"level": str})
paired = pd.read_csv(AGG / "paired_by_library.tsv", sep="\t", dtype={"level": str})
pvd = pd.read_csv(AGG / "paired_vs_default.tsv", sep="\t", dtype={"level": str})
sib = pd.read_csv(AGG / "sibling_by_library.tsv", sep="\t")
libs = sorted(l1["lib"].unique())
COL = dict(zip(libs, plt.get_cmap("tab10").colors, strict=False))
FOOT = "EXPLORE / development only: exact planted reads, error rate 0; the four KSHV libraries may be one series"

# Figure 1 -------------------------------------------------------------------------------------
fig, axes = plt.subplots(1, 4, figsize=(18, 5.2), sharey=False)
for ax, level in zip(axes, LEVELS, strict=True):
    s = summ[summ["level"] == level].set_index("arm").loc[ARM_ORDER]
    x = np.arange(len(ARM_ORDER))
    for lib in libs:
        d = l1[(l1["level"] == level) & (l1["lib"] == lib)].set_index("arm").loc[ARM_ORDER]
        ax.scatter(x - 0.15, d["l1_per_planted"], s=14, color=COL[lib], label=lib, zorder=3)
    ax.errorbar(x + 0.15, s["mean_l1"], yerr=[s["mean_l1"] - s["ci_lo"], s["ci_hi"] - s["mean_l1"]],
                fmt="D", color="black", ms=4, capsize=2, lw=1, label="library mean, 95% bootstrap CI")
    ax.set_xticks(x, ARM_ORDER, rotation=60, ha="right", fontsize=7)
    ax.set_title(LEVEL_TITLE[level], fontsize=9)
    ax.set_ylim(bottom=0)
axes[0].set_ylabel("L1 error / planted molecules\n(sum over cells and 7 planted genomes)")
h, lab = axes[0].get_legend_handles_labels()
fig.legend(h, lab, fontsize=7, frameon=False, loc="lower center", ncol=7)
fig.suptitle(f"L1 allocation error per arm, one point per library. {FOOT}", fontsize=8)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(AGG / "fig1_l1_by_arm.png", dpi=150)
plt.close(fig)

# Figure 2 -------------------------------------------------------------------------------------
others = [a for a in ARM_ORDER if a != REFERENCE]
fig, axes = plt.subplots(1, 4, figsize=(18, 5.2))
for ax, level in zip(axes, LEVELS, strict=True):
    x = np.arange(len(others))
    for lib in libs:
        d = paired[(paired["level"] == level) & (paired["lib"] == lib)].set_index("arm").loc[others]
        ax.scatter(x - 0.15, d["diff"], s=14, color=COL[lib], label=lib, zorder=3)
    s = pvd[pvd["level"] == level].set_index("arm").loc[others]
    ax.errorbar(x + 0.15, s["mean_diff"], yerr=[s["mean_diff"] - s["ci_lo"], s["ci_hi"] - s["mean_diff"]],
                fmt="D", color="black", ms=4, capsize=2, lw=1, label="library mean, 95% bootstrap CI")
    ax.axhline(0, color="black", lw=0.8, ls="--")
    ax.set_xticks(x, others, rotation=60, ha="right", fontsize=7)
    ax.set_title(LEVEL_TITLE[level], fontsize=9)
axes[0].set_ylabel(f"L1 error minus L1 error of {REFERENCE}\n(below 0: arm better than the default)", fontsize=8)
h, lab = axes[0].get_legend_handles_labels()
fig.legend(h, lab, fontsize=7, frameon=False, loc="lower center", ncol=7)
fig.suptitle(f"Paired difference from the default per library. {FOOT}", fontsize=8)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(AGG / "fig2_paired_vs_default.png", dpi=150)
plt.close(fig)

# Figure 3 -------------------------------------------------------------------------------------
measures = ["EBV-1 -> EBV-2", "EBV-2 -> EBV-1", "HHV-6B -> HHV-6A"]
fig, axes = plt.subplots(3, len(ARM_ORDER), figsize=(24, 9), sharey="row", sharex=True)
for i, measure in enumerate(measures):
    for j, arm in enumerate(ARM_ORDER):
        ax = axes[i, j]
        for lib in libs:
            d = sib[(sib["measure"] == measure) & (sib["arm"] == arm) & (sib["lib"] == lib)].sort_values("level")
            ax.plot(d["level"], d["share"], marker="o", ms=3, lw=1, color=COL[lib], label=lib)
        ax.axhline(0, color="black", lw=0.6, ls="--")
        ax.set_xscale("log")
        ax.set_xticks([10, 100, 1000], ["10", "100", "1000"])
        ax.minorticks_off()
        if i == 0:
            ax.set_title(arm, fontsize=7)
        if j == 0:
            ax.set_ylabel(f"{measure}\nwrong molecules / planted", fontsize=8)
        if i == 2:
            ax.set_xlabel("planted level", fontsize=7)
axes[0, -1].legend(fontsize=6, frameon=False)
fig.suptitle(f"Sibling and absent-sibling share by planted level, one line per library. {FOOT}", fontsize=9)
fig.tight_layout()
fig.savefig(AGG / "fig3_sibling_share.png", dpi=150)
plt.close(fig)
