# G5 explore: allocation arms on four more planted libraries (G5-EXPLORE-ALLOC-02; EXPLORE / DEVELOPMENT)

Label: explore / development. Nothing here feeds a G5 choice (protocol R2.2, DEV-042 text). The result is a recommendation only.

## Answer

Keep `host-conservative-em-cell-af` as the default. No arm has a paired L1-error difference whose 95% library-bootstrap CI
lies below 0 (all levels, six libraries). `em-global`, `host-conservative` and `unique-weighted` are worse than the default
(CI above 0). `em-cell` and the two parsimony variants overlap the default. Evidence: `analysis/round_2026-12-03_g5explore_allocation02/fig2_paired_vs_default.png`
(opened and inspected). The default and `em-cell-af` give identical numbers in every library.

Limits, stated once:

- Plants are exact reads (error rate 0 in each plant manifest). Real reads add drift and sequencing error.
- The four KSHV libraries (GSM5725695 to GSM5725698) may be one series. They sit on top of each other in all three figures. I report a series-level sensitivity (3 series: EBV, HSV-1, KSHV) next to the library-level CI.
- EBV-1 (NC_007605.1) and EBV-2 (NC_009334.1) are not a protocol sibling pair, so the EBV-1/EBV-2 share is a stress test, not a protocol endpoint.
- `defaults_selection.data` needs training partitions. This explore can support a recommendation, not the formal G5 choice.
- Six libraries give at most C(11,6) = 462 distinct bootstrap resamples; three series give 10. Read "CI excludes 0" at that resolution.
- The L1 metric sums over the seven planted genomes in planted cells. Leakage to the other panel genomes is not in it. HHV-6A is scored separately (below).

## Data and arms

Libraries (DSR round 2c, `data/runs/work/dsr_round2c/runs/`, planted run plus unplanted twin, `plant/truth.tsv`, `output.resolved.sorted.bus`):
hsv1/sens07/SRR8315713 and kshv_gse190558/sens07/GSM5725695 to GSM5725698, plus the existing EBV SRR12682296 result from
`analysis/round_2026-12-02_g5explore_allocation/` (tables reused, EBV not rerun; its scorer output reproduced byte-identically by the generalized scorer). Each plant puts 7 genomes at levels 10, 100 and 1000 (7,770 reads; HPV-69, HHV-6B,
HPV-84, JC, EBV-1, EBV-2, HPyV-7), 21 pure-genome cell blocks, 7 to 20 cells each. Arms and invocation are those of PR #46
(`analysis/round_2026-12-02_g5explore_allocation/run_arm.sh`): package `6b6ede32`, `viralscan rerun multimap --run-dir <src> -o <out> --multimap-method <arm> [--multimap-af-resolution parsimony] --cores 8`,
package defaults for EM tolerance and iterations. Eight arms: host-conservative, em-cell, em-cell-af, host-conservative-em-cell-af (current default),
em-global, unique-weighted, and em-cell-af and the default with `parsimony` (flagged sensitivity rows).

Workarounds, as in ALLOC-01, plus one more:

1. Source runs keep only the sorted BUS. I copied each run to `<round>/src/<lib>/run_<planted|unplanted>` and copied the sorted BUS to `output.bus`.
2. The source configs point at `/exports/.../viral_ref_cat42d/build`. I linked that path to `data/references/panel_builds/viral_ref_cat42d` during the jobs and removed the link afterwards.
3. The configs also point at FASTQ paths that no longer exist (`.../viralscan_work/dsr_round2c/.../plant/planted/*_R1.fastq.gz`). The rerun can only re-derive from `output.bus`; any arm that makes Snakemake rerun `kb_count` fails.
   Attempt 1 copied the runs with `cp -r`. For GSM5725695 and GSM5725698 the copied `config.yaml` was newer than `log/kb.done`, so Snakemake reran `kb_count` and failed (smoke jobs 26190483_2 and _5, no results). I moved all attempt 1 output aside (`<round>/attempt1/`), recopied with `cp -a` (mtimes kept, `kb.done` newer than `config.yaml` in all 10 copies), and reran the smoke jobs.

Frozen scripts: `scripts_snapshot/` in this folder (copies submitted; `tasks.tsv` is superseded by `tasks_main.tsv`, because the smoke job is also the planted host-conservative result).

## Smoke

Job array 26190590 (one planted host-conservative job per library). Every library reproduced the source X matrix exactly (max absolute difference 0). All five libraries kept. Table: `tables/smoke_check.tsv`.

| library | cells | molecules |
|---|---|---|
| hsv1_SRR8315713 | 1,044,031 | 16,550,680 |
| kshv_GSM5725695 | 335,854 | 24,402,772 |
| kshv_GSM5725696 | 356,313 | 25,974,472 |
| kshv_GSM5725697 | 358,403 | 24,942,977 |
| kshv_GSM5725698 | 370,669 | 24,926,153 |

## Jobs

Smoke array 26190590 (5 jobs) and arm array 26190653 (75 jobs), 80 jobs in total, all COMPLETED, `-c 8 --mem=16G`. Elapsed 8 to 51 min; MaxRSS 3.3 to 10.8 GB
(highest: kshv_GSM5725696 planted, 10.2 to 10.8 GB; hsv1 and KSHV runs are larger than EBV). Table: `tables/jobs.tsv`, raw: `tables/sacct_raw.tsv`. Explore ledger: `explore_ledger.tsv` (80 rows, code sha 6b6ede32, label explore).
Scoring: array 26194351 (one job per library; array 26194335 failed on missing planted cells, see below).

## Scoring

- `scripts/g5_explore/score_allocation.py` now takes `--sample`, `--truth`, `--extra-genomes`, `--score-dir` and `--zero-missing-cells`. Defaults are unchanged: the EBV default run gave byte-identical `bleed.tsv`, `recovery.tsv` and decompressed `block_cell_delta.tsv.gz`.
- Planted cells missing from the count matrix: 1 cell in GSM5725696 (level 100) and 2 in GSM5725698 (levels 10 and 1000); `tables/missing_planted_cells.tsv`. Their planted barcode is absent from both the planted and twin matrix (probably off the 10xv3 whitelist), so their molecules are lost before allocation. I scored them as zero recovered, the same for every arm; this does not move paired differences but raises L1 in those two libraries (one level-1000 cell is 5% of that block).
- `scripts/g5_explore/aggregate_allocation.py`. Per library and arm: L1 error = sum over planted cells and the 7 planted genomes of |(planted minus twin count) minus planted count|, divided by planted molecules. Primary summary: all levels pooled (molecule-weighted, so level 1000 carries 90%); levels 10, 100 and 1000 are shown as strata. Wrong-sibling share = wrong-genome molecules / planted molecules within the block. HHV-6B to HHV-6A = delta on NC_001664.4 (HHV-6A, not planted) in HHV-6B blocks, scored for all libraries including EBV from its existing matrices.
- Paired difference = L1(arm) minus L1(host-conservative-em-cell-af) per library, then a bootstrap over libraries (10,000 resamples of the 6 libraries, seed 20261203; the same resamples for every arm within a level; 95% percentile CI). Cells are never resampled (RES-02). Sensitivity: the four KSHV differences are averaged first (3 series).
- The aggregation choices (primary endpoint, level weighting, seed, resample count) are mine, made for this explore; they are not user-approved plan rows.

## Results

All-level L1 error per planted molecule, library mean [95% library bootstrap CI]. Figure: `analysis/round_2026-12-03_g5explore_allocation02/fig1_l1_by_arm.png` (opened and inspected).
Paired difference from the default, same figure family: `analysis/round_2026-12-03_g5explore_allocation02/fig2_paired_vs_default.png` (opened and inspected). Series CI in the last column.

| arm | L1 | paired diff [CI] | libraries better / worse | series CI |
|---|---|---|---|---|
| host-conservative | 0.183 [0.172, 0.191] | +0.030 [+0.024, +0.035] | 0 / 6 | [+0.016, +0.035] |
| em-cell | 0.154 [0.146, 0.161] | +0.001 [-0.003, +0.005] | 2 / 4 | [-0.008, +0.005] |
| em-cell-af | 0.153 [0.148, 0.157] | 0 | identical to default | |
| host-conservative-em-cell-af (default) | 0.153 [0.148, 0.157] | reference | | |
| em-global | 0.187 [0.183, 0.191] | +0.034 [+0.029, +0.042] | 0 / 6 | [+0.030, +0.054] |
| unique-weighted | 0.172 [0.158, 0.181] | +0.018 [+0.009, +0.025] | 1 / 5 | [-0.004, +0.025] |
| em-cell-af, parsimony | 0.153 [0.149, 0.157] | +0.0001 [0, +0.0004] | 0 / 2 (4 tied) | [0, +0.0008] |
| default, parsimony | 0.153 [0.149, 0.157] | +0.0001 [0, +0.0004] | 0 / 2 (4 tied) | [0, +0.0008] |

Readings from `fig1_l1_by_arm.png` and `fig2_paired_vs_default.png`:

- The default, `em-cell-af`, `em-cell` and both parsimony arms sit within about 0.002 of each other at all levels combined. Per library the all-level L1 error of the default is 0.143 to 0.159.
- `host-conservative` and `em-global` are higher than the default in all six libraries (differences about +0.03). `unique-weighted` is higher in five of six; the exception is EBV, and its series-level CI includes 0.
- At level 100 (fig2, third panel) `em-cell` is better than the default in all six libraries by 0.004 [0.003, 0.005]. At level 1000 its sign flips and the CI spans 0 (2 better, 4 worse). This is one stratum of a secondary view, so it does not trigger the rule.
- At level 10 the differences come from EBV alone (the other five libraries show 0 for most arms in the second panel); the intervals there rest on one informative library.
- Each level 10 block has 10 molecules over 6 to 10 cells, so it is noisy; the pooled L1 error is 90% level 1000.

Wrong-sibling and absent-sibling share by level, one line per library, all eight arms: `analysis/round_2026-12-03_g5explore_allocation02/fig3_sibling_share.png` (opened and inspected). Values at level 1000 are in `tables/sibling_by_library.tsv`.

- EBV-2 to EBV-1: 0.25 to 0.57 in every arm and library at level 1000. `em-global` is highest (0.51 to 0.57) and `em-cell` lowest (0.25 to 0.34). This reproduces the EBV-only ordering of ALLOC-01 on the other five libraries.
- EBV-1 to EBV-2 at level 1000: about 0.10 to 0.12 for the `em-cell-af` family and `em-global` in the five new libraries, 0.18 to 0.23 for `em-cell`, `host-conservative` and `unique-weighted`. The EBV library alone is near 0 (-0.02 to -0.01) for the `em-cell-af` family, so it is the outlier among the libraries.
- HHV-6B to HHV-6A (absent sibling): at most 0.03 wrong molecules per planted molecule at levels 100 and 1000 in every arm except `em-global`, which gives exactly 0 in all libraries and levels (third row, fifth column). The default is 0.01 or less at level 1000. HSV-1 shows 0.08 at level 10 in every arm other than `em-global` (one block of 10 molecules over 9 cells).
- The four KSHV lines are almost the same in all panels, as expected if they are one series.

Not shown, so `unsupported: no inspected figure`: any claim about recovery per genome for the new libraries (the per-library `recovery.tsv` files are in `tables/score/`, no figure was drawn), host-homology false positives, and any real-data behaviour.

## Recommendation

Keep `host-conservative-em-cell-af`. The rule was: change only if the paired L1 CI excludes 0 on the better side. No arm meets it at the primary view (`fig2_paired_vs_default.png`, first panel). The tie-breaker stands.
This does not settle G5. A formal choice needs training partitions (`defaults_selection.data`) and real reads.

## Files

`tables/` (aggregates, per-library scorer outputs, smoke and job tables), `scripts_snapshot/` (submitted Slurm scripts and task lists), `explore_ledger.tsv`, three figures here, `PFR_ROW_DRAFT.md` (draft only; `protocol.yaml` and `deviations.yaml` not edited).
Large data stay untracked under `data/runs/round_2026-12-03_g5explore_allocation02/` (arm outputs, `src/`, `attempt1/`).
