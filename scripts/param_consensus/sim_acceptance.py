"""PARAM-CONSENSUS-01: acceptance checks for one simulator output (run on the 200-cell smoke set first).

Purpose: show that the spike leaves host reads untouched, that reads per UMI match the host, that the realised
         error rate matches the Phred expectation, and (with --verdicts from a ViralScan run on the sim)
         that molecules are recovered at a plausible rate. Open the figure before any full simulation run.
Run:     python sim_acceptance.py --sim OUTDIR_OF_SIM --out ANALYSIS_DIR [--verdicts molecule_verdicts.tsv.gz]
Inputs:  sim dir with sim_R1.fastq.gz, truth_molecules.tsv.gz, cell_blocks.tsv, sim_manifest.json
Outputs: ANALYSIS_DIR/sim_acceptance.tsv        check, value, expected, pass
         ANALYSIS_DIR/fig_sim_acceptance.png    four panels
         ANALYSIS_DIR/fig_sim_acceptance_source.tsv  plotted values
"""

import argparse
import gzip
import json
from collections import Counter
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import ks_2samp

from common import LABEL, fresh_dir

KS_MAX = 0.25  # ks statistic above this fails; smoke sets are small, so this is loose
ERR_RATIO = (0.7, 1.3)  # realised / expected errors accepted range
RECOVERY_MIN = 0.5  # fraction of truth molecules a mapper must find to call the simulation usable


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sim", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--verdicts", default=None)
    args = ap.parse_args()
    sim, out = Path(args.sim), fresh_dir(args.out)
    truth = pd.read_csv(
        sim / "truth_molecules.tsv.gz", sep="\t", dtype=dict(cb=str, umi=str, cb_origin=str)
    )
    manifest = json.loads((sim / "sim_manifest.json").read_text())
    infected = set(truth.cb_origin)

    host_umi, n_host = Counter(), 0
    with gzip.open(sim / "sim_R1.fastq.gz", "rt") as handle:
        for i, line in enumerate(handle):
            if i % 4 == 0:
                is_host = not line.startswith("@sim")
            elif i % 4 == 1 and is_host:
                n_host += 1
                if line[:16] in infected:
                    host_umi[(line[:16], line[16:28])] += 1
    collide = sum((cb, umi) in host_umi for cb, umi in zip(truth.cb_origin, truth.umi))
    ks = ks_2samp(truth.n_reads, list(host_umi.values())).statistic
    ratio = truth.realised_errors.sum() / max(truth.expected_errors.sum(), 1e-9)
    checks = [
        ("host pairs unchanged", n_host, manifest["host_pairs"], n_host == manifest["host_pairs"]),
        ("truth UMIs colliding with host UMIs", collide, 0, collide == 0),
        ("reads-per-UMI KS vs host", round(ks, 3), f"<= {KS_MAX}", ks <= KS_MAX),
        (
            "realised / expected errors",
            round(ratio, 3),
            f"{ERR_RATIO}",
            ERR_RATIO[0] <= ratio <= ERR_RATIO[1],
        ),
    ]
    rec = None
    if args.verdicts:
        v = pd.read_csv(args.verdicts, sep="\t", dtype=str)
        found = set(zip(v.cb, v.ub))
        rec = np.mean([(cb, umi) in found for cb, umi in zip(truth.cb, truth.umi)])
        checks.append(
            (
                "truth molecules found in verdicts",
                round(rec, 3),
                f">= {RECOVERY_MIN}",
                rec >= RECOVERY_MIN,
            )
        )
    table = pd.DataFrame(checks, columns=["check", "value", "expected", "pass"])
    table.to_csv(out / "sim_acceptance.tsv", sep="\t", index=False)

    fig, ax = plt.subplots(1, 4, figsize=(12, 3.2))
    bins = np.arange(0, max(truth.n_reads.max(), max(host_umi.values(), default=1)) + 2)
    ax[0].hist(
        list(host_umi.values()), bins=bins, density=True, alpha=0.6, label="host (infected cells)"
    )
    ax[0].hist(truth.n_reads, bins=bins, density=True, alpha=0.6, label="viral molecules")
    ax[0].set(xlabel="reads per UMI", ylabel="density", title=f"KS {ks:.2f}")
    ax[0].legend(fontsize=6)
    ax[1].scatter(truth.expected_errors, truth.realised_errors, s=6)
    top = max(truth.expected_errors.max(), truth.realised_errors.max(), 1)
    ax[1].plot([0, top], [0, top], c="k", lw=0.5)
    ax[1].set(
        xlabel="expected errors per molecule", ylabel="realised errors", title=f"ratio {ratio:.2f}"
    )
    per_virus = truth.groupby("source_virus").size()
    ax[2].bar(per_virus.index, per_virus.values)
    ax[2].set(ylabel="viral molecules", title="truth molecules per virus")
    ax[3].bar(["found"], [rec if rec is not None else 0])
    ax[3].set(
        ylim=(0, 1),
        ylabel="fraction of truth molecules",
        title="mapper recovery" + ("" if rec is not None else " (not run)"),
    )
    fig.suptitle(f"Simulator acceptance, {LABEL}", fontsize=8)
    fig.tight_layout()
    fig.savefig(out / "fig_sim_acceptance.png", dpi=150)
    pd.DataFrame(
        dict(
            host_rpu_mean=[np.mean(list(host_umi.values()))],
            viral_rpu_mean=[truth.n_reads.mean()],
            ks=[ks],
            err_ratio=[ratio],
        )
    ).to_csv(out / "fig_sim_acceptance_source.tsv", sep="\t", index=False)


if __name__ == "__main__":
    main()
