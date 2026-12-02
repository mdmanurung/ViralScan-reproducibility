"""PARAM-CONSENSUS-01: fetch held-out strain genomes from NCBI and record accession + sha256.

Purpose: held-out genomes for the simulator (stats review: simulate from strains absent from cat42d).
         Each genome is checked against the panel by k-mer containment; a near-duplicate is flagged.
Run:     python fetch_heldout_genomes.py --accessions heldout_accessions.tsv --panel-fasta viral.fa --out OUTDIR
Inputs:  heldout_accessions.tsv  columns: set, role, accession (rows with accession [gap] are skipped)
         viral.fa                the cat42d panel genomes (producer: panel_builds/viral_ref_cat42d/build)
Outputs: OUTDIR/<accession>.fa           one genome per file
         OUTDIR/heldout_manifest.tsv     accession, header, length, sha256, nearest panel record, identity estimate, flag
"""

import argparse
import hashlib
import time
import urllib.request

import pandas as pd

from common import fresh_dir, read_fasta, refuse_protected

K = 21  # k-mer size for the containment estimate
NEAR_DUP_IDENTITY = (
    0.999  # above this the genome counts as a panel near-duplicate (reason: the stats review's fix)
)
EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=nuccore&rettype=fasta&retmode=text&id="


def kmers(seq, k=K):
    return {seq[i : i + k] for i in range(len(seq) - k + 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--accessions", required=True)
    ap.add_argument("--panel-fasta", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    refuse_protected(args.accessions, args.out)
    out = fresh_dir(args.out)
    panel = read_fasta(args.panel_fasta)
    todo = pd.read_csv(args.accessions, sep="\t", dtype=str)
    rows = []
    for row in todo.itertuples():
        if row.accession.startswith("["):
            continue
        text = urllib.request.urlopen(EFETCH + row.accession, timeout=60).read().decode()
        (out / f"{row.accession}.fa").write_text(text)
        header = text.split("\n", 1)[0][1:]
        seq = "".join(text.split("\n")[1:]).upper()
        qk = kmers(seq)
        shared = {
            name: len(qk & kmers(pseq)) for name, pseq in panel.items()
        }  # one genome's k-mers at a time: no panel index in memory
        best = max(shared, key=shared.get)
        c = shared[best] / max(len(qk), 1)
        rows.append(
            dict(
                set=row.set,
                role=row.role,
                accession=row.accession,
                header=header,
                length=len(seq),
                sha256=hashlib.sha256(text.encode()).hexdigest(),
                nearest_panel=best,
                identity_est=round(c ** (1 / K), 5),
                flag="NEAR_DUPLICATE_OF_PANEL" if c ** (1 / K) >= NEAR_DUP_IDENTITY else "ok",
            )
        )
        time.sleep(0.4)  # NCBI allows 3 requests/s without a key
    pd.DataFrame(rows).to_csv(out / "heldout_manifest.tsv", sep="\t", index=False)


if __name__ == "__main__":
    main()
