# Experiment and validation tracker (ViralScan-reproducibility)

Split from the package `PLAN.md` at ViralScan `4da467487fcd2e58253c5d774d5a866254f295a3` (decision D13): this file keeps the sections classed *experiment* or *both*
plus the full *Next action* section. The complete package tracker, including 9 package-only sections, lives in the
package repo at that commit. Section classification: package `audit/main-0/triage.tsv` (split tracker).

## Next action

- [~] `FUNC-NEW-01` (2026-11-26, user: "Test all"): full functional check (every CLI verb, package `bce1abb`) on three more datasets.
  GSE351695 (Zarkoob 2022): SARS-CoV-2 WA1 and influenza A PR8 in EpiAir airway tissue, each with a mock arm (GSM10139033/35, 29/31;
  mock arms test specificity). GSE230239 (Miranda 2023): LCLs with EBV + inherited HHV-6B (GSM7208744) and EBV + HHV-6A (GSM7208745);
  6A vs 6B specificity, very weak HHV-6 signal. GSE154900 (Rondeau 2020): BC-1 KSHV + EBV coinfection (GSM4682311/12; already in the
  development set, RUN-05). None is in EVID-06, GSE336913 or a planted panel; the owner-only package_holdout registry (Q128) was not
  checked. Fetch: `scripts/fetch_10x_library.sh` (SRA spot-count or ENA md5 check; lanes concatenated), jobs 26143850-857;
  runs 26143867-874 under `data/runs/round_2026-11-26_new_datasets/`. Paper inclusion needs its own protocol row before any scored use.
  2026-11-27: BC-1 rep 2 (GSM4682312, SRR12287753/754) is unusable: its SRA spots are 101+101 bp, both biological, with no
  barcode read (rep 1 is 28+89); `check chemistry` diagnosed it as cDNA-only R1. BC-1 continues with rep 1 only. Package fixes found on
  these data: CHEM-R1LEN-01 (#264, 10xv2 with 28 bp R1 refused) and PROGRAMS-EMPTY-01 (#265, rerun programs crashed on mock runs).
- [x] `REPIN-6106-01` (2026-11-26, `codex/cmp-simpleaf`): pin moves to package `6106d65f` (PR #257, PREFLIGHT-GTF-01:
  `run` fails before kb count when no viral GTF is available). No inventoried path changed since 3728a96; only
  PACKAGE_BASE_SHA, README and environment.yml move.
- [x] `CMP-SIMPLEAF-01` (2026-11-26, `codex/cmp-simpleaf`; user request, comparator only, no package change for 3.0): simpleaf 0.31.0 /
  alevin-fry 0.19.0 against the cat42d panel on EBV SRR12682296, HHV-6B SRR20710641, KSHV GSM5725695. User choices: index
  `--ref-type spliced+intronic` on Ensembl 116 GRCh38 primary assembly + Ensembl 116 GTF (the cat42d host release), `--resolution
  parsimony-em`, cells `--knee`; all else simpleaf defaults (rlen 91, k 31). Viral targets are the 6175 cat42d viral cDNA records
  added verbatim with `--spliced` (viral_panel.gtf lacks exon records for 2461 of them), so both tools see the same viral sequences.
  Scripts `scripts/cmp_simpleaf/{build_index.sh,quant.sh,compare.py}`; index job 26138242 (avx2 nodes). Measures: cell-set overlap, per-virus
  molecules and infected cells (run's `infected_min_molecules`), per-gene molecules on shared cells. A `--quantifier` backend is
  scoped only if this shows a real gain; kb stays the default.
