"""PARAM-CONSENSUS-01: spike viral molecules into whole cells of a real 10x v3 library, with truth.

Purpose: fresh simulator for the parameter grid and the consensus model (explore / development).
         Host cells come from an UNINFECTED mock library (whole cells, never random reads). Viral
         molecules get a true (CB, UMI) key, 3' biased fragments, Phred-derived substitution errors on
         R2 and on the viral R1 barcode and UMI, an empirical reads-per-UMI draw, seeded strain drift,
         and an optional rate of cross-cell chimeric reads. Sources are either panel transcripts with
         drift (mutation model) or held-out genomes from NCBI (unspliced and antisense reads).
         Default assumptions, all labelled in sim_manifest.json: transcript weights lognormal(0, 1),
         fragment length lognormal (median 300), indel-free, chimera rate 0.001, 3' offsets lognormal
         (median 400) unless --offsets-tsv gives an empirical distribution.
Run:     python sim_spike_10x.py --scenario S1.json --r1 mock_R1.fastq.gz --r2 mock_R2.fastq.gz \
             --barcodes called_barcodes.txt --out OUTDIR
         --drop-keys removes the host read pairs of molecules the mock already shows as viral (reviewer fix).
Inputs:  scenario JSON (see make_scenarios.py), mock R1/R2 FASTQ, one barcode per line (called cells of the mock),
         optional offsets TSV (column offset), cat42d cdna.fa and held-out genome FASTA named in the scenario
Outputs: OUTDIR/sim_R1.fastq.gz, OUTDIR/sim_R2.fastq.gz   host reads of the chosen cells + viral reads
         OUTDIR/truth_molecules.tsv.gz                    one row per viral molecule (observed CB, UMI, truth)
         OUTDIR/cell_blocks.tsv                           cell, block, load, infected
         OUTDIR/sim_manifest.json                         seed, inputs, assumptions
"""

import argparse
import gzip
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from common import fresh_dir, read_fasta, refuse_protected

BC_LEN, UMI_LEN, R2_LEN = 16, 12, 89  # 10x v3 R1 is 28 nt, R2 89 nt in the mock library
COMP = str.maketrans("ACGTN", "TGCAN")
ASSUMPTIONS = dict(
    transcript_weight_sd=1.0,
    fragment_median=300,
    fragment_sigma=0.4,
    offset_median=400,
    offset_sigma=0.8,
    chimera_rate=0.001,
    indels=0,
)


def revcomp(seq):
    return seq.translate(COMP)[::-1]


def draw_loads(rng, n, spec):
    """Heavy-tailed integer molecule counts per infected cell (lognormal, clipped)."""
    raw = rng.lognormal(np.log(spec["median"]), spec["sigma"], n)
    return np.clip(np.rint(raw), spec.get("min", 1), spec.get("max", 5000)).astype(int)


def mutate(seq, rate, rng):
    """Seeded substitutions at a per-base rate (strain drift)."""
    if rate <= 0:
        return seq
    arr = np.frombuffer(seq.encode(), dtype=np.uint8).copy()
    hit = rng.random(arr.size) < rate
    bases = np.frombuffer(b"ACGT", dtype=np.uint8)
    arr[hit] = bases[(np.searchsorted(bases, arr[hit]) + rng.integers(1, 4, hit.sum())) % 4]
    return arr.tobytes().decode()


def add_phred_errors(seq, qual, rng):
    """Substitute each base with probability 10^(-q/10); return the read, expected and realised errors."""
    q = np.frombuffer(qual.encode(), dtype=np.uint8).astype(float) - 33
    p = 10 ** (-q[: len(seq)] / 10)
    hit = rng.random(len(seq)) < p
    out = list(seq)
    for i in np.flatnonzero(hit):
        out[i] = rng.choice([b for b in "ACGT" if b != seq[i]])
    return "".join(out), float(p.sum()), int(hit.sum())


def encode_umi(umi):
    return int(umi.translate(str.maketrans("ACGT", "0123")), 4) if "N" not in umi else -1


def random_seq(rng, n):
    return "".join(rng.choice(list("ACGT"), n))


def build_source(spec, base_dir, rng):
    """Return (names, sequences, weights, kind) for one virus source."""
    if spec["kind"] == "transcript":
        heads = {}
        seqs = read_fasta(spec["fasta"], headers=heads)
        names = [
            n for n in seqs if re.search(spec["pattern"], heads[n])
        ]  # cdna.fa headers carry chr:<accession>
        if not names:
            raise ValueError(f"no transcript matches {spec['pattern']!r}")
        w = rng.lognormal(0, ASSUMPTIONS["transcript_weight_sd"], len(names))
        return names, [seqs[n] for n in names], w / w.sum(), "transcript"
    seqs = read_fasta(spec["fasta"])  # genome source: one record per genome
    names = list(seqs)
    return names, [seqs[n] for n in names], np.ones(len(names)) / len(names), "genome"


def make_read(kind, seq, spec, offsets, rng, genomes=()):
    """One R2 read (sense or antisense).

    Transcript reads have a 3' offset. A genomic read comes uniformly from a held-out genome when the
    source has one, else from the source sequence itself.
    """
    n = len(seq)
    if kind == "transcript" and rng.random() >= spec.get("genomic_fraction", 0):
        end = n - min(int(rng.choice(offsets)), n - 1)
        flen = int(
            np.clip(
                rng.lognormal(
                    np.log(ASSUMPTIONS["fragment_median"]), ASSUMPTIONS["fragment_sigma"]
                ),
                50,
                end,
            )
        )
        start, source_class = max(0, end - flen), "transcript"
    else:
        if genomes:
            seq = genomes[int(rng.integers(len(genomes)))]
            n = len(seq)
        start, source_class = int(rng.integers(0, max(n - R2_LEN, 1))), "genomic"
    read = seq[start : start + R2_LEN].ljust(R2_LEN, "N")
    antisense = rng.random() < spec.get("antisense_fraction", 0)
    return (revcomp(read) if antisense else read), source_class, antisense


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True)
    ap.add_argument("--r1", required=True)
    ap.add_argument("--r2", required=True)
    ap.add_argument("--barcodes", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--offsets-tsv", default=None)
    ap.add_argument(
        "--drop-keys",
        default=None,
        help="tsv with cb and ub (or umi): host read pairs of these molecules are removed (viral reads already in the mock)",
    )
    args = ap.parse_args()
    scen = json.loads(Path(args.scenario).read_text())
    refuse_protected(args.scenario, args.r1, args.r2, args.barcodes, args.out, json.dumps(scen))
    out = fresh_dir(args.out)
    rng = np.random.default_rng(scen["seed"])

    # Cells and blocks ------------------------------------------------------------------
    called = [b.strip() for b in open(args.barcodes) if b.strip()]
    cells = sorted(rng.choice(called, scen["n_cells"], replace=False))
    n_inf = int(round(scen["prevalence"] * len(cells))) if scen["blocks"] else 0
    infected = rng.choice(cells, n_inf, replace=False) if n_inf else np.array([], dtype=str)
    block_frac = (
        np.array([b["fraction"] for b in scen["blocks"]]) if scen["blocks"] else np.array([])
    )
    block_of = (
        dict(zip(infected, rng.choice(len(block_frac), n_inf, p=block_frac / block_frac.sum())))
        if n_inf
        else {}
    )
    load_of = dict(zip(infected, draw_loads(rng, n_inf, scen["load"]))) if n_inf else {}
    cell_set, inf_set = set(cells), set(infected)

    # Host reads of the chosen cells, one pass ------------------------------------------
    drop = set()
    if args.drop_keys:  # molecules kb already called viral in the mock: not clean negatives, so they leave the background
        d = pd.read_csv(args.drop_keys, sep="\t", dtype=str)
        drop = set(zip(d.cb, d["ub"] if "ub" in d else d["umi"]))
    n_dropped = 0
    host_umis = defaultdict(lambda: defaultdict(int))  # infected cells only: umi int -> reads
    kept = defaultdict(int)
    qual_r1, qual_r2 = [], []
    with (
        gzip.open(args.r1, "rt") as f1,
        gzip.open(args.r2, "rt") as f2,
        gzip.open(out / "sim_R1.fastq.gz", "wt") as o1,
        gzip.open(out / "sim_R2.fastq.gz", "wt") as o2,
    ):
        while True:
            r1 = [f1.readline() for _ in range(4)]
            r2 = [f2.readline() for _ in range(4)]
            if not r1[0]:
                break
            bc = r1[1][:BC_LEN]
            if bc not in cell_set or kept[bc] >= scen["max_pairs_per_cell"]:
                continue
            if drop and (bc, r1[1][BC_LEN : BC_LEN + UMI_LEN]) in drop:
                n_dropped += 1
                continue
            kept[bc] += 1
            o1.write("".join(r1))
            o2.write("".join(r2))
            if bc in inf_set:
                host_umis[bc][encode_umi(r1[1][BC_LEN : BC_LEN + UMI_LEN])] += 1
            if len(qual_r1) < 20000:
                qual_r1.append(r1[3].rstrip())
                qual_r2.append(r2[3].rstrip())
    if not kept:
        raise ValueError(
            "no read matched a chosen barcode: check --barcodes against the R1 barcode orientation"
        )

    # Viral molecules -------------------------------------------------------------------
    offsets = (
        pd.read_csv(args.offsets_tsv, sep="\t")["offset"].to_numpy()
        if args.offsets_tsv
        else np.clip(
            rng.lognormal(np.log(ASSUMPTIONS["offset_median"]), ASSUMPTIONS["offset_sigma"], 5000),
            0,
            None,
        ).astype(int)
    )
    rpu = (
        np.array([c for per in host_umis.values() for c in per.values()])
        if host_umis
        else np.array([1])
    )
    sources = {name: build_source(spec, None, rng) for name, spec in scen["sources"].items()}
    heldout = {
        name: list(read_fasta(spec["genome_fasta"]).values())
        for name, spec in scen["sources"].items()
        if spec.get("genome_fasta")
    }
    rows, reads = [], []
    used = {bc: set(per) for bc, per in host_umis.items()}
    for bc in infected:
        block = scen["blocks"][block_of[bc]]
        viruses, wts = zip(*block["weights"].items())
        for _ in range(load_of[bc]):
            virus = viruses[rng.choice(len(viruses), p=np.array(wts) / sum(wts))]
            spec = scen["sources"][virus]
            names, seqs, w, kind = sources[virus]
            i = rng.choice(len(names), p=w)
            while (
                True
            ):  # reject a UMI already used in this barcode (host or earlier viral molecule)
                umi = random_seq(rng, UMI_LEN)
                code = encode_umi(umi)
                if code not in used[bc]:
                    used[bc].add(code)
                    break
            seq = mutate(seqs[i], spec.get("drift", 0.0), rng) if kind == "transcript" else seqs[i]
            n_reads = int(rng.choice(rpu))
            obs_bc, expected, realised = bc, 0.0, 0
            if rng.random() < ASSUMPTIONS["chimera_rate"]:
                obs_bc = str(rng.choice(cells))
            cls, anti = [], 0
            for _ in range(n_reads):
                r2, source_class, antisense = make_read(
                    kind, seq, spec, offsets, rng, heldout.get(virus, ())
                )
                q2, q1 = str(rng.choice(qual_r2)), str(rng.choice(qual_r1))
                r2, e2, k2 = add_phred_errors(r2, q2, rng)
                r1, e1, k1 = add_phred_errors(obs_bc + umi, q1, rng)
                expected += e1 + e2
                realised += k1 + k2
                cls.append(source_class)
                anti += antisense
                reads.append(
                    (
                        f"@sim{len(reads)}_{virus}",
                        r1 + "A" * (28 - len(r1)),
                        q1[:28],
                        r2,
                        q2[:R2_LEN],
                    )
                )
            rows.append(
                dict(
                    cb=obs_bc,
                    umi=umi,
                    cb_origin=bc,
                    source_virus=virus,
                    transcript=names[i],
                    block=block["name"],
                    load=load_of[bc],
                    drift=spec.get("drift", 0.0),
                    n_reads=n_reads,
                    antisense_reads=anti,
                    genomic_reads=cls.count("genomic"),
                    expected_errors=round(expected, 3),
                    realised_errors=realised,
                )
            )
    with (
        gzip.open(out / "sim_R1.fastq.gz", "at") as o1,
        gzip.open(out / "sim_R2.fastq.gz", "at") as o2,
    ):
        for name, r1, q1, r2, q2 in reads:
            o1.write(f"{name}\n{r1}\n+\n{q1}\n")
            o2.write(f"{name}\n{r2}\n+\n{q2}\n")

    # Tables and manifest ---------------------------------------------------------------
    truth = pd.DataFrame(rows)
    truth.to_csv(out / "truth_molecules.tsv.gz", sep="\t", index=False)
    blocks = pd.DataFrame(dict(cell=cells)).assign(
        block=lambda d: d.cell.map(
            lambda c: scen["blocks"][block_of[c]]["name"] if c in inf_set else "none"
        ),
        load=lambda d: d.cell.map(lambda c: load_of.get(c, 0)),
        infected=lambda d: d.cell.isin(inf_set),
    )
    blocks.to_csv(out / "cell_blocks.tsv", sep="\t", index=False)
    manifest = dict(
        label="explore / development",
        scenario=scen,
        seed=scen["seed"],
        assumptions=ASSUMPTIONS,
        offsets="empirical: " + args.offsets_tsv if args.offsets_tsv else "ASSUMPTION lognormal",
        scenario_sha256=hashlib.sha256(Path(args.scenario).read_bytes()).hexdigest(),
        host_pairs=int(sum(kept.values())),
        background_viral_pairs_dropped=n_dropped,
        viral_molecules=len(truth),
        viral_reads=len(reads),
        known_limits="transcript sources are spliced cDNA plus drift; genome sources add unspliced and antisense reads",
    )
    (out / "sim_manifest.json").write_text(json.dumps(manifest, indent=2))


if __name__ == "__main__":
    main()
