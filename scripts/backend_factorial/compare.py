"""CMP-STAR2P-01: compare viral quantification across the backend-factorial arms of one library.

Purpose:
    Descriptive comparison of six arms on the cells ViralScan called in A1. No arm is called
    right. Measures per arm and virus: molecules, infected cells (>= infected_min_molecules),
    sibling share (weaker sibling / both siblings), per-gene Spearman of the arm against the A1
    headline. A missing arm gets rows with status "missing"; it is never dropped.

    Arms: A1 kb, no host filter (headline = hybrid default rerun; "A1_hostcons" = the run's own
    X, host-conservative), A2 kb with host filter, A3/A4/A5 STARsolo GeneFull (two-pass raw,
    two-pass host-filtered, one-pass raw; first index), A3x/A4x/A5x the same on the exon-fixed
    index, A6 ViralScan 2.2.0.

Run:
    python compare.py --id SRR12682296 [--out DIR] [--factorial-root DIR] [--b1-root DIR]
    (use the viralscan_test_full env python: pandas, anndata, scipy, matplotlib needed)

Inputs:
    <b1-root>/<ID>/run/<ID>/                                  A1_hostcons: results/, kb-python/counts_unfiltered/adata_multimap.h5ad
    <b1-root>/<ID>/posthoc_rerun_multimap_hybrid_ec7c2c6/<ID>/  A1 headline (same layout; absent for GSM5725695)
    <factorial-root>/<ID>/A2_kb_hostfilter/<ID>/              A2 (ViralScan run layout)
    <factorial-root>/<ID>/A{3_star2p_raw,4_star2p_hostfilter,5_star1p_raw}/**/Solo.out/GeneFull/raw/
                                                              matrix.mtx, barcodes.tsv, features.tsv (HOST| / VIRUS| ids)
    <factorial-root>/<ID>/A6_v220/**/*.h5ad                   2.2.0 AnnData with counts_original + counts_corrected layers

Outputs (in --out, default <factorial-root>/<ID>/compare):
    comparison.tsv            long format: arm, virus, measure, value, status, note
    fig_per_virus.png         molecules and infected cells per arm, top viruses of A1
    fig_sibling_split.png     stacked sibling molecules per arm (libraries with a sibling pair)
    fig_per_gene_<virus>.png  per-gene molecules, arm vs A1 headline, main virus of A1
"""

import argparse
import re
from functools import partial
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import anndata as ad
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import scipy.sparse as sp
import yaml
from scipy.stats import spearmanr

# Parameters ------------------------------------------------------------------------------
DATA = Path(
    "/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data"
)
B1_ROOT = DATA / "runs/round_2026-11-26_b1_functional_r2"
FACTORIAL_ROOT = DATA / "runs/round_2026-12-01_backend_factorial"
MIN_BARCODE_MATCH = (
    0.90  # approved: fail loudly when fewer A1 called cells are found in an arm
)
# Sibling pairs (dominant, weaker); the weaker sibling's share is reported (approved).
SIBLINGS = {
    "SRR12682296": ("Epstein-Barr virus", "Human gammaherpesvirus 4 type 2"),
    "SRR20710641": ("Human herpesvirus 6b", "Human herpesvirus 6A"),
}
ARMS = ["A1", "A1_hostcons", "A2", "A3", "A4", "A5", "A3x", "A4x", "A5x", "A3em", "A6"]
# A3-A5 used the first STAR index, which dropped CDS-only viral genes (STAR-CDS-AUDIT-01);
# A3x-A5x are the same arms on the exon-fixed index (package PR #277). Report both.
STAR_DIRS = {
    "A3": "A3_star2p_raw",
    "A4": "A4_star2p_hostfilter",
    "A5": "A5_star1p_raw",
    "A3x": "A3_star2p_raw_exonfix",
    "A4x": "A4_star2p_hostfilter_exonfix",
    "A5x": "A5_star1p_raw_exonfix",
    "A3em": "A3em_star2p_raw_exonfix_em",
}
# A3em reads STAR's EM matrix (multi-gene UMIs allocated by EM); the others read Unique.
STAR_MTX = {"A3em": "UniqueAndMult-EM.mtx"}
COLORS = {
    "A1": "#4C72B0",
    "A1_hostcons": "#8DA0CB",
    "A2": "#55A868",
    "A3": "#DD8452",
    "A4": "#C44E52",
    "A5": "#937860",
    "A3x": "#F0B27A",
    "A4x": "#E8888B",
    "A5x": "#C4A484",
    "A3em": "#2CA02C",
    "A6": "#8172B3",
}
TOP_VIRUSES = 8  # viruses shown in fig_per_virus (ranked by A1 headline molecules)


def norm_barcodes(barcodes) -> pd.Index:
    """Strip a -N lane/GEM suffix and upper-case, so kb (plain) and STAR (-1) barcodes agree."""
    out = pd.Index([re.sub(r"-\d+$", "", str(b)).upper() for b in barcodes])
    if not out.is_unique:
        raise SystemExit("barcodes are not unique after removing the -N suffix")
    return out


# Loaders: each returns (cells x viral-gene sparse matrix, normalised barcodes, gene ids) ------
# restricted to barcodes with at least one count anywhere (so the match rate is meaningful).
def load_kb(sample_dir: Path, g2v: dict) -> tuple:
    a = ad.read_h5ad(sample_dir / "kb-python/counts_unfiltered/adata_multimap.h5ad")
    x = a.X.tocsr() if sp.issparse(a.X) else sp.csr_matrix(a.X)
    seen = np.asarray(x.sum(axis=1)).ravel() > 0
    cols = np.array([i for i, g in enumerate(a.var_names) if g in g2v])
    genes = [str(g) for g in a.var_names[cols]]
    return x[seen][:, cols], norm_barcodes(a.obs_names[seen]), genes


def load_star(arm_dir: Path, g2v: dict, mtx: str = "matrix.mtx") -> tuple:
    raw = sorted(arm_dir.glob("**/Solo.out/GeneFull/raw"))
    if len(raw) != 1:
        raise FileNotFoundError(
            f"{arm_dir}: expected one Solo.out/GeneFull/raw, found {len(raw)}"
        )
    raw = raw[0]
    feats = pd.read_csv(raw / "features.tsv", sep="\t", header=None, dtype=str)
    ids = feats[0].str.replace(r"^VIRUS\|", "", regex=True)
    is_viral = (feats[0].str.startswith("VIRUS|") | ids.isin(g2v.keys())) & ~feats[
        0
    ].str.startswith("HOST|")
    is_viral = is_viral.to_numpy() & ids.isin(g2v.keys()).to_numpy()
    viral_rows = np.where(is_viral)[0]  # 0-based feature indices
    barcodes = (raw / "barcodes.tsv").read_text().split()
    rr, cc, vv = [], [], []
    total = np.zeros(len(barcodes))
    with open(raw / mtx) as f:
        line = f.readline()
        while line.startswith("%"):
            line = f.readline()
        n_feat, n_bc, _ = (int(t) for t in line.split())
        if (n_feat, n_bc) != (len(feats), len(barcodes)):
            raise SystemExit(
                f"{raw}: matrix {n_feat}x{n_bc} but features/barcodes {len(feats)}x{len(barcodes)}"
            )
        for chunk in pd.read_csv(
            f, sep=r"\s+", header=None, names=["r", "c", "v"], chunksize=5_000_000
        ):
            total += np.bincount(
                chunk["c"].to_numpy() - 1, weights=chunk["v"].to_numpy(), minlength=n_bc
            )
            sub = chunk[np.isin(chunk["r"].to_numpy() - 1, viral_rows)]
            rr.append(np.searchsorted(viral_rows, sub["r"].to_numpy() - 1))
            cc.append(sub["c"].to_numpy() - 1)
            vv.append(sub["v"].to_numpy(dtype=float))
    mat = sp.coo_matrix(
        (np.concatenate(vv), (np.concatenate(cc), np.concatenate(rr))),
        shape=(n_bc, len(viral_rows)),
    ).tocsr()
    seen = total > 0
    return (
        mat[seen],
        norm_barcodes(np.asarray(barcodes)[seen]),
        [str(g) for g in ids[viral_rows]],
    )


def load_legacy(arm_dir: Path, g2v: dict) -> tuple:
    for path in sorted(arm_dir.glob("**/*.h5ad")):
        a = ad.read_h5ad(path)
        if {"counts_original", "counts_corrected"} <= set(a.layers):
            x = sp.csr_matrix(
                a.layers["counts_original"] + a.layers["counts_corrected"]
            )
            seen = np.asarray(x.sum(axis=1)).ravel() > 0
            cols = np.array([i for i, g in enumerate(a.var_names) if g in g2v])
            return (
                x[seen][:, cols],
                norm_barcodes(a.obs_names[seen]),
                [str(g) for g in a.var_names[cols]],
            )
    raise FileNotFoundError(
        f"{arm_dir}: no h5ad with counts_original and counts_corrected layers"
    )


def align(loaded: tuple, cells: pd.Index) -> tuple:
    """Dense cells x genes on the common cell set (absent cells are zero) and the A1 match rate."""
    mat, barcodes, genes = loaded
    idx = barcodes.get_indexer(cells)
    present = idx >= 0
    dense = np.zeros((len(cells), len(genes)))
    dense[present] = mat[idx[present]].toarray()
    return pd.DataFrame(dense, index=cells, columns=genes), float(present.mean())


# Main -------------------------------------------------------------------------------------
def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--id", required=True, help="library: SRR12682296, SRR20710641 or GSM5725695"
    )
    ap.add_argument("--factorial-root", type=Path, default=FACTORIAL_ROOT)
    ap.add_argument("--b1-root", type=Path, default=B1_ROOT)
    ap.add_argument(
        "--out", type=Path, default=None, help="default <factorial-root>/<ID>/compare"
    )
    args = ap.parse_args()
    lib = args.id
    out = args.out or args.factorial_root / lib / "compare"
    out.mkdir(parents=True, exist_ok=True)

    # Arm directories ---------------------------------------------------------------------
    a1x_dir = args.b1_root / lib / "run" / lib
    hybrid = args.b1_root / lib / "posthoc_rerun_multimap_hybrid_ec7c2c6" / lib
    arm_dir = {
        "A1": hybrid if hybrid.is_dir() else a1x_dir,
        "A1_hostcons": a1x_dir,
        "A2": args.factorial_root / lib / "A2_kb_hostfilter" / lib,
        "A6": args.factorial_root / lib / "A6_v220",
        **{k: args.factorial_root / lib / v for k, v in STAR_DIRS.items()},
    }
    notes = {k: "" for k in ARMS}
    if not hybrid.is_dir():
        notes["A1"] = "no hybrid rerun: headline is the host-conservative X"

    # A1 identity, called cells and threshold --------------------------------------------------
    ident = pd.read_csv(
        a1x_dir / "results/virus_identity.tsv",
        sep="\t",
        dtype=str,
        keep_default_na=False,
    )
    ident = ident[ident["viral"].str.lower() == "true"]
    g2v = dict(zip(ident["gene_id"], ident["virus_name"], strict=True))
    thr = float(
        yaml.safe_load((a1x_dir / "config.yaml").read_text())["infected_min_molecules"]
    )
    cells = norm_barcodes(
        pd.read_csv(a1x_dir / "results/called_cells.tsv", sep="\t")["barcode"]
    )

    # Load every arm that exists ----------------------------------------------------------------
    loaders = {
        "A1": load_kb,
        "A1_hostcons": load_kb,
        "A2": load_kb,
        "A6": load_legacy,
        **{k: partial(load_star, mtx=STAR_MTX.get(k, "matrix.mtx")) for k in STAR_DIRS},
    }
    gene_mats, match, errors = {}, {}, {}
    for arm in ARMS:
        if arm == "A1_hostcons" and not hybrid.is_dir():
            continue  # identical to A1 for this library
        if not arm_dir[arm].is_dir():
            continue
        try:
            gene_mats[arm], match[arm] = align(loaders[arm](arm_dir[arm], g2v), cells)
        except FileNotFoundError as err:
            errors[arm] = str(err)
    low = {a: m for a, m in match.items() if m < MIN_BARCODE_MATCH}
    if low:
        raise SystemExit(
            f"barcode match with A1 called cells below {MIN_BARCODE_MATCH:.0%}: {low}"
        )

    # Measures ---------------------------------------------------------------------------------
    virus_mats = {
        a: m.T.groupby(lambda g: g2v[g]).sum().T for a, m in gene_mats.items()
    }
    viruses = sorted({v for m in virus_mats.values() for v in m.columns[m.sum() > 0]})
    head = gene_mats["A1"]
    rows = []
    for arm in ARMS:
        if arm not in gene_mats:
            why = errors.get(arm, "arm directory not found")
            rows.append((arm, "ALL", "barcode_match_rate", np.nan, "missing", why))
            rows += [
                (arm, v, m, np.nan, "missing", why)
                for v in viruses
                for m in (
                    "molecules",
                    "infected_cells",
                    "spearman_vs_A1",
                    "n_genes_spearman",
                )
            ]
            continue
        vm = virus_mats[arm]
        rows.append((arm, "ALL", "barcode_match_rate", match[arm], "ok", notes[arm]))
        rows.append((arm, "ALL", "n_common_cells", float(len(cells)), "ok", notes[arm]))
        for v in viruses:
            mol = vm[v] if v in vm else pd.Series(0.0, index=cells)
            rows.append((arm, v, "molecules", float(mol.sum()), "ok", notes[arm]))
            rows.append(
                (arm, v, "infected_cells", float((mol >= thr).sum()), "ok", notes[arm])
            )
            genes = [g for g in gene_mats[arm].columns if g2v[g] == v]
            both = pd.DataFrame(
                {
                    "arm": gene_mats[arm][genes].sum(),
                    "a1": head.reindex(columns=genes).sum(),
                }
            ).fillna(0.0)
            both = both[(both["arm"] > 0) | (both["a1"] > 0)]
            rho = (
                spearmanr(both["a1"], both["arm"]).statistic
                if len(both) >= 3 and arm != "A1"
                else np.nan
            )
            rows.append((arm, v, "spearman_vs_A1", float(rho), "ok", notes[arm]))
            rows.append(
                (arm, v, "n_genes_spearman", float(len(both)), "ok", notes[arm])
            )
        if lib in SIBLINGS:
            dom, weak = SIBLINGS[lib]
            tot = sum(float(vm[v].sum()) if v in vm else 0.0 for v in (dom, weak))
            share = float(vm[weak].sum() / tot) if weak in vm and tot > 0 else np.nan
            rows.append(
                (
                    arm,
                    weak,
                    "sibling_share",
                    share,
                    "ok",
                    f"weaker sibling / ({dom} + weaker)",
                )
            )
    table = pd.DataFrame(
        rows, columns=["arm", "virus", "measure", "value", "status", "note"]
    )
    table.insert(0, "library", lib)
    table.to_csv(out / "comparison.tsv", sep="\t", index=False)

    # fig_per_virus ----------------------------------------------------------------------------
    present = [a for a in ARMS if a in gene_mats]
    top_all = virus_mats["A1"].sum().sort_values(ascending=False)
    top = top_all[top_all > 0].index[:TOP_VIRUSES].tolist()
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    ypos = np.arange(len(top))
    h = 0.8 / len(present)
    for ax, (measure, label) in zip(
        axes,
        [
            ("molecules", "molecules, log1p"),
            ("infected_cells", f"infected cells (>= {thr:g} molecules)"),
        ],
        strict=True,
    ):
        for k, arm in enumerate(present):
            vals = (
                table[(table["arm"] == arm) & (table["measure"] == measure)]
                .set_index("virus")["value"]
                .reindex(top)
                .fillna(0.0)
            )
            ax.barh(
                ypos + (k - (len(present) - 1) / 2) * h,
                np.log1p(vals) if measure == "molecules" else vals,
                h,
                color=COLORS[arm],
                label=arm,
            )
        ax.set_yticks(ypos, top, fontsize=7)
        ax.invert_yaxis()
        ax.set_xlabel(label)
    miss = [a for a in ARMS if a not in gene_mats]
    axes[0].legend(fontsize=7)
    fig.suptitle(
        f"{lib}: {len(cells)} A1 called cells; missing arms: {', '.join(miss) or 'none'}",
        fontsize=9,
    )
    fig.tight_layout()
    fig.savefig(out / "fig_per_virus.png", dpi=150)
    plt.close(fig)

    # fig_sibling_split ---------------------------------------------------------------------------
    if lib in SIBLINGS:
        dom, weak = SIBLINGS[lib]
        fig, ax = plt.subplots(figsize=(8, 0.38 * len(ARMS) + 1.2))
        for i, arm in enumerate(ARMS):
            if arm not in gene_mats:
                ax.text(0, i, "  missing", va="center", fontsize=7, color="grey")
                continue
            vm = virus_mats[arm]
            d, w = (float(vm[v].sum()) if v in vm else 0.0 for v in (dom, weak))
            ax.barh(i, d, color="#4C72B0", label=dom if i == 0 else None)
            ax.barh(i, w, left=d, color="#DD8452", label=weak if i == 0 else None)
            ax.text(
                d + w,
                i,
                f"  {w / (d + w):.1%}" if d + w > 0 else "",
                va="center",
                fontsize=7,
            )
        ax.set_yticks(range(len(ARMS)), ARMS, fontsize=7)
        ax.invert_yaxis()
        ax.set_xlabel(
            f"molecules on {len(cells)} A1 called cells (label: weaker-sibling share)"
        )
        ax.legend(fontsize=7, loc="lower right")
        fig.tight_layout()
        fig.savefig(out / "fig_sibling_split.png", dpi=150)
        plt.close(fig)

    # fig_per_gene_<virus>: main virus of A1, each arm against the A1 headline --------------------
    main_virus = top[0]
    genes = [g for g in head.columns if g2v[g] == main_virus]
    others = [a for a in ARMS if a != "A1"]
    fig, axes = plt.subplots(
        1,
        len(others),
        figsize=(2.6 * len(others), 3),
        squeeze=False,
        sharex=True,
        sharey=True,
    )
    for ax, arm in zip(axes[0], others, strict=True):
        ax.set_title(arm, fontsize=8)
        if arm not in gene_mats:
            ax.text(
                0.5,
                0.5,
                "missing",
                ha="center",
                va="center",
                transform=ax.transAxes,
                color="grey",
            )
            continue
        x = np.log1p(head[genes].sum())
        y = np.log1p(gene_mats[arm].reindex(columns=genes).fillna(0.0).sum())
        rho = table[
            (table["arm"] == arm)
            & (table["virus"] == main_virus)
            & (table["measure"] == "spearman_vs_A1")
        ]["value"].iloc[0]
        ax.scatter(x, y, s=8, alpha=0.7, color=COLORS[arm])
        ax.plot([0, 14], [0, 14], lw=0.8, color="grey")
        ax.text(0.05, 0.92, f"rho={rho:.2f}", transform=ax.transAxes, fontsize=7)
    lim = max(1.0, float(np.log1p(head[genes].sum()).max()) * 1.1)
    axes[0, 0].set_xlim(0, lim)
    axes[0, 0].set_ylim(0, lim)
    fig.supxlabel("A1 headline molecules per gene, log1p", fontsize=8)
    axes[0, 0].set_ylabel("arm molecules per gene, log1p", fontsize=8)
    fig.suptitle(f"{main_virus}: {len(genes)} genes, {len(cells)} cells", fontsize=9)
    fig.tight_layout()
    fig.savefig(
        out / f"fig_per_gene_{re.sub(r'[^A-Za-z0-9]+', '_', main_virus)}.png", dpi=150
    )
    plt.close(fig)

    shown = table[
        (table["status"] == "ok")
        & (
            (table["measure"] == "barcode_match_rate")
            | (table["measure"] == "sibling_share")
            | (
                table["virus"].isin(top[:3])
                & table["measure"].isin(["molecules", "infected_cells"])
            )
        )
    ]
    print(shown.to_string(index=False))
    print("missing arms:", miss)


if __name__ == "__main__":
    main()
