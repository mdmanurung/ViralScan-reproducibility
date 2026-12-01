#!/usr/bin/env bash
#SBATCH --job-name=a6_v220
#SBATCH --partition=highmem
#SBATCH --nodes=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=384G
#SBATCH --time=48:00:00
# 384G matches the legacy highmem tier: v2__SRR6825024 (job 25694919) peaked at 210 GiB in the 2.2.0 multimap step.
# Arm A6 of CMP-STAR2P-01 (and CMP-06): evonk's ViralScan 2.2.0, unmodified, on the cat42d index.
# Run (one job per library, see PLAN CMP-STAR2P-01):
#   sbatch --export=ALL,ARM_ID=SRR12682296,TECH=10xv2,R1=<fq1>,R2=<fq2> \
#          --output=<slurm>/a6_v220_%x_%j.log scripts/backend_factorial/v220_arm.sbatch
# Optional: OUTROOT (default: the round dir) for smoke tests.
# Inputs : cat42d panel.idx, panel.t2g (8-column kb-ref t2g, read as is), viral_panel.gtf (viral-only), two FASTQs.
# Outputs: $OUTROOT/$ARM_ID/A6_v220/{run/, conda_shim/, conda_list.txt, provenance.json, fastq_sha256.txt}
set -euo pipefail

: "${ARM_ID:?}" "${TECH:?}" "${R1:?}" "${R2:?}"
ENV=/exports/archive/hg-funcgenom-research/evonk/conda/envs/test_viralscan # read-only, never written
REPO=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
BUILD=$REPO/data/references/panel_builds/viral_ref_cat42d/build
OUTROOT=${OUTROOT:-$REPO/data/runs/round_2026-12-01_backend_factorial}
ARM=$OUTROOT/$ARM_ID/A6_v220

# 2.2.0 prompts if -o exists and is non-empty, so it gets a fresh sub-dir and provenance sits beside it.
test ! -e "$ARM/run" || { echo "refusing to overwrite $ARM/run" >&2; exit 1; }
mkdir -p "$ARM"
# 2.2.0 calls `snakemake --use-conda`, which needs a `conda` executable on PATH even though no rule
# declares a conda env. The 2.2.0 env has none, so link one from another env (last on PATH, used for nothing else).
CONDA_BIN=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/cite-r/bin/conda
mkdir -p "$ARM/conda_shim" && ln -sf "$CONDA_BIN" "$ARM/conda_shim/conda"
export PATH=$ENV/bin:$PATH:$ARM/conda_shim BUILD ENV ARM_ID TECH R1 R2 CONDA_BIN

# Pin the version and the environment spec before running (from conda-meta; no conda needed).
$ENV/bin/python -I - "$ENV" "$ARM/conda_list.txt" <<'PY'
import json, sys
from pathlib import Path
env, out = Path(sys.argv[1]), Path(sys.argv[2])
rows = sorted(
    (m["name"], m["version"], m["build"], m.get("channel", ""))
    for m in (json.loads(p.read_text()) for p in (env / "conda-meta").glob("*.json"))
)
out.write_text("# name version build channel (from conda-meta of the read-only env)\n"
               + "\n".join("\t".join(r) for r in rows) + "\n")
PY
$ENV/bin/python -c "import importlib.metadata as m; v = m.version('viralscan'); assert v == '2.2.0', v"
sha256sum "$R1" "$R2" > "$ARM/fastq_sha256.txt"

CMD=(
  "$ENV/bin/viralscan"
  -t "$BUILD/panel.t2g" -i "$BUILD/panel.idx" -gtf "$BUILD/viral_panel.gtf"
  -x "$TECH" -c "$SLURM_CPUS_PER_TASK" -o "$ARM/run" -s1 "$R1" -s2 "$R2"
)
$ENV/bin/python -I - "$ARM/provenance.json" "${CMD[*]}" <<'PY'
import hashlib, json, os, sys
from datetime import datetime, timezone
b = os.environ["BUILD"]
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()
json.dump({
    "arm": "A6_v220", "plan_rows": ["CMP-STAR2P-01", "CMP-06"], "library": os.environ["ARM_ID"],
    "software": "viralscan 2.2.0 (evonk original, unmodified)",
    "env": os.environ["ENV"], "env_spec": "conda_list.txt in this directory",
    "command": sys.argv[2], "technology": os.environ["TECH"],
    "strand": "none (2.2.0 has no --strand; kallisto default)", "host_filter": "none",
    "reference": {"index": b + "/panel.idx", "t2g": b + "/panel.t2g", "gtf": b + "/viral_panel.gtf",
                  "sha256": {k: sha(f"{b}/{k}") for k in ("panel.idx", "panel.t2g", "viral_panel.gtf")}},
    "fastq": [os.environ["R1"], os.environ["R2"]], "fastq_sha256_file": "fastq_sha256.txt",
    "conda_shim": "snakemake --use-conda needs a conda binary; linked " + os.environ["CONDA_BIN"] + " (no rule uses a conda env)",
    "slurm_job_id": os.environ.get("SLURM_JOB_ID"), "node": os.uname().nodename,
    "started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
}, open(sys.argv[1], "w"), indent=2)
PY

"${CMD[@]}"
echo "done $(date -u +%FT%TZ)" > "$ARM/DONE"
