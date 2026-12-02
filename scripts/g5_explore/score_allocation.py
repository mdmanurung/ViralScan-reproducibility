"""G5-EXPLORE-ALLOC-01/-02: score multimap allocation arms on planted truth. EXPLORE / DEVELOPMENT only.

Purpose: per arm, (a) sibling bleed between EBV-1 (NC_007605.1) and EBV-2 (NC_009334.1) inside pure-strain
         planted cell blocks and (c) recovery of planted molecules per genome and level. Counts are the
         planted run minus the unplanted twin per cell (the library is EBV-positive), summed per genome.
         Unit = planted cell block (one genome x level); the cell bootstrap resamples cells inside a block,
         with the same draws for every arm. Nothing here feeds a G5 choice (protocol R2.2, DEV-042).
Run:     python scripts/g5_explore/score_allocation.py --root DATA/runs/round_2026-12-02_g5explore_allocation
         (default sample SRR12682296 and EBV truth; other libraries: --sample S --truth PATH/plant/truth.tsv;
         --extra-genomes adds unplanted genomes to the delta table, e.g. NC_001664.4 for HHV-6A;
         --score-dir sets the output folder, default ROOT/score;
         --zero-missing-cells scores a planted cell absent from the matrix as zero instead of failing)
Inputs:  ROOT/{planted,unplanted}/<arm>/SAMPLE/kb-python/counts_unfiltered/adata_multimap.h5ad  [run_arm.sh]
         ROOT/planted/<arm>/SAMPLE/results/virus_identity.tsv  gene_id -> genome_accession  [viralscan run]
         TRUTH  plant/truth.tsv, one row per planted read: genome, level, cb  [plant step, dsr_round2c]
Outputs: ROOT/score/block_cell_delta.tsv.gz  arm, genome, level, cb, delta (planted - twin), n_planted
         ROOT/score/bleed.tsv     arm, direction, level, estimate (wrong-sibling share), ci_lo, ci_hi, n_cells,
                          planted_molecules, wrong_per_planted (+ CI), own_delta, wrong_delta (block sums)
         ROOT/score/recovery.tsv  arm, genome, level, recovery, ci_lo, ci_hi, n_cells, planted_molecules
         ROOT/score/score_meta.json  seed, n_boot, arms, paths
"""

import argparse
import json
from pathlib import Path

import anndata as ad
import numpy as np
import pandas as pd

# Parameters -----------------------------------------------------------------------------------
SAMPLE = "SRR12682296"  # default library: the ALLOC-01 EBV run
SEED = 20261202  # bootstrap seed; per-block streams are spawned from (SEED, block index)
N_BOOT = 1000  # protocol-style cell bootstrap; CI = 2.5 / 97.5 percentiles
EBV1, EBV2 = "NC_007605.1", "NC_009334.1"
ARMS = [
    "host-conservative",
    "em-cell",
    "em-cell-af",
    "host-conservative-em-cell-af",
    "em-global",
    "unique-weighted",
    "em-cell-af_parsimony",
    "host-conservative-em-cell-af_parsimony",
]
TRUTH = Path(
    "/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/work/"
    f"dsr_round2c/runs/ebv/sens07/{SAMPLE}/plant/truth.tsv"
)

ap = argparse.ArgumentParser()
ap.add_argument("--root", type=Path, required=True)
ap.add_argument("--truth", type=Path, default=TRUTH)
ap.add_argument("--sample", default=SAMPLE)
ap.add_argument("--extra-genomes", nargs="*", default=[])
ap.add_argument("--score-dir", type=Path, default=None)
ap.add_argument("--zero-missing-cells", action="store_true")
args = ap.parse_args()
ROOT = args.root
SAMPLE = args.sample
score_dir = args.score_dir or ROOT / "score"
score_dir.mkdir(parents=True, exist_ok=False)  # a run dir is never overwritten

# Truth -----------------------------------------------------------------------------------------
truth = pd.read_csv(args.truth, sep="\t", usecols=["genome", "level", "cb"])
n_planted = truth.groupby(["genome", "level", "cb"]).size().rename("n_planted").reset_index()
# each cell belongs to one block (pure-strain blocks)
if n_planted["cb"].duplicated().any():
    raise ValueError("a planted cell belongs to more than one genome x level block")
genomes = sorted(truth["genome"].unique())
called_genomes = genomes + [g for g in args.extra_genomes if g not in genomes]

identity = pd.read_csv(
    ROOT / "planted" / ARMS[0] / SAMPLE / "results" / "virus_identity.tsv",
    sep="\t",
    dtype=str,
    keep_default_na=False,
)
viral = identity.query("viral == 'true'")
gene_to_genome = dict(zip(viral["gene_id"], viral["genome_accession"], strict=True))


# Per-arm twin-subtracted counts ----------------------------------------------------------------
def genome_counts(run: str, arm: str) -> pd.DataFrame:
    """Planted-block cells x genome matrix of molecules under the arm's selected method."""
    path = (
        ROOT / run / arm / SAMPLE / "kb-python" / "counts_unfiltered" / "adata_multimap.h5ad"
    )
    a = ad.read_h5ad(path, backed="r")
    cols = [i for i, g in enumerate(a.var_names) if gene_to_genome.get(g) in called_genomes]
    rows = a.obs_names.get_indexer(n_planted["cb"])
    missing = rows < 0
    if missing.any() and not args.zero_missing_cells:
        raise ValueError(f"{path}: planted cells missing from the matrix")
    # a planted barcode off the chemistry whitelist never reaches the matrix: its molecules are lost
    # before allocation, so every arm scores it as zero recovered (--zero-missing-cells)
    x = a[rows[~missing], cols].to_memory().X
    x = x.toarray() if hasattr(x, "toarray") else np.asarray(x)
    x = np.insert(x, np.flatnonzero(missing) - np.arange(missing.sum()), 0, axis=0)
    labels = np.array([gene_to_genome[g] for g in a.var_names[cols]])
    out = np.column_stack([x[:, labels == g].sum(axis=1) for g in called_genomes])
    return pd.DataFrame(out, index=n_planted["cb"], columns=called_genomes)


blocks = n_planted[["genome", "level"]].drop_duplicates().sort_values(["genome", "level"])
deltas = []
for arm in ARMS:
    d = genome_counts("planted", arm) - genome_counts("unplanted", arm)
    long = d.rename_axis("cb").reset_index().melt(id_vars="cb", var_name="called", value_name="delta")
    deltas.append(long.assign(arm=arm))
delta = pd.concat(deltas, ignore_index=True)
delta = delta.merge(n_planted, on="cb", how="left", validate="m:1")
delta.rename(columns={"genome": "block_genome", "called": "genome"}, inplace=True)
delta[["arm", "block_genome", "level", "cb", "genome", "delta", "n_planted"]].to_csv(
    score_dir / "block_cell_delta.tsv.gz", sep="\t", index=False
)


# Cell bootstrap per block ----------------------------------------------------------------------
def boot_ratio(num: np.ndarray, den: np.ndarray, idx: np.ndarray) -> tuple[float, float, float]:
    """Estimate and percentile CI of sum(num) / sum(den) over cell resamples idx (B x n)."""
    est = num.sum() / den.sum() if den.sum() > 0 else np.nan
    bn, bd = num[idx].sum(axis=1), den[idx].sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        r = np.where(bd > 0, bn / bd, np.nan)
    lo, hi = np.nanpercentile(r, [2.5, 97.5])
    return est, lo, hi


bleed_rows, recovery_rows = [], []
for b, (genome, level) in enumerate(blocks.itertuples(index=False)):
    cells = n_planted.query("genome == @genome and level == @level")
    idx = np.random.default_rng([SEED, b]).integers(0, len(cells), (N_BOOT, len(cells)))
    for arm in ARMS:
        sub = delta.query("arm == @arm and block_genome == @genome and level == @level")
        wide = sub.pivot(index="cb", columns="genome", values="delta").loc[cells["cb"]]
        planted = cells["n_planted"].to_numpy(float)
        est, lo, hi = boot_ratio(wide[genome].to_numpy(float), planted, idx)
        recovery_rows.append(
            dict(arm=arm, genome=genome, level=level, recovery=est, ci_lo=lo, ci_hi=hi,
                 n_cells=len(cells), planted_molecules=planted.sum())
        )
        if genome in (EBV1, EBV2):
            other = EBV2 if genome == EBV1 else EBV1
            own, wrong = wide[genome].to_numpy(float), wide[other].to_numpy(float)
            est, lo, hi = boot_ratio(wrong, own + wrong, idx)
            # wrong-sibling molecules per planted molecule: the same numerator over a denominator that stays
            # positive, because the share denominator (own + wrong) can sit near 0 at level 10
            pp, pp_lo, pp_hi = boot_ratio(wrong, planted, idx)
            bleed_rows.append(
                dict(arm=arm, direction=f"{genome} blocks -> {other} share", level=level,
                     estimate=est, ci_lo=lo, ci_hi=hi, n_cells=len(cells),
                     planted_molecules=planted.sum(), wrong_per_planted=pp, pp_ci_lo=pp_lo,
                     pp_ci_hi=pp_hi, own_delta=own.sum(), wrong_delta=wrong.sum())
            )

pd.DataFrame(bleed_rows).to_csv(score_dir / "bleed.tsv", sep="\t", index=False)
pd.DataFrame(recovery_rows).to_csv(score_dir / "recovery.tsv", sep="\t", index=False)
meta = dict(
    seed=SEED, n_boot=N_BOOT, arms=ARMS, truth=str(args.truth), sample=SAMPLE,
    extra_genomes=args.extra_genomes,
    zero_missing_cells=args.zero_missing_cells, label="explore / development",
)
(score_dir / "score_meta.json").write_text(json.dumps(meta, indent=2))
