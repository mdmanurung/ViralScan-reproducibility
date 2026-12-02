"""CMP-SIMPLEAF-01 follow-up: how each quantifier splits molecules between two sibling viruses (EBV-1/EBV-2, HHV-6B/HHV-6A).

Totals over the cells both tools call (ViralScan called cells AND simpleaf knee cells):
  - every ViralScan layer in adata_multimap.h5ad (counts_unique = molecules unique to one gene, etc.);
  - ViralScan's EM rerun (`rerun multimap --multimap-method em`);
  - simpleaf parsimony-em (main run) and each resolution arm re-quantified from the same mapping.

Writes sibling_split.tsv and fig_sibling_split.png (stacked dominant / weaker sibling molecules per method).

Usage: python sibling_split.py --pair "Epstein-Barr virus" "Human gammaherpesvirus 4 type 2" --run RUN/<sample> --em-run EMRUN/<sample> --simpleaf AF_QUANT \
         --arm NAME=AF_QUANT_DIR ... --t2g panel.t2g --out OUT
"""

import argparse
from pathlib import Path

import anndata as ad
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.io



def dense(m):
    return m.toarray() if hasattr(m, "toarray") else np.asarray(m)


def viralscan_totals(EBV1: str, EBV2: str, sample: Path, cells: list[str], g2v: dict[str, str]) -> dict[str, dict[str, float]]:
    a = ad.read_h5ad(sample / "kb-python" / "counts_unfiltered" / "adata_multimap.h5ad", backed="r")
    rows = np.where(a.obs_names.isin(cells))[0]
    cols = np.array([i for i, g in enumerate(a.var_names) if g2v.get(g) in (EBV1, EBV2)])
    sub = a[rows, cols].to_memory()
    lab = np.array([g2v[g] for g in sub.var_names])
    out = {"X (headline)": sub.X}
    out.update({k: v for k, v in sub.layers.items()})
    return {k: {v: float(dense(m)[:, lab == v].sum()) for v in (EBV1, EBV2)} for k, m in out.items()}


def simpleaf_totals(EBV1: str, EBV2: str, af: Path, cells: set[str], tx2gene: dict[str, str], g2v: dict[str, str]) -> dict[str, float]:
    al = af / "alevin"
    mat = scipy.io.mmread(al / "quants_mat.mtx").tocsr()
    rows = (al / "quants_mat_rows.txt").read_text().split()
    cols = (al / "quants_mat_cols.txt").read_text().split()
    if mat.shape[1] == 3 * len(cols):
        g = len(cols)
        mat = mat[:, :g] + mat[:, g : 2 * g] + mat[:, 2 * g :]
    keep = np.array([r in cells for r in rows])
    mat = mat[keep]
    tot = {EBV1: 0.0, EBV2: 0.0}
    for j, c in enumerate(cols):
        v = g2v.get(tx2gene.get(c, ""), "")
        if v in tot:
            tot[v] += float(mat[:, j].sum())
    return tot


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pair", nargs=2, required=True, metavar=("DOMINANT", "WEAKER"))
    ap.add_argument("--run", type=Path, required=True)
    ap.add_argument("--em-run", action="append", default=[], help="NAME=RUN/<sample> of a rerun multimap output")
    ap.add_argument("--simpleaf", type=Path, required=True)
    ap.add_argument("--arm", action="append", default=[])
    ap.add_argument("--t2g", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    EBV1, EBV2 = args.pair
    args.out.mkdir(parents=True, exist_ok=True)

    ident = pd.read_csv(args.run / "results" / "virus_identity.tsv", sep="\t", dtype=str, keep_default_na=False)
    g2v = dict(zip(ident["gene_id"], ident["virus_name"], strict=True))
    tx2gene = {}
    for line in args.t2g.read_text().splitlines():
        f = line.split("\t")
        if not f[0].startswith("ENST"):
            tx2gene[f[0]] = f[1]

    called = set(pd.read_csv(args.run / "results" / "called_cells.tsv", sep="\t")["barcode"].astype(str))
    knee = set((args.simpleaf / "alevin" / "quants_mat_rows.txt").read_text().split())
    shared = sorted(called & knee)

    rows = []
    for k, t in viralscan_totals(EBV1, EBV2, args.run, shared, g2v).items():
        rows.append({"tool": "ViralScan", "method": k, **t})
    for spec in args.em_run:
        name, path = spec.split("=", 1)
        t = viralscan_totals(EBV1, EBV2, Path(path), shared, g2v)["X (headline)"]
        rows.append({"tool": "ViralScan", "method": f"rerun {name}", **t})
    rows.append({"tool": "simpleaf", "method": "parsimony-em (main)", **simpleaf_totals(EBV1, EBV2, args.simpleaf, set(shared), tx2gene, g2v)})
    for arm in args.arm:
        name, path = arm.split("=", 1)
        rows.append({"tool": "simpleaf", "method": name, **simpleaf_totals(EBV1, EBV2, Path(path), set(shared), tx2gene, g2v)})
    df = pd.DataFrame(rows)
    df["weaker_fraction"] = df[EBV2] / (df[EBV1] + df[EBV2]).replace(0, np.nan)
    df.insert(0, "n_shared_cells", len(shared))
    df.to_csv(args.out / "sibling_split.tsv", sep="\t", index=False)

    fig, ax = plt.subplots(figsize=(8, 0.38 * len(df) + 1.2))
    y = np.arange(len(df))
    ax.barh(y, df[EBV1], label=EBV1, color="#4C72B0")
    ax.barh(y, df[EBV2], left=df[EBV1], label=EBV2, color="#DD8452")
    for i, r in df.iterrows():
        ax.text(r[EBV1] + r[EBV2], i, f"  {r['weaker_fraction']:.1%}" if pd.notna(r["weaker_fraction"]) else "", va="center", fontsize=7)
    ax.set_yticks(y, [f"{t}: {m}" for t, m in zip(df["tool"], df["method"], strict=True)], fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel(f"molecules on {len(shared)} shared cells (label: weaker-sibling fraction)")
    ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(args.out / "fig_sibling_split.png", dpi=150)
    print(df.to_string(index=False))


if __name__ == "__main__":
    main()
