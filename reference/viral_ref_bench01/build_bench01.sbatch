#!/bin/bash
# Purpose: build the benchmark reference viral_ref_bench01 (cat42d recipe, current 393-GTF panel).
# Run: sbatch build_bench01.sbatch   (writes only into $O; $O must not exist)
#SBATCH -J bench01_ref
#SBATCH -p all
#SBATCH -c 8
#SBATCH --mem=96G
#SBATCH -t 12:00:00
#SBATCH -o /exports/archive/hg-funcgenom-research/mdmanurung/benchmark_ref_2026-12-21/logs/bench01_%j.out
#SBATCH -e /exports/archive/hg-funcgenom-research/mdmanurung/benchmark_ref_2026-12-21/logs/bench01_%j.err
set -euo pipefail

B=/exports/archive/hg-funcgenom-research/mdmanurung/benchmark_ref_2026-12-21
CODE=$B/code_42c39200
O=${O:-$B/viral_ref_bench01}
E=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/viralscan_test_full
DLIST=/exports/archive/hg-funcgenom-research/mdmanurung/viralscan_e2e_2026-12-16/refs/grch38/genome.fa
mkdir "$O"
export PATH=$E/bin:$PATH PYTHONPATH=$CODE/src
export NCBI_EMAIL=cache-only@invalid.example   # all FASTAs come from the NCBI cache; a miss fails

ARGS=(--out "$O" --ensembl-release 116 --homopolymer-run-length 20 --lowcomplexity-kmer-mask --genome-dlist "$DLIST")
{
  echo "package_sha $(cat "$CODE/PACKAGE_SHA")"
  python -c "import viralscan,sys;print('viralscan', viralscan.__file__)"
  echo "python $(python --version 2>&1)"
  echo "kb $(kb --version 2>&1 | head -1)"
  echo "kallisto $(kallisto version 2>&1 | head -1)"
  echo "bustools $(bustools version 2>&1 | head -1)"
  echo "minimap2 $(minimap2 --version 2>&1 | head -1)"
  echo "dustmasker $(dustmasker -version 2>&1 | head -1)"
  echo "panel_zip viral-panel-v3.0 sha256 7c157694cbf2b7f85bab676eb5a64fcfab13f82b22dea17ac0c687f780b4c931"
  echo "code_patch (keyword cache_dir for fetch_host_cdna, API change of #326):"; cat "$B/code_42c39200.patch.diff"
  echo "gtf_files $(ls "$CODE"/src/viralscan/data/*.gtf | wc -l)"
  sha256sum "$DLIST"
  sha256sum ~/.cache/viralscan/ensembl/human/release-116/*.gz
  echo "command python $CODE/scripts/build_bundled_panel_ref.py ${ARGS[*]}"
} > "$O/env.txt"

cd "$CODE"
python scripts/build_bundled_panel_ref.py "${ARGS[@]}"

cd "$O"
sha256sum combined.gtf cdna.fa panel.t2g panel.idx viral.fa viral_panel.gtf combined.fa host/host_cdna.gtf > hashes.sha256
echo BUILD_DONE
