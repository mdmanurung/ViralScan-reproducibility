"""CMP-SIMPLEAF-01: agreement between simpleaf (alevin-fry) and ViralScan on one library.

Both tools use the same 6175 cat42d viral cDNA records (see build_index.sh), so viral
differences come from mapping, cell calling and UMI resolution, not from the targets.

Outputs (in --out):
  per_virus.tsv   one row per virus seen by either tool
  per_gene.tsv    per viral gene molecules on the shared cells (ViralScan allocated + raw kb), for every virus
  cells.tsv       cell-set sizes and overlap
  fig_per_gene_<virus>.png, fig_per_virus.png

Usage:
  python compare.py --simpleaf AF_QUANT_DIR --viralscan RUN_SAMPLE_DIR --t2g panel.t2g --out OUT [--min-molecules N]
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.io
import scipy.sparse as sp
import yaml
from scipy.stats import pearsonr, spearmanr


def load_simpleaf(af_quant: Path) -> tuple[sp.csr_matrix, list[str], list[str]]:
    """Cells x genes molecule matrix; USA layers (S, U, A) are summed per gene."""
    alevin = af_quant / "alevin"
    mat = scipy.io.mmread(alevin / "quants_mat.mtx").tocsr()
    rows = (alevin / "quants_mat_rows.txt").read_text().split()
    cols = (alevin / "quants_mat_cols.txt").read_text().split()
    if mat.shape[1] == 3 * len(cols):
        g = len(cols)
        mat = mat[:, :g] + mat[:, g : 2 * g] + mat[:, 2 * g :]
    elif mat.shape[1] != len(cols):
        raise SystemExit(f"matrix has {mat.shape[1]} columns for {len(cols)} genes")
    if mat.shape[0] != len(rows):
        raise SystemExit(f"matrix has {mat.shape[0]} rows for {len(rows)} barcodes")
    return mat.tocsr(), rows, cols


def viral_maps(t2g: Path, identity: Path) -> tuple[dict[str, str], dict[str, str]]:
    """transcript -> ViralScan gene_id, and gene_id -> virus_name, for viral features only."""
    tx2gene = {}
    for line in t2g.read_text().splitlines():
        f = line.split("\t")
        if not f[0].startswith("ENST"):
            tx2gene[f[0]] = f[1]
    ident = pd.read_csv(identity, sep="\t", dtype=str, keep_default_na=False)
    ident = ident[ident["viral"].str.lower() == "true"]
    gene2virus = dict(zip(ident["gene_id"], ident["virus_name"], strict=True))
    return tx2gene, gene2virus


def viralscan_gene_matrix(sample_dir: Path, gene2virus: dict[str, str], name: str = "adata_multimap.h5ad") -> pd.DataFrame:
    """Molecules per viral gene and barcode: X of adata_multimap.h5ad (the run's allocation) or adata.h5ad (raw kb)."""
    import anndata as ad

    a = ad.read_h5ad(sample_dir / "kb-python" / "counts_unfiltered" / name)
    keep = [g for g in a.var_names if g in gene2virus]
    sub = a[:, keep]
    x = sub.X.tocsr() if sp.issparse(sub.X) else sp.csr_matrix(sub.X)
    nz = np.asarray(x.sum(axis=1)).ravel() > 0
    return pd.DataFrame(x[nz].toarray(), index=np.asarray(sub.obs_names)[nz], columns=keep)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--simpleaf", type=Path, required=True)
    ap.add_argument("--viralscan", type=Path, required=True, help="RUN/<sample> directory")
    ap.add_argument("--t2g", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--min-molecules", type=float, default=None, help="default: the run's infected_min_molecules")
    args = ap.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    res = args.viralscan / "results"

    cfg = yaml.safe_load((args.viralscan / "config.yaml").read_text())
    thr = args.min_molecules if args.min_molecules is not None else float(cfg["infected_min_molecules"])

    tx2gene, gene2virus = viral_maps(args.t2g, res / "virus_identity.tsv")

    # simpleaf, viral features only, aggregated to ViralScan gene_id
    mat, sa_cells, sa_cols = load_simpleaf(args.simpleaf)
    vidx = [i for i, c in enumerate(sa_cols) if c in tx2gene]
    sa_tx = pd.DataFrame(mat[:, vidx].toarray(), index=sa_cells, columns=[sa_cols[i] for i in vidx])
    sa_gene = sa_tx.T.groupby(lambda t: tx2gene[t]).sum().T
    sa_virus = sa_gene.T.groupby(lambda g: gene2virus.get(g, "unmapped")).sum().T
    sa_total = np.asarray(mat.sum(axis=1)).ravel()

    # ViralScan: called cells and headline per-cell viral molecules (multimap-allocated)
    vs_cells = pd.read_csv(res / "called_cells.tsv", sep="\t")["barcode"].astype(str).tolist()
    pcv = pd.read_csv(res / "per_cell_viral.tsv", sep="\t")
    pcv["barcode"] = pcv["barcode"].astype(str)
    vs_virus = pcv.pivot_table(index="barcode", columns="virus_name", values="viral_molecules_total_est", aggfunc="sum").fillna(0.0)
    vs_gene = viralscan_gene_matrix(args.viralscan, gene2virus)
    vs_gene_raw = viralscan_gene_matrix(args.viralscan, gene2virus, "adata.h5ad")

    sa_set, vs_set = set(sa_cells), set(vs_cells)
    shared = sorted(sa_set & vs_set)
    cells = pd.DataFrame(
        [{
            "simpleaf_knee_cells": len(sa_set),
            "viralscan_called_cells": len(vs_set),
            "shared_cells": len(shared),
            "jaccard": len(shared) / max(1, len(sa_set | vs_set)),
            "simpleaf_median_molecules_per_cell": float(np.median(sa_total)) if len(sa_total) else 0.0,
            "infected_min_molecules": thr,
        }]
    )
    cells.to_csv(out / "cells.tsv", sep="\t", index=False)

    viruses = sorted((set(sa_virus.columns) - {"unmapped"}) | set(vs_virus.columns))
    rows = []
    for v in viruses:
        sa_v = sa_virus[v] if v in sa_virus else pd.Series(0.0, index=sa_virus.index)
        vs_v = vs_virus[v] if v in vs_virus else pd.Series(dtype=float)
        vs_called = vs_v.reindex(vs_cells).fillna(0.0)
        sa_sh = sa_v.reindex(shared).fillna(0.0)
        vs_sh = vs_v.reindex(shared).fillna(0.0)
        inf_sa = set(sa_v.index[sa_v >= thr])
        inf_vs = set(vs_called.index[vs_called >= thr])
        rows.append({
            "virus_name": v,
            "simpleaf_molecules_knee_cells": float(sa_v.sum()),
            "viralscan_molecules_called_cells": float(vs_called.sum()),
            "simpleaf_molecules_shared_cells": float(sa_sh.sum()),
            "viralscan_molecules_shared_cells": float(vs_sh.sum()),
            "simpleaf_infected_cells": len(inf_sa),
            "viralscan_infected_cells": len(inf_vs),
            "infected_both": len(inf_sa & inf_vs),
            "infected_shared_simpleaf": int((sa_sh >= thr).sum()),
            "infected_shared_viralscan": int((vs_sh >= thr).sum()),
        })
    per_virus = pd.DataFrame(rows)
    per_virus = per_virus[(per_virus["simpleaf_molecules_knee_cells"] > 0) | (per_virus["viralscan_molecules_called_cells"] > 0)]
    per_virus = per_virus.sort_values("viralscan_molecules_called_cells", ascending=False)
    per_virus.to_csv(out / "per_virus.tsv", sep="\t", index=False)

    # per gene on shared cells: simpleaf (gene-level) vs ViralScan allocated (headline) and raw kb gene counts
    sa_g = sa_gene.reindex(shared).fillna(0.0).sum()
    vs_g = vs_gene.reindex(shared).fillna(0.0).sum()
    vs_raw = vs_gene_raw.reindex(shared).fillna(0.0).sum()
    genes = sorted(set(sa_g.index[sa_g > 0]) | set(vs_g.index[vs_g > 0]))
    per_gene = pd.DataFrame({
        "gene_id": genes,
        "virus_name": [gene2virus.get(g, "") for g in genes],
        "simpleaf_molecules": [float(sa_g.get(g, 0.0)) for g in genes],
        "viralscan_molecules": [float(vs_g.get(g, 0.0)) for g in genes],
        "viralscan_raw_kb_molecules": [float(vs_raw.get(g, 0.0)) for g in genes],
    })
    per_gene.to_csv(out / "per_gene.tsv", sep="\t", index=False)

    summary = {}
    for v, grp in per_gene.groupby("virus_name"):
        if len(grp) < 3:
            continue
        x, y = np.log1p(grp["viralscan_molecules"]), np.log1p(grp["simpleaf_molecules"])
        summary[v] = {
            "n_genes": int(len(grp)),
            "spearman": float(spearmanr(x, y).statistic),
            "pearson_log1p": float(pearsonr(x, y).statistic),
            "ratio_simpleaf_over_viralscan": float(grp["simpleaf_molecules"].sum() / max(1e-9, grp["viralscan_molecules"].sum())),
        }
        fig, ax = plt.subplots(figsize=(4.2, 4.2))
        ax.scatter(x, y, s=10, alpha=0.7)
        lim = max(float(x.max()), float(y.max())) * 1.05 + 0.1
        ax.plot([0, lim], [0, lim], lw=0.8, color="grey")
        ax.set_xlim(0, lim); ax.set_ylim(0, lim)
        ax.set_xlabel("ViralScan molecules (multimap-allocated), log1p")
        ax.set_ylabel("simpleaf molecules (S+U+A), log1p")
        ax.set_title(f"{v}\n{len(grp)} genes, {len(shared)} shared cells, rho={summary[v]['spearman']:.2f}", fontsize=9)
        fig.tight_layout()
        fig.savefig(out / f"fig_per_gene_{v.replace(' ', '_').replace('/', '_')}.png", dpi=150)
        plt.close(fig)
    (out / "per_gene_agreement.json").write_text(json.dumps(summary, indent=2))

    top = per_virus.head(8)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    ypos = np.arange(len(top))
    for ax, (a, b, lab) in zip(axes, [
        ("viralscan_molecules_called_cells", "simpleaf_molecules_knee_cells", "molecules, log1p"),
        ("viralscan_infected_cells", "simpleaf_infected_cells", f"infected cells (>= {thr:g} molecules)"),
    ], strict=True):
        ax.barh(ypos - 0.2, np.log1p(top[a]) if "molecules" in a else top[a], 0.4, label="ViralScan")
        ax.barh(ypos + 0.2, np.log1p(top[b]) if "molecules" in b else top[b], 0.4, label="simpleaf")
        ax.set_yticks(ypos, top["virus_name"], fontsize=7)
        ax.invert_yaxis()
        ax.set_xlabel(lab)
    axes[0].legend(fontsize=8)
    fig.suptitle(f"{args.viralscan.name}: ViralScan called cells {len(vs_set)}, simpleaf knee cells {len(sa_set)}, shared {len(shared)}", fontsize=9)
    fig.tight_layout()
    fig.savefig(out / "fig_per_virus.png", dpi=150)
    plt.close(fig)
    print(cells.to_string(index=False))
    print(per_virus.head(10).to_string(index=False))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
