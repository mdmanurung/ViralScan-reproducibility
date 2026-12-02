"""PARAM-CONSENSUS-01: collapse the evidence umi_dedup BAM to one row per (CB, UMI) for family F3.

Purpose: F3 (genome alignment) per-molecule label. Read names are CB_UMI_n|SRR..., the BAM has NO CB/UB tags, and
         its reads were selected by kallisto (evidence/target.bus), so F3 is conditional on kb: it can split a
         kb-viral molecule between siblings but cannot vote on detection. A molecule is absent from F3 means
         "kb did not select it", never "alignment missed it".
         Label rule per molecule: the virus label with the highest alignment score (AS) over its reads; HOST if a
         host contig wins; AMB when two virus labels of the group tie on the best AS.
Run:     python bam_to_molecules.py --bam competitive_reads.umi_dedup.bam --contig-virus contig_virus.tsv \
             --samtools /exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/biomni_e1/bin/samtools --out f3_molecules.tsv.gz
Inputs:  umi_dedup BAM (producer: viralscan evidence step); contig_virus.tsv columns contig, virus (e.g. VIRUS|NC_009334.1, EBV-2)
Outputs: f3_molecules.tsv.gz   cb, ub, n_reads, label, best_as, second_as
"""

import argparse
import re
import subprocess
from collections import defaultdict

import pandas as pd

from common import AMB, HOST, refuse_protected


def parse_read_name(name):
    """cb, umi from 'CB_UMI_n|SRR...'."""
    cb, umi, _ = name.split("|")[0].split("_", 2)
    return cb, umi


def label_molecule(scores):
    """scores: {label: best AS}. Returns (label, best_as, second_as)."""
    ranked = sorted(scores.items(), key=lambda kv: -kv[1])
    best_label, best = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else 0
    tied_virus = [lab for lab, s in ranked if s == best and lab != HOST]
    if len(tied_virus) > 1:
        return AMB, best, second
    return best_label, best, second


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bam", required=True)
    ap.add_argument("--contig-virus", required=True)
    ap.add_argument("--samtools", default="samtools")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    refuse_protected(args.bam)
    cmap = dict(pd.read_csv(args.contig_virus, sep="\t", dtype=str).itertuples(index=False))
    best = defaultdict(dict)  # (cb, ub) -> {label: best AS}
    nreads = defaultdict(int)
    proc = subprocess.Popen(
        [args.samtools, "view", "-F", "4", args.bam], stdout=subprocess.PIPE, text=True
    )
    for line in proc.stdout:
        f = line.split("\t")
        cb, ub = parse_read_name(f[0])
        label = HOST if f[2].startswith("HOST|") else cmap.get(f[2])
        if label is None:
            continue
        score = int(re.search(r"\tAS:i:(-?\d+)", line).group(1))
        nreads[(cb, ub)] += 1
        best[(cb, ub)][label] = max(score, best[(cb, ub)].get(label, -1))
    if proc.wait():
        raise RuntimeError("samtools view failed")
    rows = [(cb, ub, nreads[(cb, ub)], *label_molecule(sc)) for (cb, ub), sc in best.items()]
    pd.DataFrame(rows, columns=["cb", "ub", "n_reads", "label", "best_as", "second_as"]).to_csv(
        args.out, sep="\t", index=False
    )


if __name__ == "__main__":
    main()
