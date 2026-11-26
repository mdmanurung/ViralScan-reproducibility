# B1-FUNC-01: every ViralScan 3.0.0b1 verb on EBV, HHV-6B and KSHV

Every CLI step passed on all three real libraries (package `3728a96`, cat42d index, `--gtf viral_panel.gtf`).
The failures on the way were driver mistakes, fixed below; none was a package bug, but two exposed package
gaps that are now fixed (PREFLIGHT-GTF-01, HOSTRESP-CALLED-01).

Per-step exit codes and seconds: `round_2026-11-26_b1_functional/<ID>/steps.tsv` (every attempt, in order).

| Step | EBV SRR12682296 | HHV-6B SRR20710641 | KSHV GSM5725695 |
|---|---|---|---|
| `check env --profile full`, `check chemistry` | pass | pass | pass |
| `run --kb-params auto` | pass, 36.6 min | pass, 19.5 min | pass, 62.6 min |
| `check run`, `status`, `open_run` | pass | pass | pass |
| `evidence --splice --html --cell-tags` | pass, 88 min | pass, 37 min | pass, 45 min |
| `evidence-plot --coverage-map` | pass | pass | pass |
| `rerun multimap --multimap-method em` | pass | pass | pass |
| `rerun programs` | pass | pass | pass |
| `rerun hostresponse` (called-cell host h5ad) | pass, 47 min | pass | pass, 49 min |
| `discover run` (STAR host filter + Kraken2) | pass, 104 min | pass, 204 min | pass, 156 min |

Coverage maps (`<ID>/coverage_map.VIRUS_<accession>.png`) render for the most-read viral contig of each library;
they say `annotation_missing` because the driver passed no `--annotation`. The KSHV map shows two sharp 3'-end
peaks (`GSM5725695/coverage_map.VIRUS_NC_009333.1.png`, inspected).

`discover` top candidates (`<ID>/discover_candidates_top5.tsv`): EBV library, human gammaherpesvirus 4 in 2518
cells; KSHV library, human gammaherpesvirus 8 in 3057 cells; HHV-6B library, human betaherpesvirus 6B in 50 cells,
below Proteus phage VB_PmiS-Isfahan in 2336 cells. The same phage is a candidate in the EBV library, so it is
likely a Kraken2 database artefact; not investigated (unsupported: no inspected figure).

## Driver mistakes and fixes

- No `--gtf`: the analysis rule failed after kb count (20-29 min). Fixed in the driver; package now fails before
  kb count (PREFLIGHT-GTF-01, PR #257).
- `discover` without a host filter, then with the 10x STAR index (2.7.1a, refused by STAR 2.7.11b): fixed by
  `--host-filter starsolo --host-index` on the GRCh38-2024-A index rebuilt for 2.7.11b.
- `rerun hostresponse` with the unfiltered kb AnnData densified every barcode and was killed at 64 GB (EBV,
  KSHV; exit 137). The driver now passes a called-cell, host-gene h5ad; the package now restricts to called cells
  itself (HOSTRESP-CALLED-01, PR #258).
- Replacing the driver while jobs executed it shifted bash's read offset: the KSHV job died on a syntax error
  and the EBV job skipped its later steps. No data was lost; each job now runs its own copy
  (`scripts/functional_check_b1_post.sh`).
