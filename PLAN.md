# Experiment and validation tracker (ViralScan-reproducibility)

Split from the package `PLAN.md` at ViralScan `4da467487fcd2e58253c5d774d5a866254f295a3` (decision D13): this file keeps the sections classed *experiment* or *both*
plus the full *Next action* section. The complete package tracker, including 9 package-only sections, lives in the
package repo at that commit. Section classification: package `audit/main-0/triage.tsv` (split tracker).

## Next action

- [~] `CMP-SIMPLEAF-01` (2026-11-26, `codex/cmp-simpleaf`; user request, comparator only, no package change for 3.0): simpleaf 0.31.0 /
  alevin-fry 0.19.0 against the cat42d panel on EBV SRR12682296, HHV-6B SRR20710641, KSHV GSM5725695. User choices: index
  `--ref-type spliced+intronic` on Ensembl 116 GRCh38 primary assembly + Ensembl 116 GTF (the cat42d host release), `--resolution
  parsimony-em`, cells `--knee`; all else simpleaf defaults (rlen 91, k 31). Viral targets are the 6175 cat42d viral cDNA records
  added verbatim with `--spliced` (viral_panel.gtf lacks exon records for 2461 of them), so both tools see the same viral sequences.
  Scripts `scripts/cmp_simpleaf/{build_index.sh,quant.sh,compare.py}`; index job 26137930. Measures: cell-set overlap, per-virus
  molecules and infected cells (run's `infected_min_molecules`), per-gene molecules on shared cells. A `--quantifier` backend is
  scoped only if this shows a real gain; kb stays the default.
