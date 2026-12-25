# viral_ref_bench01

Candidate benchmark reference. Status: built, not frozen. The G3 freeze signature and the DEV row are the user's.

## Why it exists

`viral_ref_cat42d` is lost: its directory is not on disk and the local data checkout is gone (PLAN `REF-04`).
The G4 annotation hash check cannot run without it. The user approved a new reference on 2026-12-21.
Initially built for the head-to-head benchmark only, `DEV-053`–`DEV-056` (draft, pending user sign-off) subsequently
proposed `viral_ref_bench01` as the G4 v3 production reference replacing lost `viral_ref_cat42d` (amending `DEV-035`).
No frozen G3 ledger row is touched; G3 sign-off stays with the user.
Its hashes differ from the cat42d hashes in `REF-04` on purpose: the annotation is the current 393-GTF panel
(`6,712` indexed viral transcripts vs `6,175` in `cat42d`, `+537`).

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
- Flags (release pin plus host-only genome D-list): `--ensembl-release 116 --homopolymer-run-length 20 --lowcomplexity-kmer-mask --genome-dlist <genome.fa>`.
  No `--strict-reference`, no `--strict-reconciliation`: the cat42d recipe used neither.
  **Q77 D-list departure (`DEV-055`, pending owner decision):** passing `--genome-dlist <genome.fa>` alone in `kb_python`
  replaces the default `combined.fa` D-list rather than appending to it, so whole viral genomes are omitted and
  `n_dlist_kmers` is `2,809,430` (`-285,290` / `-9.2%` vs Q77 `cat42d`'s `3,094,720` from `combined.fa + GRCh38-2024-A`).
  Also note `env.txt` logs `$PATH` `kallisto 0.51.1` while `index_inspect.json` confirms `kb_python` used bundled `kallisto 0.52.0`,
  and the 1-line `cache_dir` patch (`code_42c39200.patch.diff`) was subsequently committed in ViralScan PR #343 (`251c3fe5`);
  a clean G4 rebuild should run from a clean committed SHA.
- NCBI FASTAs came from the existing cache (`NCBI_EMAIL` is a dummy value, so a cache miss fails the build).

## Files

- `build_bench01.sbatch`: the job script. `jobs.txt`: Slurm job ids.
- `manifest.json`, `hashes.sha256`, `env.txt`, `anello_star.sha256`, `index_inspect.json`: build record.
- `code_42c39200.patch.diff`: one-line keyword fix to the builder (see below).

## Result

Job 26370198 COMPLETED in 3 h 36 min (8 CPUs, 96G requested, MaxRSS 50.7 GB). The first submit, 26370186, failed after 1 min:
`build_bundled_panel_ref.py` at 42c39200 passes `cache_dir` positionally to `fetch_host_cdna`, which has taken it as keyword-only since package PR #326.
The run copy of the builder uses `cache_dir=host_cache`. This is a package bug on main (the builder script is untested after #326); no algorithm change.
Index: 472,481 targets, k 31, kallisto 0.52.0 (bundled with kb_python). The script also built the STAR anellovirus index `anello_star/`.

Determinism rerun: subsequently run in job `26376124` (`DEV-053`–`DEV-056`). All 7 input/derived text files
(`combined.fa`, `combined.gtf`, `viral.fa`, `viral_panel.gtf`, `panel.t2g`, `cdna.fa`, `host/host_cdna.gtf`) were
byte-identical, `kallisto inspect` matched (`472,481` targets, `85,523,958` k-mers, `2,809,430` D-list k-mers), and
synthetic 120k-read bulk `kallisto quant` `abundance.tsv` was byte-identical (max diff `0.0`), while raw `panel.idx`
bytes differed under `kb_python` bundled `kallisto 0.52.0`
(`f2ed67900d52568ca84235a01fc830f05611a6c311dcd85dc9ac0ce752dea21d` vs
`00664dd29afc8f5042e7fa0457f5ca335f66cb9043752ba81e5ec025bc7c3022`). Single-cell `kb count` BUS / `counts_unique` / `X`
equality on a fixed 10x read set remains unverified and is required before G4 closes.

Output directory (not in git): `/exports/archive/hg-funcgenom-research/mdmanurung/benchmark_ref_2026-12-21/viral_ref_bench01`.
