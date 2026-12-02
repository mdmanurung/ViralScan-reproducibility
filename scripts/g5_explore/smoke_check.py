"""G5-EXPLORE-ALLOC-02: smoke check, host-conservative must reproduce the source run's X matrix.

Purpose: per library, compare the planted host-conservative rerun with the source run's adata_multimap.h5ad.
Run:     python scripts/g5_explore/smoke_check.py --round DATA/runs/round_2026-12-03_g5explore_allocation02 --runs DATA/runs/work/dsr_round2c/runs
Inputs:  ROUND/scripts_snapshot/libs.tsv, ROUND/<lib>/planted/host-conservative/<sample>/kb-python/counts_unfiltered/adata_multimap.h5ad
         RUNS/<rel>/run_planted/<sample>/kb-python/counts_unfiltered/adata_multimap.h5ad  [source run]
Outputs: ROUND/smoke_check.tsv  lib, n_cells, n_genes, molecules, max_abs_diff
"""

import argparse
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--round", type=Path, required=True)
ap.add_argument("--runs", type=Path, required=True)
args = ap.parse_args()
libs = pd.read_csv(args.round / "scripts_snapshot" / "libs.tsv", sep="\t")
tail = Path("kb-python/counts_unfiltered/adata_multimap.h5ad")
rows = []
for lib in libs.itertuples():
    new = ad.read_h5ad(args.round / lib.lib / "planted" / "host-conservative" / lib.sample / tail)
    src = ad.read_h5ad(args.runs / lib.rel / "run_planted" / lib.sample / tail)
    if list(new.obs_names) != list(src.obs_names) or list(new.var_names) != list(src.var_names):
        raise ValueError(f"{lib.lib}: cell or gene names differ from the source run")
    diff = abs(new.X - src.X)
    rows.append(dict(lib=lib.lib, n_cells=new.n_obs, n_genes=new.n_vars,
                     molecules=float(src.X.sum()), max_abs_diff=float(diff.max())))
pd.DataFrame(rows).to_csv(args.round / "smoke_check.tsv", sep="\t", index=False)
print(pd.DataFrame(rows))
