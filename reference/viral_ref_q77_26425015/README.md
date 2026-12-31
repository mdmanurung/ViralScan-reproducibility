# viral_ref_q77_26425015

Candidate Q77-restored G4 production reference. Status: built, not frozen. The G3/G4 freeze signature and `DEV-057` sign-off remain the user's.

## Why it exists

`DEV-055` disclosed that `viral_ref_bench01` passed `--genome-dlist <genome.fa>` alone, which in `kb_python` replaced the default `combined.fa` D-list and dropped `285,290` D-list k-mers (`2,809,430` vs Q77 `cat42d`'s `3,094,720`), and was built from `42c39200` plus an uncommitted 1-line `cache_dir` patch. On 2026-12-30 (`PUB-READY-PHASE0-1`), the owner decided to restore Q77 D-list parity (`combined.fa + genome.fa`) in `scripts/build_bundled_panel_ref.py` (`_prepare_genome_dlist`) and `build_reference.py`, while keeping `reference-1` (`dustmasker` soft-masking) unchanged.

`viral_ref_q77_26425015` (SLURM job `26425015`) is the resulting clean-SHA Q77 build.

## What was built

- **Builder & commit:** `scripts/build_bundled_panel_ref.py` at clean committed package SHA `a6a5ffba41a85bd6b723a17d339c82091e62b28b` (no uncommitted patches; subsequently merged into `ViralScan` `main` via PR #369).
- **Panel & host inputs:** identical to `viral_ref_bench01` — `viral-panel-v3.0` (`393` GTFs, archive sha256 `7c157694...`), Ensembl 116 human cDNA (`683eb193...`) and GTF (`ed992f0e...`). All 7 input/derived text files (`combined.fa`, `combined.gtf`, `viral.fa`, `viral_panel.gtf`, `panel.t2g`, `cdna.fa`, `host/host_cdna.gtf`) match `viral_ref_bench01` byte-for-byte (`6,712` indexed viral transcripts; `472,481` total targets).
- **D-list (Q77 parity restored):** concatenated `combined.fa` (`1822051d...`) + Ensembl GRCh38 primary assembly `genome.fa` (`1e74081a...`) into `dlist_combined_genome.fa` (`ae64638e...`). `n_dlist_kmers` increased from `2,809,430` (`bench01`) to **`3,095,695`** (`+286,265` k-mers, matching Q77 `cat42d`'s `3,094,720` plus the `+537` indexed viral transcripts).
- **Gene-program markers:** `10/10` gene-program viruses resolved `100%` of markers (`unresolved: []`, see `programme_markers.json`).

## Timing & equivalence checks

- **Build (`26425015`, 8 CPUs, 72G requested):** exit 0, wall `04:18:09`, Peak RSS `46.56 GiB` (`48,816,688 KiB`), `panel.idx` `533,245,548` bytes (`32b539a258d9a1b930ccf9dc54cbe6f9a13f30e9c68dd5ebff4df1fd8356a812`), `kb_python` bundled `kallisto 0.52.0` (`$PATH` had `0.51.1`).
- **Track A2 single-cell determinism (`26428287`, `g4_equiv_summary.json`):** two independent `viralscan run` executions (`q77_repA`, `q77_repB`) on a deterministic 2M-read subset of EBV `SRR12682296` (10x 3' v2 forward) against `viral_ref_q77_26425015/panel.idx` produced byte-identical `X`, `counts_unique`, and `viral_summary.tsv` (`19,615.0` EBV molecules, `9,878` unique, `124/1,481` called cells, `79/96` features).
- **Open before G4 closes:** Track A2 (`26428287`) tested run-to-run determinism on one `panel.idx`; cross-rebuild single-cell `kb count` BUS / `counts_unique` / `X` equality across two independent `viral_ref_q77` builds remains required before G4 closes, and `curated_combined_index` stays `digest_status: pending` / `sha256: null` until G3/G4 sign-off.

Output directory (not in git): `pub_ready_2026-12-30/viral_ref_q77_26425015`.
