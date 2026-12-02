#!/usr/bin/env bash
# Fetch one 10x library (all its runs) and write <OUT>/<LIB>_R1.fastq.gz and <OUT>/<LIB>_R2.fastq.gz.
# PLAN DATA-2026-11-26-01. Each job runs its own copy of this file.
# Usage: fetch_10x_library.sh MODE LIB OUT RUN [RUN ...]
#   MODE sra   : fasterq-dump --split-files --include-technical; 10x v3 spots are I1 (8), R1 (28), R2 (cDNA),
#                so R1 = _2 and R2 = _3. The read count of every file is checked against the SRA spot count.
#   MODE ena   : curl ENA _1/_2 with the md5 ENA lists.
#   MODE local : RUN is a directory holding <SRR>_1.fastq.gz and <SRR>_2.fastq.gz with md5.txt (already downloaded).
# Runs of one library are lanes of the same library, so they are concatenated (gzip members concatenate safely).
set -euo pipefail
MODE=$1; LIB=$2; OUT=$3; shift 3
DL=/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/vs_dl/bin
THREADS=${SLURM_CPUS_PER_TASK:-8}
TMP=${TMPDIR:-/tmp}/fetch_${LIB}_$$
mkdir -p "$OUT" "$TMP"
trap 'rm -rf "$TMP"' EXIT
R1=$OUT/${LIB}_R1.fastq.gz; R2=$OUT/${LIB}_R2.fastq.gz
[ -s "$R1" ] && [ -s "$R2" ] && { echo "exists: $R1"; exit 0; }
: > "$TMP/r1.list"; : > "$TMP/r2.list"
for RUN in "$@"; do
  case $MODE in
    sra)
      "$DL/prefetch" -O "$TMP" --max-size 200G "$RUN"
      "$DL/fasterq-dump" --split-files --include-technical -e "$THREADS" -t "$TMP" -O "$TMP" "$TMP/$RUN"
      SPOTS=$("$DL/vdb-dump" --info "$TMP/$RUN" | awk -F': ' '/^SEQ/{gsub(/,/,"",$2); print $2}')
      for k in 1 2 3; do
        n=$(( $(wc -l < "$TMP/${RUN}_$k.fastq") / 4 ))
        [ "$n" -eq "$SPOTS" ] || { echo "read count $RUN _$k: $n != $SPOTS" >&2; exit 2; }
      done
      L1=$(head -2 "$TMP/${RUN}_2.fastq" | tail -1 | tr -d '\n' | wc -c)
      [ "$L1" -ge 26 ] && [ "$L1" -le 30 ] || { echo "$RUN _2 length $L1 is not a barcode read" >&2; exit 2; }
      pigz -p "$THREADS" -c "$TMP/${RUN}_2.fastq" > "$TMP/${RUN}_R1.fastq.gz"
      pigz -p "$THREADS" -c "$TMP/${RUN}_3.fastq" > "$TMP/${RUN}_R2.fastq.gz"
      rm -f "$TMP/${RUN}"_?.fastq; rm -rf "${TMP:?}/$RUN"
      echo "$TMP/${RUN}_R1.fastq.gz" >> "$TMP/r1.list"; echo "$TMP/${RUN}_R2.fastq.gz" >> "$TMP/r2.list"
      echo -e "$RUN\tsra\t$SPOTS" >> "$OUT/${LIB}.runs.tsv"
      ;;
    ena)
      META=""
      for try in 1 2 3 4 5 6 7 8 9 10; do  # the ENA portal API returns transient 5xx
        META=$(curl -sS -fL "https://www.ebi.ac.uk/ena/portal/api/filereport?accession=$RUN&result=read_run&fields=fastq_ftp,fastq_md5&format=tsv" | tail -1) && [ -n "$META" ] && break
        sleep 60
      done
      [ -n "$META" ] || { echo "ENA metadata unavailable for $RUN" >&2; exit 2; }
      URLS=$(echo "$META" | cut -f2); MD5S=$(echo "$META" | cut -f3)
      for k in 1 2; do
        u=$(echo "$URLS" | cut -d';' -f$k); m=$(echo "$MD5S" | cut -d';' -f$k)
        # old curl here has no --retry-all-errors: resume (-C -) in a loop until the md5 matches
        for try in 1 2 3 4 5 6 7 8 9 10; do
          curl -sS -fL --retry 5 --retry-delay 30 -C - -o "$TMP/${RUN}_$k.fastq.gz" "https://$u" || true
          echo "$m  $TMP/${RUN}_$k.fastq.gz" | md5sum -c --status - && break
          sleep 30
        done
        echo "$m  $TMP/${RUN}_$k.fastq.gz" | md5sum -c -
      done
      echo "$TMP/${RUN}_1.fastq.gz" >> "$TMP/r1.list"; echo "$TMP/${RUN}_2.fastq.gz" >> "$TMP/r2.list"
      echo -e "$RUN\tena\t$MD5S" >> "$OUT/${LIB}.runs.tsv"
      ;;
    local)
      base=$(basename "$RUN")
      (cd "$RUN" && md5sum -c md5.txt)
      echo "$RUN/${base}_1.fastq.gz" >> "$TMP/r1.list"; echo "$RUN/${base}_2.fastq.gz" >> "$TMP/r2.list"
      echo -e "$base\tlocal\t$(cat "$RUN/md5.txt" | tr '\n' ' ')" >> "$OUT/${LIB}.runs.tsv"
      ;;
    *) echo "unknown mode $MODE" >&2; exit 2;;
  esac
done
xargs cat < "$TMP/r1.list" > "$R1.part"; xargs cat < "$TMP/r2.list" > "$R2.part"
mv "$R1.part" "$R1"; mv "$R2.part" "$R2"
sha256sum "$R1" "$R2" > "$OUT/${LIB}.sha256"
echo "done $LIB"
