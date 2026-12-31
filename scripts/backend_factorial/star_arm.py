"""STARsolo arms A3/A4/A5 of CMP-STAR2P-01 (host+virus index, GeneFull, Unique).

Purpose: align one library to the host+virus STAR index with the package's own
         STAR arguments (viralscan.star_hostvirus.align_cmd, pinned af8cb98).
Run:     star_arm.py --lib SRR12682296 --arm A3 --job-id $SLURM_JOB_ID
Inputs:  host+virus index (--index); library FASTQs (table below) or, for A4, the
         host-filtered reads under the A2 run dir (host_filtered/R{1,2}.fastq.gz);
         kb's plain-text on-list from the b1_functional_r2 run
Outputs: <run>/<lib>/<arm dir>/Solo.out/GeneFull/raw/, Aligned.sortedByCoord.out.bam,
         Log.final.out, provenance.json
Arms:    A3 two-pass raw FASTQ; A4 two-pass A2 host-filtered reads; A5 one-pass raw FASTQ.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

PINNED_SRC = "/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/pinned_snapshots/vs_pinned/af8cb98/src"
sys.path.insert(0, os.environ.get("PYTHONPATH", PINNED_SRC).split(":")[0])

from viralscan._internal.chemistry import cb_umi_geometry  # noqa: E402
from viralscan._internal.star_hostvirus import align_cmd  # noqa: E402
from viralscan._internal.star_run import run_star  # noqa: E402

DATA = Path(
    "/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data"
)
ROUND = DATA / "runs/round_2026-12-01_backend_factorial"
KB_RUN = DATA / "runs/round_2026-11-26_b1_functional_r2"
BIN = Path(
    "/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full/bin"
)
PACKAGE_SHA = "af8cb98"
# Strand inherited from each kb run's inferred strand (run_manifest strand_inference; plan: "strand inherited from the kb runs").
STRAND = {"SRR12682296": "forward", "SRR20710641": "reverse", "GSM5725695": "forward"}

REF = DATA / "inputs/benchmark_inputs/reference_strategy"
LIBS = {
    "SRR12682296": ("10xv2", REF / "SRR12682296/SRR12682296_1.fastq.gz", REF / "SRR12682296/SRR12682296_2.fastq.gz"),
    "SRR20710641": ("10xv2", REF / "SRR20710641/SRR20710641_1.fastq.gz", REF / "SRR20710641/SRR20710641_2.fastq.gz"),
    "GSM5725695": ("10xv3", DATA / "runs/work/dsr_round1/inputs/GSM5725695/GSM5725695_R1.fastq.gz", DATA / "runs/work/dsr_round1/inputs/GSM5725695/GSM5725695_R2.fastq.gz"),
}  # fmt: skip
ARMS = {  # arm -> (output dir name, two-pass)
    "A3": ("A3_star2p_raw", True),
    "A4": ("A4_star2p_hostfilter", True),
    "A5": ("A5_star1p_raw", False),
    # A3em (2026-12-01, user request): A3 on the exon-fixed index with STAR's EM for
    # multi-gene UMIs; writes the Unique matrix and UniqueAndMult-EM.mtx from one run.
    "A3em": ("A3em_star2p_raw_exonfix_em", True),
}
EXONFIX_INDEX = DATA / "references/starsolo/cat42d_hostvirus_2.7.11b_exonfix/index"
MULTIMAPPERS = {"A3em": ["Unique", "EM"]}  # every other arm: Unique
# Added to align_cmd: Unique is STAR's default (written out for the record); no CB filtering.
EXTRA_ARGS = ["--soloCellFilter", "None"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--lib", required=True, choices=sorted(LIBS))
    p.add_argument("--arm", required=True, choices=sorted(ARMS))
    p.add_argument(
        "--index", help="default: the first index; A3em: the exon-fixed index"
    )
    p.add_argument("--out-dir", help="override the run dir (smoke tests)")
    p.add_argument("--r1", help="override barcode read (smoke tests)")
    p.add_argument("--r2", help="override cDNA read (smoke tests)")
    p.add_argument(
        "--twopass", choices=["basic", "none"], help="override the arm's mode"
    )
    p.add_argument("--threads", type=int, default=16)
    p.add_argument("--job-id", default=os.environ.get("SLURM_JOB_ID", "interactive"))
    args = p.parse_args()

    if args.index is None:
        args.index = str(
            EXONFIX_INDEX
            if args.arm == "A3em"
            else DATA / "references/starsolo/cat42d_hostvirus_2.7.11b/index"
        )
    multimappers = MULTIMAPPERS.get(args.arm, ["Unique"])
    tech, r1, r2 = LIBS[args.lib]
    dirname, two_pass = ARMS[args.arm]
    out = Path(args.out_dir) if args.out_dir else ROUND / args.lib / dirname
    if args.arm == "A4" and not (args.r1 and args.r2):
        # A2 (kb --host-filter starsolo) writes host_filtered/R{1,2}.fastq.gz under its output.
        hits = sorted(
            (ROUND / args.lib / "A2_kb_hostfilter").glob("**/host_filtered/R1.fastq.gz")
        )
        if len(hits) != 1:
            sys.exit(
                f"A4 needs exactly one host_filtered/R1.fastq.gz under A2, found {hits}"
            )
        r1, r2 = hits[0], hits[0].with_name("R2.fastq.gz")
    r1, r2 = Path(args.r1 or r1), Path(args.r2 or r2)
    for f in (r1, r2):
        if not f.is_file():
            sys.exit(f"missing input {f}")
    mode = args.twopass or ("basic" if two_pass else "none")

    wl_name = {
        "10xv2": "10x_version2_whitelist.txt",
        "10xv3": "10x_version3_whitelist.txt",
    }[tech]
    whitelist = KB_RUN / args.lib / "run" / args.lib / "kb-python" / wl_name

    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty; refusing to overwrite")
    out.mkdir(parents=True, exist_ok=True)

    cmd = align_cmd(
        str(BIN / "STAR"), args.index, r1, r2, tech, str(out) + "/", args.threads,
        whitelist, strand=STRAND[args.lib],
    )  # fmt: skip
    cmd += (
        ["--soloMultiMappers", *multimappers]
        + EXTRA_ARGS
        + (["--twopassMode", "Basic"] if mode == "basic" else [])
    )

    star_version = subprocess.run(
        [cmd[0], "--version"], capture_output=True, text=True, check=True
    ).stdout.strip()
    provenance = {
        "lib": args.lib, "arm": args.arm, "star_version": star_version, "package_sha": PACKAGE_SHA,
        "technology": tech, "cb_umi_len": cb_umi_geometry(tech), "strand": STRAND[args.lib],
        "twopass_mode": mode, "solo_multimappers": multimappers, "whitelist": str(whitelist),
        "index": args.index, "r1": str(r1), "r2": str(r2), "slurm_job_id": args.job_id,
        "command": cmd,
    }  # fmt: skip
    (out / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")

    run_star(cmd, out, cb_len=cb_umi_geometry(tech)[0])
    subprocess.run(
        [str(BIN / "samtools"), "index", str(out / "Aligned.sortedByCoord.out.bam")],
        check=True,
    )
    if not (out / "Solo.out/GeneFull/raw/matrix.mtx").is_file():
        sys.exit("STAR finished without Solo.out/GeneFull/raw/matrix.mtx")


if __name__ == "__main__":
    main()
