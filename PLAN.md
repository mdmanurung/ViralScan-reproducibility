# Experiment and validation tracker (ViralScan-reproducibility)

Split from the package `PLAN.md` at ViralScan `4da467487fcd2e58253c5d774d5a866254f295a3` (decision D13): this file keeps the sections classed *experiment* or *both*
plus the full *Next action* section. The complete package tracker, including 9 package-only sections, lives in the
package repo at that commit. Section classification: package `audit/main-0/triage.tsv` (split tracker).

## Next action

- [~] `PARAM-CONSENSUS-01` (2026-11-27, `codex/param-consensus`; user: "Do experiments to find best parameters" and "Is it possible to do some
  probabilistic approach to make a consensus of reads call by the different methods?"). **explore / development only; nothing here picks a
  default before G5** (Q75 rule on planted truth; em-cell-af enters that grid by DEV-042; no arm is dropped from G5 because of this round).
  Scripts only so far, no job submitted. `scripts/param_consensus/`: fresh simulator `sim_spike_10x.py` (whole cells of an uninfected mock,
  held-out NCBI strain genomes via `fetch_heldout_genomes.py`, Phred-derived errors on R2/barcode/UMI, prevalence and heavy-tailed load as
  factors, per-molecule truth, protected-path guard), `sim_acceptance.py`, `panel_sibling_identity.py`, `extract_3p_offsets.py`, joiner
  `join_molecules.py` (+ `bam_to_molecules.py`), consensus `consensus_model.py`/`consensus_fit.py` (C0 vote, M0 plain Dawid-Skene
  baseline, M1 tempered dependence-aware model with simulation-trained rows), `score_arms.py`, `figs_param_consensus.py`, Slurm drivers
  `af_sweep.sh`, `vs_multimap_sweep.sh`, `build_index_spliced_only.sh`, `sim_smoke.sh`, `sim_library_pipeline.sh`, `submit_all.sh`
  (prints sbatch lines; `SUBMIT=1` to run). Tests `tests/test_param_consensus.py`.
  Review fixes applied: F3 (evidence BAM) is conditional on kb selection, so it is a sibling-split family only, never a detection or FP
  family; F1 label is the allocation-independent candidate set; one molecule export per library; alevin-fry quant always writes to a NEW dir
  from a symlinked read-only input; background viral molecules of the mock are dropped; mocks are an FP upper bound; EBV/HHV-6B/KSHV share is
  read as bleed only after orthogonal typing (`scripts/cmp_simpleaf/ebv_types.py` pattern). Open user choices: replicate count and every seed,
  library roles (GEO sheet), single-strain typing, simulation grid, the host-layer arm, consensus tiers and priors (flat Dirichlet(1) proposed),
  MIN_ROW_COUNT, tie margin, figure list (plot plan), package PR for per-method molecule weights. Every conclusion later cites an inspected
  figure; until then `unsupported: no inspected figure`.
  2026-11-27: user said "Go" on slice 1 (grid and inherited --knee list confirmed). Submitted af_sweep 26153219 and vs_sweep
  26153220 on EBV SRR12682296 (no seed used). Smoke simulation waits for a user seed; decisions 3-5 still open.
  2026-12-01 driver fix: job 26153220 logged `python: command not found` for every method yet Slurm said COMPLETED (no `-e`, bare
  `python`). Its sweep output is VOID and must be rerun. All `scripts/param_consensus/*.sh` now use `set -euo pipefail`, `"$PY" -m viralscan`
  (PY default the viralscan_test_full env, PATH prepended), and require `PIN` for PYTHONPATH. Sweeps record a failed method in `failed.txt`
  and exit 1 at the end. Default METHODS now include `host-conservative-em-cell-af` (package default since 2026-12-01). Tests in
  `tests/test_param_consensus.py`. Rerun needs `PIN` in the sbatch environment. af_sweep 26153219 not affected by the python bug, but its
  selfcheck step no longer swallows errors.
  2026-11-27 grill round 1 (user answers): Q1 M1 dependence-aware is primary, M0 and C0 baselines. Q2 EBV-2 held-out: find
  Kaymaz 2020 (PMID 32581102) genomes first. Q3 HPV16 held-out: A3 HQ644236 + D3 AF402678 (Burk 2013 Table 1). Q4 4 replicates
  per scenario (protocol.yaml:676 floor). Q5 root seed 123, stage seeds by the protocol hash scheme. Q6 2000 cells, prevalence
  0.5/2/10%. Q7 rebuild drift levels from within-type NCBI genome pairs (measured held-out divergence 0.53-0.99% vs synthetic
  1.25/3.0/4.8% from 2 pairs). Q8 add the spliced-only simpleaf arm. Q9 1-SE tie rule (protocol.yaml:810-823). Q10 package PR for
  per-method molecule weights (opt-in, no default change). Q11 strain typing gate before any share is called bleed. Smoke seed 123:
  job 26153284 failed (spool path), 26153287 failed (KeyError fasta, fixed 9e5769f5), rerun 26153670.
- [~] `TARGET-VERDICT-01` (2026-11-04, user decision; branch `codex/round-2026-11-04-target-verdicts`): read-level verdicts on the EXPECTED virus of eight positive libraries
  (EBV SRR12682296, HSV-1 SRR8315713, HHV-6B SRR20710641, KSHV GSM5725695 / GSM5725696 / BC-1 GSM4682311, HPV16 SRR19537341 and HN18 SRR13419165) with
  `viralscan evidence --splice --host-gtf`, on the round 2026-11-02 `combined_off` arm (`combined_off_r2` for HSV-1 and GSM5725696). Package `13ea776` worktree
  (`data/pkg_13ea776`; main is `ed7da79`, evidence/splice/strand code identical by `git diff`). GSM5725696 (23.7 M HHV-8 molecules, OOM at 24G/48G) runs on a seeded
  20,000-molecule subset (`scripts/target_verdict_subset.py`, seed 20261104); the other seven run in full. Job 25950550 (HPV16 evidence) has no `--splice`; HPV16 gets its own splice run here.
  CONFIDENT = expected positive by design + predominantly virus-best + clean matched negative where one exists (viral_summary.tsv of SRR19537339 / HN01). Exploratory, not reportable (pre G3/G4 freeze).
  Note, scripts and calls table: `analysis/round_2026-11-04/target_verdicts.md`. Jobs (2026-11-04): subset 25957773 (GSM5725696), libraries array 25957774 (rows 0-3,5-7), GSM5725696 evidence 25957775 (afterok 25957773). Results pending.
- [~] `RUN-01` (HHV-6B `SRR20710641`, measured 10xv2 reverse, R1 150 nt untrimmed; the full row is frozen in `provenance/PLAN_archive_2026-10.md`):
  - 2026-11-02 (`codex/round-2026-11-02-run0102`): submitted on pin `de55424`, jobs 25941191 (chem), 25941251/52/53 (off/artefact/twostep). Round-1 chemistry measured 10xv2 reverse, not v3; see `analysis/round_2026-11-02/hhv6b_SRR20710641.md`. Results pending.
  - 2026-11-04 (`codex/round-2026-11-02-run0102`): first try 25941251/52/53 (off/artefact/twostep) FAILED at the tchem check (5' v1/v2 has no kb technology); chem job 25941191 COMPLETED. Retry with `--force-technology` (`-x 10xv2 --strand reverse`): combined_off 25949101 and combined_artefact 25949102 COMPLETED (32 min, 3 h 58 min); twostep 25949103 PENDING (Priority). Calls (`combined_off`; artefact in brackets), from `data/runs/round_2026-11-02/hhv6b_SRR20710641/<arm>/SRR20710641/results/viral_summary.tsv`: HHV-6B 3,107 (3,102) molecules in 39 (38) of 5,163 called cells; HIV-1 18 molecules in 7 cells, `detected True`; HHV-6A 12.9 molecules in 0 cells, `detected False`. No read-level evidence yet for any of the three. Target-call read validation job 25950203 was CANCELLED by the user (2026-11-04 02:33) as redundant and never ran; no `evidence/` dir. DSR-02 for HIV-1 and HHV-6A is not submitted. Row stays open.
- [~] `RUN-02` (EBV `SRR12682296`, measured 10x v2; same archive):
  - 2026-11-02 (`codex/round-2026-11-02-run0102`): submitted on pin `de55424`, jobs 25941190 (chem), 25941248/49/50 (off/artefact/twostep). Results pending; see `analysis/round_2026-11-02/ebv_SRR12682296.md`.
  - 2026-11-04: all arms COMPLETED (25941248 off, 25941249 artefact, 25941250 twostep; chem 25941190). EBV 735,872 / 736,112 / 760,565 molecules in 2,400 / 2,404 / 2,494 called cells (90.7 / 90.3 / 89.7 %; called cells 2,647 / 2,662 / 2,781). Largest off-target call is 2 molecules, so no DSR-02 is needed. No HHV-6B call in any arm. Source: `data/runs/round_2026-11-02/ebv_SRR12682296/<arm>/SRR12682296/results/viral_summary.tsv`; details in the md. Row stays open.
- [~] `VAL-06` / `VAL-09` (lane P4, `codex/lane-p4-truth-panel-repro`; main rows are frozen in `provenance/PLAN_archive_2026-10.md`, notes carried here, code only, no data):
  - **2026-11-04 (`codex/lane-p4-truth-panel-repro`, lane P4, code only, no data):** (a) **M8 is closed by removal, not left.** The protocol
    text under `calibration.freeze_scope` removed the former M8 tier calibration error "because the nominal confidence of a tier is defined
    nowhere"; tier behaviour is reported by D18 and D19 alone, so no calibration scorer is built (a nominal confidence would be an invented
    definition). The 2026-10-12 "Left (a)" is superseded. (b) **D21 code done:** new `scripts/v3_burden.py` (`burden_per_10k`: target over the
    frozen common host-plus-virus gene sum from one layer, per 10,000; empty common set, target outside it, a common gene missing and a zero
    denominator keep the row with a reason; `burden_concordance`: per-sample signed relative difference over the mean, M9 form, and the median;
    no threshold). Tests `tests/test_v3_burden_freeze.py`. **Left:** the frozen common gene set itself comes from a real run (`DEF-00`/G3),
    M7 still needs two-step output on identical input (cluster), and wiring LOD to run calls waits on the tier cutoffs (G3). Row stays `[~]`.
  - **2026-11-04 (`codex/lane-p4-truth-panel-repro`, lane P4, mechanism only):** `scripts/v3_freeze.py` (`build` / `verify`) writes and checks the
    freeze record: `GENERATOR_VERSION`, the new `v3_score.SCORER_VERSION` (`viralscan-v3-scorer/1`), the protocol sha256, the six `seeds.*`
    read from the protocol (a `pending` seed raises, so no freeze exists before G3 freezes `seeds.generation`), the holdout-salt sha256 if
    given, and a sha256 for every file of a tiny-panel output directory, sealed with a self digest; `build` never overwrites. Tests
    `tests/test_v3_burden_freeze.py`. No freeze file is committed. **Left (user/G3):** freeze `seeds.generation` and the factor levels, supply
    the holdout salt digest, pick the tiny-panel generator arguments to freeze, then run `build` and commit the file.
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
