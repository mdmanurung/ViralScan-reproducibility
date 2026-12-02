"""PARAM-CONSENSUS-01: empirical 3' offsets and strand/genomic fractions from a real evidence BAM.

Purpose: the simulator's 3' offset distribution and its antisense and non-transcript fractions come from real
         herpesvirus libraries (EBV SRR12682296, HHV-6B SRR20710641 b1 evidence BAMs), not a made-up gamma. The BAM
         is made by one aligner (minimap2 in the evidence step) from kb-selected reads: say so wherever this is used.
         Offset = distance from the 3' end of the read's alignment to the 3' end of the nearest same-strand
         transcript that contains the read start (transcript coordinates from the cdna.fa headers).
Run:     python extract_3p_offsets.py --bam competitive_reads.umi_dedup.bam --cdna cdna.fa --samtools SAMTOOLS --out DIR
Inputs:  umi_dedup BAM (virus contigs are named VIRUS|<accession>), cdna.fa with headers "... chr:ACC start:S end:E strand:+"
Outputs: DIR/offsets.tsv           column offset (one row per sense read inside a transcript)
         DIR/strand_fractions.tsv  n_reads, sense_in_transcript, antisense_in_transcript, outside_transcript
"""

import argparse
import re
import subprocess
from collections import defaultdict

import pandas as pd

from common import fresh_dir, refuse_protected

HEADER = re.compile(r"chr:(\S+) start:(\d+) end:(\d+) strand:([+-])")


def load_transcripts(cdna):
    """{contig accession: [(start, end, strand)]} from cdna.fa headers (1-based inclusive)."""
    tx = defaultdict(list)
    for line in open(cdna):
        m = HEADER.search(line) if line.startswith(">") else None
        if m:
            tx[m.group(1)].append((int(m.group(2)), int(m.group(3)), m.group(4)))
    return tx


def ref_span(cigar):
    return sum(int(n) for n, op in re.findall(r"(\d+)([MDN=X])", cigar))


def classify(pos, end, reverse, transcripts):
    """Return ('sense', offset) / ('antisense', None) / ('outside', None) for one alignment (1-based)."""
    for start, stop, strand in transcripts:
        if (
            start <= (pos if strand == "+" else end) <= stop
            or start <= pos <= stop
            or start <= end <= stop
        ):
            read_strand = "-" if reverse else "+"
            if read_strand != strand:
                return "antisense", None
            return "sense", (stop - end) if strand == "+" else (pos - start)
    return "outside", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bam", required=True)
    ap.add_argument("--cdna", required=True)
    ap.add_argument("--samtools", default="samtools")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    refuse_protected(args.bam, args.out)
    out = fresh_dir(args.out)
    tx = load_transcripts(args.cdna)
    offsets, counts = [], dict(sense=0, antisense=0, outside=0)
    proc = subprocess.Popen(
        [args.samtools, "view", "-F", "4", args.bam], stdout=subprocess.PIPE, text=True
    )
    for line in proc.stdout:
        f = line.split("\t")
        if not f[2].startswith("VIRUS|"):
            continue
        pos = int(f[3])
        kind, off = classify(
            pos, pos + ref_span(f[5]) - 1, bool(int(f[1]) & 16), tx.get(f[2].split("|")[1], [])
        )
        counts[kind] += 1
        if off is not None:
            offsets.append(max(off, 0))
    if proc.wait():
        raise RuntimeError("samtools view failed")
    pd.DataFrame(dict(offset=offsets)).to_csv(out / "offsets.tsv", sep="\t", index=False)
    pd.DataFrame(
        [
            dict(
                n_reads=sum(counts.values()),
                sense_in_transcript=counts["sense"],
                antisense_in_transcript=counts["antisense"],
                outside_transcript=counts["outside"],
            )
        ]
    ).to_csv(out / "strand_fractions.tsv", sep="\t", index=False)


if __name__ == "__main__":
    main()
