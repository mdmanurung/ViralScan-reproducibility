"""PARAM-CONSENSUS-01: write the scenario JSON files for sets S0, S1, S1b, S2, S3, S4.

Purpose: one JSON per set, replicate and prevalence, read by sim_spike_10x.py. Prevalence is a factor
         (default 0.5, 2 and 10 % of cells) and loads are heavy tailed (lognormal), so em-global and
         sibling-weighted see a realistic pool. Replicate seeds are the user's choice: no default.
Run:     python make_scenarios.py --cdna cdna.fa --drift drift_levels.json --heldout-dir DIR \
             --related-hpv related_hpv.json --seeds 11 12 13 --out OUTDIR
Inputs:  cdna.fa            cat42d cDNA (headers carry chr:<accession>)
         drift_levels.json  from panel_sibling_identity.py
         DIR/heldout_manifest.tsv and DIR/<accession>.fa   from fetch_heldout_genomes.py (rows flagged ok only)
         related_hpv.json   from panel_sibling_identity.py
Outputs: OUTDIR/<set>_p<prevalence>_s<seed>.json
"""

import argparse
import itertools
import json
import re
from pathlib import Path

import pandas as pd

from common import fresh_dir, read_fasta

LOAD = dict(
    kind="lognormal", median=20, sigma=1.3, min=1, max=2000
)  # heavy tail; match to the b1 infected-cell loads before the full run
GENOMIC, ANTISENSE = (
    0.10,
    0.02,
)  # placeholders: replace with the fractions measured in the b1 evidence BAMs
ACC = dict(
    EBV1="NC_007605",
    EBV2="NC_009334",
    HHV6A="NC_001664",
    HHV6B="AF157706",
    HPV16="NC_001526",
    SARS2="NC_045512",
    PR8="NC_00201[6-9]|NC_00202[0-3]",
)


def transcript(acc, drift):
    return dict(
        kind="transcript",
        pattern=f"chr:({acc})",
        drift=drift,
        genomic_fraction=0,
        antisense_fraction=ANTISENSE,
    )


def heldout(manifest, fasta_dir, role):
    """Held-out genome path and divergence for one role, only when the near-duplicate check flagged it ok."""
    hit = manifest[(manifest.role == role) & (manifest.flag == "ok")]
    if hit.empty:
        return None
    return dict(
        genome_fasta=str(Path(fasta_dir) / f"{hit.accession.iloc[0]}.fa"),
        divergence=float(1 - hit.identity_est.iloc[0]),
    )


ROLE_TO_SOURCE = {
    "EBV-1": "EBV-1",
    "EBV-2": "EBV-2",
    "HHV-6A": "HHV-6A",
    "HHV-6B": "HHV-6B",
    "HPV16-variant": "HPV16",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cdna", required=True)
    ap.add_argument("--drift", required=True)
    ap.add_argument("--heldout-dir", required=True)
    ap.add_argument("--related-hpv", required=True)
    ap.add_argument("--seeds", nargs="+", type=int, required=True)
    ap.add_argument("--prevalences", nargs="+", type=float, default=[0.005, 0.02, 0.10])
    ap.add_argument("--n-cells", type=int, default=3000)
    ap.add_argument("--max-pairs", type=int, default=20000)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    out = fresh_dir(args.out)
    drift = json.loads(Path(args.drift).read_text())
    related = json.loads(Path(args.related_hpv).read_text())["accession"].split(".")[0]
    heads = {}
    read_fasta(args.cdna, headers=heads)
    manifest = pd.read_csv(Path(args.heldout_dir) / "heldout_manifest.tsv", sep="\t")
    held = {r: heldout(manifest, args.heldout_dir, r) for r in manifest.role.unique()}

    def sets(d):
        """Return {set name: (sources, blocks)}; a mixture block has weights over sources."""
        s1 = {"EBV-1": transcript(ACC["EBV1"], d), "EBV-2": transcript(ACC["EBV2"], d)}
        return {
            "S0": ({}, []),
            "S1": (
                s1,
                [
                    dict(name="ebv1", weights={"EBV-1": 1}),
                    dict(name="ebv2", weights={"EBV-2": 1}),
                    dict(name="mix99_1", weights={"EBV-1": 0.99, "EBV-2": 0.01}),
                    dict(name="mix1_99", weights={"EBV-1": 0.01, "EBV-2": 0.99}),
                    dict(name="mix90_10", weights={"EBV-1": 0.9, "EBV-2": 0.1}),
                    dict(name="mix10_90", weights={"EBV-1": 0.1, "EBV-2": 0.9}),
                ],
            ),
            "S1b": (s1, [dict(name="ebv1", weights={"EBV-1": 1})]),
            "S2": (
                {"HHV-6A": transcript(ACC["HHV6A"], d), "HHV-6B": transcript(ACC["HHV6B"], d)},
                [dict(name="h6a", weights={"HHV-6A": 1}), dict(name="h6b", weights={"HHV-6B": 1})],
            ),
            "S3": (
                {"HPV16": transcript(ACC["HPV16"], d), "HPV-related": transcript(related, d)},
                [
                    dict(name="hpv16", weights={"HPV16": 1}),
                    dict(name="related", weights={"HPV-related": 1}),
                    dict(name="mix99_1", weights={"HPV16": 0.99, "HPV-related": 0.01}),
                ],
            ),
            "S4": (
                {"SARS-CoV-2": transcript(ACC["SARS2"], d), "PR8": transcript(ACC["PR8"], d)},
                [
                    dict(name="sars2", weights={"SARS-CoV-2": 1}),
                    dict(name="pr8", weights={"PR8": 1}),
                    dict(name="coinfection", weights={"SARS-CoV-2": 0.5, "PR8": 0.5}),
                ],
            ),
        }

    for seed, prev, (drift_name, d) in itertools.product(
        args.seeds,
        args.prevalences,
        [(k, v) for k, v in drift.items() if k in ("none", "far", "median", "near")],
    ):
        for name, (sources, blocks) in sets(d).items():
            for b in blocks:
                b["fraction"] = 1 / len(blocks)
            for key, src in sources.items():
                if src["kind"] == "transcript":  # the simulator reads transcripts from this cDNA file
                    src["fasta"] = str(Path(args.cdna).resolve())
                role = next(
                    (r for r, v in ROLE_TO_SOURCE.items() if v == key and held.get(r)), None
                )
                if role:  # genomic and antisense reads from the held-out genome; drift at least the measured divergence
                    src["genome_fasta"] = held[role]["genome_fasta"]
                    src["genomic_fraction"] = GENOMIC
                    src["drift"] = max(src["drift"], held[role]["divergence"])
                if not any(re.search(src["pattern"], h) for h in heads.values()):
                    raise ValueError(
                        f"{name}: pattern {src['pattern']!r} matches no cdna.fa record"
                    )
            scen = dict(
                name=name,
                seed=seed,
                drift_level=drift_name,
                prevalence=0.0 if name == "S0" else prev,
                n_cells=args.n_cells,
                max_pairs_per_cell=args.max_pairs,
                load=LOAD,
                sources=sources,
                blocks=blocks,
                label="explore / development",
            )
            (out / f"{name}_p{prev}_d{drift_name}_s{seed}.json").write_text(
                json.dumps(scen, indent=2)
            )
    (out / "heldout_sources_available.json").write_text(
        json.dumps({k: v for k, v in held.items()}, indent=2)
    )


if __name__ == "__main__":
    main()
