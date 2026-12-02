"""G5-EXPLORE-ALLOC-02: library-level aggregation of the allocation arms. EXPLORE / DEVELOPMENT only.

Purpose: per library and arm, (1) allocation L1 error against the planted counts, (2) wrong-sibling share
         (EBV-1 <-> EBV-2) and HHV-6B -> HHV-6A share, and (3) the paired difference in L1 error from
         host-conservative-em-cell-af with a bootstrap over LIBRARIES (never cells; RES-02). Plants are exact
         reads, so these numbers are easier than real data. Nothing here feeds a G5 choice.
Run:     python scripts/g5_explore/aggregate_allocation.py --libs analysis/.../libs_scored.tsv --out OUTDIR
Inputs:  libs_scored.tsv  lib, series, score_dir   [one row per library; score_dir holds block_cell_delta.tsv.gz
                          and bleed.tsv from score_allocation.py, with --extra-genomes NC_001664.4]
Outputs: OUT/l1_by_library.tsv   lib, series, arm, level (all or 10/100/1000), l1_per_planted, planted_molecules
         OUT/sibling_by_library.tsv  lib, arm, measure, level, share (wrong-sibling molecules per planted molecule)
         OUT/paired_vs_default.tsv   arm, level, mean_diff, ci_lo, ci_hi, n_libraries, n_better, n_worse,
                          ci_excludes_0, series_mean_diff, series_ci_lo, series_ci_hi
         OUT/l1_arm_summary.tsv      arm, level, mean_l1, ci_lo, ci_hi (library bootstrap)
         OUT/agg_meta.json           seed, n_boot, reference arm, libraries
"""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

# Parameters -----------------------------------------------------------------------------------
SEED = 20261203  # library bootstrap seed
N_BOOT = 10000  # resamples of libraries; 95 % percentile interval
REFERENCE = "host-conservative-em-cell-af"  # the current default and tie-breaker
EBV1, EBV2, HHV6B, HHV6A = "NC_007605.1", "NC_009334.1", "AF157706.1", "NC_001664.4"

ap = argparse.ArgumentParser()
ap.add_argument("--libs", type=Path, required=True)
ap.add_argument("--out", type=Path, required=True)
args = ap.parse_args()
out = args.out
out.mkdir(parents=True, exist_ok=False)  # a run dir is never overwritten

libs = pd.read_csv(args.libs, sep="\t")
rng = np.random.default_rng(SEED)

# Per-library L1 error and sibling shares ---------------------------------------------------------
l1_rows, sib_rows = [], []
for lib in libs.itertuples():
    delta = pd.read_csv(Path(lib.score_dir) / "block_cell_delta.tsv.gz", sep="\t")
    planted_genomes = sorted(delta["block_genome"].unique())
    # truth is n_planted on the block genome and 0 on every other planted genome
    delta["truth"] = np.where(delta["genome"] == delta["block_genome"], delta["n_planted"], 0)
    on_set = delta[delta["genome"].isin(planted_genomes)].copy()
    on_set["abs_err"] = (on_set["delta"] - on_set["truth"]).abs()
    per_cell = on_set.groupby(["arm", "level", "cb"], as_index=False).agg(
        abs_err=("abs_err", "sum"), n_planted=("n_planted", "first")
    )
    for level, part in [("all", per_cell), *[(str(lv), g) for lv, g in per_cell.groupby("level")]]:
        s = part.groupby("arm").agg(err=("abs_err", "sum"), planted=("n_planted", "sum"))
        for arm, r in s.iterrows():
            l1_rows.append(
                dict(lib=lib.lib, series=lib.series, arm=arm, level=level,
                     l1_per_planted=r["err"] / r["planted"], planted_molecules=r["planted"])
            )
    # wrong molecules per planted molecule inside each block (own block cells only)
    blocks = delta.groupby(["arm", "block_genome", "level", "genome"], as_index=False).agg(
        d=("delta", "sum"), planted=("n_planted", "sum")
    )
    for r in blocks.itertuples():
        pairs = {(EBV1, EBV2): "EBV-1 -> EBV-2", (EBV2, EBV1): "EBV-2 -> EBV-1", (HHV6B, HHV6A): "HHV-6B -> HHV-6A"}
        measure = pairs.get((r.block_genome, r.genome))
        if measure:
            # planted = n_planted summed over the block's cells, once per called genome
            sib_rows.append(
                dict(lib=lib.lib, arm=r.arm, measure=measure, level=r.level, share=r.d / r.planted)
            )
l1 = pd.DataFrame(l1_rows)
sib = pd.DataFrame(sib_rows)
l1.to_csv(out / "l1_by_library.tsv", sep="\t", index=False)
sib.to_csv(out / "sibling_by_library.tsv", sep="\t", index=False)


# Bootstrap over libraries -------------------------------------------------------------------------
def boot_mean(values: np.ndarray, idx: np.ndarray) -> tuple[float, float, float]:
    """Mean and percentile CI of values over the resamples idx (B x n) of libraries or series."""
    means = values[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return values.mean(), lo, hi


wide = l1.pivot_table(index=["level", "lib", "series"], columns="arm", values="l1_per_planted")
summ_rows, diff_rows, paired_rows = [], [], []
for level, d in wide.groupby(level="level"):
    d = d.droplevel("level")
    # one set of resamples per level, shared by every arm, so arms are comparable
    idx_lib = rng.integers(0, len(d), (N_BOOT, len(d)))
    n_series = d.index.get_level_values("series").nunique()
    idx_series = rng.integers(0, n_series, (N_BOOT, n_series))
    for arm in d.columns:
        m, lo, hi = boot_mean(d[arm].to_numpy(), idx_lib)
        summ_rows.append(dict(arm=arm, level=level, mean_l1=m, ci_lo=lo, ci_hi=hi, n_libraries=len(d)))
        diff = (d[arm] - d[REFERENCE]).rename("diff").reset_index()
        m, lo, hi = boot_mean(diff["diff"].to_numpy(), idx_lib)
        # sensitivity: libraries of one series (the four KSHV libraries) count once
        by_series = diff.groupby("series")["diff"].mean().sort_index().to_numpy()
        sm, slo, shi = boot_mean(by_series, idx_series)
        diff_rows.append(
            dict(arm=arm, level=level, mean_diff=m, ci_lo=lo, ci_hi=hi, n_libraries=len(diff),
                 n_better=int((diff["diff"] < 0).sum()), n_worse=int((diff["diff"] > 0).sum()),
                 ci_excludes_0=bool(lo > 0 or hi < 0), series_mean_diff=sm, series_ci_lo=slo,
                 series_ci_hi=shi, n_series=len(by_series))
        )
        paired_rows.append(diff.assign(arm=arm, level=level))
pd.concat(paired_rows).to_csv(out / "paired_by_library.tsv", sep="\t", index=False)
pd.DataFrame(summ_rows).to_csv(out / "l1_arm_summary.tsv", sep="\t", index=False)
pd.DataFrame(diff_rows).to_csv(out / "paired_vs_default.tsv", sep="\t", index=False)
meta = dict(seed=SEED, n_boot=N_BOOT, reference=REFERENCE, libraries=libs["lib"].tolist(),
            series=libs["series"].tolist(), label="explore / development")
(out / "agg_meta.json").write_text(json.dumps(meta, indent=2))
