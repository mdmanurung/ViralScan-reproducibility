#!/usr/bin/env bash
# CMP-SIMPLEAF-01: simpleaf (piscem) index matching the cat42d panel.
#   host  : Ensembl 116 GRCh38 primary assembly + Ensembl 116 GTF, --ref-type spliced+intronic (user choice 2026-11-26)
#   viral : the 6175 cat42d viral cDNA records from cdna.fa (the kb index input; combined.fa holds 2343 whole genomes), added verbatim with --spliced,
#           so simpleaf and ViralScan see the same viral targets.
# Usage: sbatch -p all --constraint=avx2 -c 16 --mem=128G -t 12:00:00 build_index.sh OUTDIR
set -euo pipefail
OUT=$1
REPRO=/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility
CAT=$REPRO/data/references/panel_builds/viral_ref_cat42d/build
SRC=$REPRO/data/references/simpleaf_cat42d/src
ENV=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/simpleaf/bin
export PATH=$ENV:$PATH ALEVIN_FRY_HOME=$REPRO/data/references/simpleaf_cat42d/af_home
THREADS=${SLURM_CPUS_PER_TASK:-16}
mkdir -p "$OUT/inputs"
# Ensembl CHECKSUMS (sum) for the genome: 22450 861294
test "$(sum "$SRC/Homo_sapiens.GRCh38.dna.primary_assembly.fa.gz")" = "22450 861294"
[ -s "$OUT/inputs/genome.fa" ] || zcat "$SRC/Homo_sapiens.GRCh38.dna.primary_assembly.fa.gz" > "$OUT/inputs/genome.fa"
[ -s "$OUT/inputs/genes.gtf" ] || zcat "$CAT/host/Homo_sapiens.GRCh38.116.gtf.gz" > "$OUT/inputs/genes.gtf"
awk '/^>/{keep = ($1 !~ /^>ENST/)} keep' "$CAT/cdna.fa" > "$OUT/inputs/viral_cdna.fa"
n=$(grep -c '^>' "$OUT/inputs/viral_cdna.fa"); echo "viral cDNA records: $n"; test "$n" -eq 6175
sha256sum "$OUT"/inputs/* "$CAT/cdna.fa" "$CAT/panel.t2g" > "$OUT/inputs.sha256"
simpleaf --version > "$OUT/versions.txt"; alevin-fry --version >> "$OUT/versions.txt"; piscem --version >> "$OUT/versions.txt" 2>&1 || true
simpleaf index --output "$OUT/index" --fasta "$OUT/inputs/genome.fa" --gtf "$OUT/inputs/genes.gtf" \
  --ref-type spliced+intronic --spliced "$OUT/inputs/viral_cdna.fa" --threads "$THREADS"
echo done
