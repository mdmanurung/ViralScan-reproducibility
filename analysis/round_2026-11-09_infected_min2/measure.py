"""Purpose: infected-cell counts at infected_min_molecules 1 vs 2 from finished per_cell_viral.tsv.
Run: python measure.py   (read-only on the repro runs)
Inputs: per_cell_viral.tsv per run (rows = cells with summed allocated molecules >= 1, the run's rule)
Outputs: infected_threshold_counts.tsv, infected_threshold_counts.png (both in this folder)
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path("/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/round_2026-11-02")
OUT = Path(__file__).resolve().parent
# (label, run dir, target virus_name); primary arm per dataset
RUNS = [
    ("KSHV GSM5725695 uninduced", "GSE190558/GSM5725695/combined_off/GSM5725695", "Human herpesvirus 8"),
    ("KSHV GSM5725696 induced", "GSE190558/GSM5725696/combined_off_r2/GSM5725696", "Human herpesvirus 8"),
    ("KSHV GSM5725697 induced", "GSE190558/GSM5725697/combined_off_r2/GSM5725697", "Human herpesvirus 8"),
    ("KSHV GSM5725698", "GSE190558/GSM5725698/combined_off_r2/GSM5725698", "Human herpesvirus 8"),
    ("HPV16 raft SRR19537341", "hpv16/SRR19537341/combined_off/SRR19537341", "Human papillomavirus 16"),
    ("HPV16 parental SRR19537339", "hpv16/SRR19537339/combined_off/SRR19537339", "Human papillomavirus 16"),
    ("EBV SRR12682296", "ebv_SRR12682296/combined_off/SRR12682296", "Epstein-Barr virus"),
    ("HSV-1 SRR8315713", "hsv1_SRR8315713/combined_off_r2/out/SRR8315713", "Human herpesvirus 1"),
    ("HHV-6B SRR20710641", "hhv6b_SRR20710641/twostep/SRR20710641", "Human herpesvirus 6b"),
]

def count(d, scope):
    n1, n2 = (d.viral_molecules_total_est >= 1).sum(), (d.viral_molecules_total_est >= 2).sum()
    return n1, n2

rows = []
for label, rel, virus in RUNS:
    pc = pd.read_csv(ROOT / rel / "results" / "per_cell_viral.tsv", sep="\t")
    # one row per cell x virus, so barcodes are unique within a virus
    if pc.duplicated(["barcode", "virus_name"]).any():
        raise ValueError(f"duplicate cell-virus rows in {rel}")
    called = int(pd.read_csv(ROOT / rel / "results" / "viral_summary.tsv", sep="\t").n_called_cells.iloc[0])  # host called cells in two-step runs
    tgt, oth = pc[pc.virus_name == virus], pc[pc.virus_name != virus]
    for scope, t, o in [("called", tgt[tgt.is_called_cell], oth[oth.is_called_cell]), ("all_barcodes", tgt, oth)]:
        n1, n2 = (t.viral_molecules_total_est >= 1).sum(), (t.viral_molecules_total_est >= 2).sum()
        o1, o2 = (o.viral_molecules_total_est >= 1).sum(), (o.viral_molecules_total_est >= 2).sum()
        rows.append(dict(dataset=label, run=rel, virus=virus, scope=scope, n_called_cells=called,
                         cells_ge1=n1, cells_ge2=n2,
                         pct_change=(100 * (n2 - n1) / n1) if n1 else float("nan"),
                         singleton_share=(100 * (n1 - n2) / n1) if n1 else float("nan"),
                         other_virus_calls_ge1=o1, other_virus_calls_ge2=o2))
res = pd.DataFrame(rows)
res.to_csv(OUT / "infected_threshold_counts.tsv", sep="\t", index=False, float_format="%.2f")
print(res.drop(columns="run").to_string())

# Figure ---------------------------------------------------------------------
cal = res[res.scope == "called"].reset_index(drop=True)
fig, axes = plt.subplots(3, 3, figsize=(11, 8.5))
for ax, r in zip(axes.ravel(), cal.itertuples()):
    ax.bar(["≥1 molecule\n(current)", "≥2 molecules"], [r.cells_ge1, r.cells_ge2], color=["#4c72b0", "#dd8452"])
    for i, v in enumerate([r.cells_ge1, r.cells_ge2]):
        ax.text(i, v, f"{v:,}", ha="center", va="bottom", fontsize=8)
    ax.set_ylim(0, max(r.cells_ge1, 1) * 1.3)
    ax.set_title(f"{r.dataset}\nsingletons {r.singleton_share:.1f}% of infected", fontsize=8.5)
    ax.set_ylabel("infected called cells (n)", fontsize=8)
    ax.tick_params(labelsize=8)
fig.suptitle("Target-virus infected called cells at infected_min_molecules 1 vs 2 (y axes differ, all start at 0)", fontsize=10)
fig.tight_layout()
fig.savefig(OUT / "infected_threshold_counts.png", dpi=130)
