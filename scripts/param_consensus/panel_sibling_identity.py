"""PARAM-CONSENSUS-01: drift levels and the related-HPV pick, from the cat42d panel itself.

Purpose: strain-drift levels for the simulator are the 10th, 50th and 90th percentile of pairwise identity
         within sibling groups of the panel (a repo count, not a literature number); the related HPV is the
         panel genome with the highest identity to HPV16 (data-driven, not by hand).
         Identity is a k-mer estimate (containment c gives c ** (1 / k)), not an alignment.
Run:     python panel_sibling_identity.py --viral-fa viral.fa --groups sibling_groups.tsv \
             --nearest-to NC_001526.4 --nearest-regex "papillomavirus" --out OUTDIR
Inputs:  viral.fa                 cat42d panel genomes
         sibling_groups.tsv       columns group, accession (one row per panel genome; EBV and HHV-6 pairs ship with this repo)
Outputs: OUTDIR/sibling_pairs.tsv    group, a, b, identity
         OUTDIR/drift_levels.json    drift 0 plus 1 - identity at the 10th (far), 50th (median) and 90th (near) identity percentile of pairs
         OUTDIR/related_hpv.json     accession and identity of the nearest panel genome to --nearest-to
"""

import argparse
import itertools
import json
import re

import numpy as np
import pandas as pd

from common import fresh_dir, read_fasta

K = 21
MIN_PAIRS = 20  # below this the 10th/50th/90th percentiles are not meaningful


def kmers(seq):
    return {seq[i : i + K] for i in range(len(seq) - K + 1)}


def identity(a, b):
    """Symmetric k-mer identity estimate between two genomes."""
    ka, kb = kmers(a), kmers(b)
    c = len(ka & kb) / max(min(len(ka), len(kb)), 1)
    return c ** (1 / K)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--viral-fa", required=True)
    ap.add_argument("--groups", required=True)
    ap.add_argument("--nearest-to", default=None)
    ap.add_argument("--nearest-regex", default="papillomavirus")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = fresh_dir(args.out)
    heads = {}
    genomes = read_fasta(args.viral_fa, headers=heads)
    groups = pd.read_csv(args.groups, sep="\t", dtype=str)
    rows = [
        dict(group=g, a=a, b=b, identity=identity(genomes[a], genomes[b]))
        for g, sub in groups.groupby("group")
        for a, b in itertools.combinations(sub.accession, 2)
    ]
    pairs = pd.DataFrame(rows)
    pairs.to_csv(out / "sibling_pairs.tsv", sep="\t", index=False)
    q = np.quantile(pairs.identity, [0.1, 0.5, 0.9])  # identity percentiles; drift = 1 - identity
    levels = dict(
        zip(["far", "median", "near"], (1 - q).round(5).tolist()), none=0.0, n_pairs=len(pairs)
    )
    if len(pairs) < MIN_PAIRS:
        levels["warning"] = (
            f"only {len(pairs)} sibling pairs: levels are not percentiles; supply the package sibling table as --groups"
        )
    (out / "drift_levels.json").write_text(json.dumps(levels, indent=2))
    if args.nearest_to:
        ref = genomes[args.nearest_to]
        cand = {
            n: identity(ref, s)
            for n, s in genomes.items()
            if n != args.nearest_to and re.search(args.nearest_regex, heads[n], re.I)
        }
        best = max(cand, key=cand.get)
        (out / "related_hpv.json").write_text(
            json.dumps(dict(accession=best, header=heads[best], identity=cand[best]))
        )


if __name__ == "__main__":
    main()
