# viral_ref_bench01

Candidate benchmark reference. Status: built, not frozen. The G3 freeze signature and the DEV row are the user's.

## Why it exists

`viral_ref_cat42d` is lost: its directory is not on disk and the local data checkout is gone (PLAN `REF-04`).
The G4 annotation hash check cannot run without it. The user approved a new reference on 2026-12-21.
bench01 replaces cat42d for the head-to-head benchmark only. No frozen G3 ledger row is touched.
Its hashes differ from the cat42d hashes in `REF-04` on purpose: the annotation is the current 393-GTF panel.

## What was built

- Builder: `scripts/build_bundled_panel_ref.py` at package commit `42c39200aaecc2c6acdf167acee7df53abe5a8fa` (origin/main on 2026-12-21).
  This is the cat42d recipe (`scripts/slurm_g4_cat42d_rebuild_r2.sh`).
- Recorded choice: the task text named `viralscan build ref`. That command takes accessions and sources annotation from NCBI.
  It cannot take the curated panel GTFs, so it would not rebuild the cat42d content. The bundled-panel builder does.
- Panel: `viralscan data fetch`, tag `viral-panel-v3.0`, archive sha256
  `7c157694cbf2b7f85bab676eb5a64fcfab13f82b22dea17ac0c687f780b4c931`, 393 GTFs. All 393 hashes match
  `curation/panel/gtf_corpus_manifest.tsv` in the package.
- Host: Ensembl release 116 cDNA and GTF. The cached files match the showcase and the frozen cat42d host inputs
  (GTF `ed992f0e...`, cDNA `683eb193...`).
- D-list: the showcase GRCh38 `genome.fa`, sha256 `1e74081a49ceb9739cc14c812fbb8b3db978eb80ba8e5350beb80d8ad8dfef3b`.
- Flags (same as the G4 rebuild, plus the release pin): `--ensembl-release 116 --homopolymer-run-length 20 --lowcomplexity-kmer-mask --genome-dlist <genome.fa>`.
  No `--strict-reference`, no `--strict-reconciliation`: the cat42d recipe used neither.
- NCBI FASTAs came from the existing cache (`NCBI_EMAIL` is a dummy value, so a cache miss fails the build).

## Files

- `build_bench01.sbatch`: the job script. `jobs.txt`: Slurm job ids.
- `manifest.json` and `hashes.sha256`: added after the build finishes.

Output directory (not in git): `/exports/archive/hg-funcgenom-research/mdmanurung/benchmark_ref_2026-12-21/viral_ref_bench01`.
