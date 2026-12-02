# G5 explore: allocation-method comparison on planted EBV truth (EXPLORE / DEVELOPMENT)

Label: explore / development. Nothing here feeds a G5 choice (protocol R2.2, DEV-042 text). One library, one run.

## Question

How do the multimap allocation arms split planted EBV-1 and EBV-2 molecules, and how many planted molecules does each
recover? Part (b), host-homology false positives, cannot be answered on this library: the background is EBV-positive and
the unplanted twin carries no host-homology truth.

## Data

- Planted run: `data/runs/work/dsr_round2c/runs/ebv/sens07/SRR12682296/run_planted`; twin: `run_unplanted` (read only).
- Truth: `.../plant/truth.tsv`, 7,770 planted reads, 7 genomes x levels 10/100/1000, 21 pure-strain cell blocks
  (7, 20 and 20 cells at levels 10, 100, 1000). EBV-1 is NC_007605.1, EBV-2 is NC_009334.1.
- Per cell, counts are planted minus twin, summed per genome (the library is EBV positive, mostly type 1).
- Package: ViralScan origin/main `6b6ede32` (PR #274), snapshot `data/pinned_snapshots/vs_pinned/6b6ede32`.

## Arms and commands

host-conservative, em-cell, em-cell-af, host-conservative-em-cell-af (current default), em-global, unique-weighted, and
em-cell-af and host-conservative-em-cell-af with `--multimap-af-resolution parsimony` (flagged sensitivity rows).
Package defaults for `--multimap-em-tol` and `--multimap-em-max-iter`. Driver `run_arm.sh` (in this folder):

```
$PY -m viralscan rerun multimap --run-dir <OUT>/src/run_<planted|unplanted> -o <OUT>/<run>/<arm> --multimap-method <arm> [--multimap-af-resolution parsimony] --cores 8
```

`--run-dir` takes the run root (the folder holding the sample folder), as in the b1 reruns. Two workarounds, both outside
the package and the source runs:

1. The source runs keep only `output.resolved.sorted.bus`, and the package re-derives that file from `output.bus` on every
   rerun (the first smoke job failed on the missing file). I copied each run to `<OUT>/src/run_*` and copied the retained sorted
   BUS to `output.bus` there. Sorting a sorted BUS changes nothing, and the run had no on-list, so no correction runs.
   Smoke check: host-conservative on run_planted reproduced the source run's X matrix exactly (max absolute difference 0,
   25,324,085 molecules).
2. The source config points at the old `/exports/.../viral_ref_cat42d/build`. I linked that path to
   `data/references/panel_builds/viral_ref_cat42d` while the jobs ran and removed the link afterwards.

Slurm (all `-p all -c 8 -t 12:00:00`; job 26183595 is the smoke job and also the planted host-conservative result):

| job | run | arm | mem requested | elapsed | MaxRSS |
|---|---|---|---|---|---|
| 26183595 | planted | host-conservative | smoke | 00:10:30 | 4.8 GB |
| 26183651 | planted | em-cell | 200G | 00:12:26 | 6.3 GB |
| 26183652 | planted | em-cell-af | 64G | 00:19:59 | 6.0 GB |
| 26183653 | planted | host-conservative-em-cell-af | 64G | 00:20:39 | 6.2 GB |
| 26183654 | planted | em-global | 200G | 00:10:44 | 5.6 GB |
| 26183655 | planted | unique-weighted | 64G | 00:10:31 | 4.7 GB |
| 26183656 | planted | em-cell-af_parsimony | 64G | 00:30:52 | 6.3 GB |
| 26183657 | planted | host-conservative-em-cell-af_parsimony | 64G | 00:30:52 | 6.3 GB |
| 26183658 | unplanted | host-conservative | 64G | 00:08:30 | 4.6 GB |
| 26183659 | unplanted | em-cell | 200G | 00:10:52 | 6.2 GB |
| 26183660 | unplanted | em-cell-af | 64G | 00:17:09 | 6.1 GB |
| 26183661 | unplanted | host-conservative-em-cell-af | 64G | 00:18:11 | 5.9 GB |
| 26183662 | unplanted | em-global | 200G | 00:09:23 | 5.8 GB |
| 26183663 | unplanted | unique-weighted | 64G | 00:08:41 | 4.6 GB |
| 26183664 | unplanted | em-cell-af_parsimony | 64G | 00:30:33 | 6.6 GB |
| 26183665 | unplanted | host-conservative-em-cell-af_parsimony | 64G | 00:28:24 | 6.6 GB |

MaxRSS was 4.6 to 6.6 GB in every job, far below the 200 GB reserved for em-cell and em-global. Raw table: `sacct_all.tsv`.
The first two smoke attempts (jobs 26183555 and 26183580) failed on the two workarounds above and left no results.
Eight jobs ran at once in one Snakemake work dir without conflict.

## Scoring

`scripts/g5_explore/score_allocation.py` (tables) and `plot_allocation.py` (figures). Unit = planted cell block; 1000
cell-bootstrap resamples inside each block, seed 20261202 (one stream per block, the same draws for every arm), 95 %
percentile intervals. Bleed = wrong-sibling share of twin-subtracted EBV molecules in the block's cells. Recovery =
twin-subtracted molecules on the block's genome / planted molecules. Explore ledger: `explore_ledger.tsv` (16 rows, label
explore). Result tables: `bleed.tsv`, `recovery.tsv`.

## Results

Wrong-sibling share, truth 0, estimate [95 % CI]. Figure: `analysis/round_2026-12-02_g5explore_allocation/fig_sibling_bleed.png` (opened and inspected).
Within every block, own plus wrong molecules equal the planted count, so the share is wrong molecules per planted
molecule. A negative share means the block's own genome gained more than was planted while the sibling lost twin
background molecules.

EBV-1 blocks -> EBV-2

| arm                                    | 10                  | 100               | 1000                |
|:---------------------------------------|:--------------------|:------------------|:--------------------|
| em-cell                                | 0.05 [-0.00, 0.13]  | 0.16 [0.12, 0.21] | 0.08 [-0.04, 0.17]  |
| em-cell-af                             | -0.81 [-2.28, 0.11] | 0.11 [0.06, 0.16] | -0.01 [-0.09, 0.05] |
| em-cell-af_parsimony                   | -0.87 [-2.44, 0.11] | 0.10 [0.05, 0.15] | -0.02 [-0.09, 0.05] |
| em-global                              | 0.22 [0.03, 0.46]   | 0.13 [0.03, 0.29] | 0.05 [0.02, 0.08]   |
| host-conservative                      | 0.08 [0.00, 0.19]   | 0.19 [0.16, 0.22] | 0.19 [0.18, 0.21]   |
| host-conservative-em-cell-af           | -0.81 [-2.28, 0.11] | 0.11 [0.06, 0.16] | -0.01 [-0.09, 0.05] |
| host-conservative-em-cell-af_parsimony | -0.87 [-2.44, 0.11] | 0.10 [0.05, 0.15] | -0.02 [-0.09, 0.05] |
| unique-weighted                        | 0.07 [0.00, 0.17]   | 0.18 [0.15, 0.22] | 0.16 [0.12, 0.19]   |

EBV-2 blocks -> EBV-1

| arm                                    | 10                 | 100               | 1000              |
|:---------------------------------------|:-------------------|:------------------|:------------------|
| em-cell                                | 0.43 [0.32, 0.57]  | 0.39 [0.30, 0.47] | 0.25 [0.22, 0.28] |
| em-cell-af                             | 0.43 [0.32, 0.57]  | 0.44 [0.33, 0.57] | 0.37 [0.34, 0.40] |
| em-cell-af_parsimony                   | 0.47 [0.33, 0.67]  | 0.44 [0.33, 0.56] | 0.37 [0.34, 0.41] |
| em-global                              | 0.15 [-1.17, 0.75] | 0.57 [0.44, 0.70] | 0.57 [0.54, 0.60] |
| host-conservative                      | 0.38 [0.27, 0.57]  | 0.41 [0.33, 0.48] | 0.36 [0.34, 0.37] |
| host-conservative-em-cell-af           | 0.43 [0.32, 0.57]  | 0.44 [0.33, 0.57] | 0.37 [0.34, 0.40] |
| host-conservative-em-cell-af_parsimony | 0.47 [0.33, 0.67]  | 0.44 [0.33, 0.56] | 0.37 [0.34, 0.41] |
| unique-weighted                        | 0.40 [0.28, 0.57]  | 0.41 [0.32, 0.48] | 0.30 [0.25, 0.33] |


Recovery of planted molecules, truth 1, estimate [95 % CI]. Figure: `analysis/round_2026-12-02_g5explore_allocation/fig_recovery.png` (opened and inspected).

NC_007605.1 (EBV-1)


| arm                                    | 10                | 100               | 1000              |
|:---------------------------------------|:------------------|:------------------|:------------------|
| em-cell                                | 0.95 [0.87, 1.00] | 0.84 [0.79, 0.88] | 0.92 [0.83, 1.04] |
| em-cell-af                             | 1.81 [0.89, 3.28] | 0.89 [0.84, 0.94] | 1.01 [0.95, 1.09] |
| em-cell-af_parsimony                   | 1.87 [0.89, 3.44] | 0.90 [0.85, 0.95] | 1.02 [0.95, 1.09] |
| em-global                              | 0.78 [0.54, 0.97] | 0.87 [0.71, 0.97] | 0.95 [0.92, 0.98] |
| host-conservative                      | 0.92 [0.81, 1.00] | 0.81 [0.78, 0.84] | 0.81 [0.79, 0.82] |
| host-conservative-em-cell-af           | 1.81 [0.89, 3.28] | 0.89 [0.84, 0.94] | 1.01 [0.95, 1.09] |
| host-conservative-em-cell-af_parsimony | 1.87 [0.89, 3.44] | 0.90 [0.85, 0.95] | 1.02 [0.95, 1.09] |
| unique-weighted                        | 0.92 [0.83, 1.00] | 0.82 [0.78, 0.85] | 0.84 [0.81, 0.88] |


NC_009334.1 (EBV-2)


| arm                                    | 10                | 100               | 1000              |
|:---------------------------------------|:------------------|:------------------|:------------------|
| em-cell                                | 0.57 [0.43, 0.68] | 0.61 [0.53, 0.70] | 0.75 [0.72, 0.78] |
| em-cell-af                             | 0.57 [0.43, 0.68] | 0.56 [0.43, 0.67] | 0.63 [0.60, 0.66] |
| em-cell-af_parsimony                   | 0.53 [0.33, 0.67] | 0.56 [0.44, 0.67] | 0.63 [0.59, 0.66] |
| em-global                              | 0.85 [0.25, 2.17] | 0.43 [0.30, 0.56] | 0.43 [0.40, 0.46] |
| host-conservative                      | 0.62 [0.43, 0.73] | 0.59 [0.52, 0.67] | 0.64 [0.63, 0.66] |
| host-conservative-em-cell-af           | 0.57 [0.43, 0.68] | 0.56 [0.43, 0.67] | 0.63 [0.60, 0.66] |
| host-conservative-em-cell-af_parsimony | 0.53 [0.33, 0.67] | 0.56 [0.44, 0.67] | 0.63 [0.59, 0.66] |
| unique-weighted                        | 0.60 [0.43, 0.72] | 0.59 [0.52, 0.68] | 0.70 [0.67, 0.75] |


The other five genomes (AB027020.1, AF157706.1, AF293960.1, NC_001699.1, NC_014407.1) recover at least 0.9956 of the
planted molecules in every arm. Figure: `analysis/round_2026-12-02_g5explore_allocation/fig_recovery_other.png` (opened and inspected).

Observations, this library only:

- EBV-2 to EBV-1 bleed is large in every arm: 0.25 to 0.57 at level 1000, with EBV-2 recovery at 0.43 to 0.75.
- EBV-1 to EBV-2 bleed at level 1000 is about 0 for the em-cell-af family (-0.02 to -0.01), 0.05 for em-global, 0.08 for em-cell
  (interval spans 0), and 0.16 to 0.19 for unique-weighted and host-conservative.
- em-global has the highest EBV-2 to EBV-1 bleed (0.57) and the lowest EBV-2 recovery (0.43) at levels 100 and 1000.
  em-cell has the lowest EBV-2 to EBV-1 bleed (0.25) and the highest EBV-2 recovery (0.75) at level 1000.
- host-conservative-em-cell-af and em-cell-af give identical numbers in every block, as do their parsimony variants. No
  host-viral ambiguous class affects these cells, so the current default equals em-cell-af here.
- Parsimony moves the em-cell-af family by 0.02 or less at levels 100 and 1000; its intervals overlap the cb-umi arm throughout.
- Level 10 blocks have 7 cells and 10 molecules. Intervals are wide (EBV-1 recovery 1.81 [0.89, 3.28] for em-cell-af), and
  twin subtraction adds noise because the per-cell EM reallocates background EBV molecules once planted ones are present.
- No arm is called best.

## Limitations

- Exact planted reads are easier than real drift or sequencing error (error rate 0 in the plant manifest).
- One library, one run, one plant seed; one block per genome x level, so the intervals reflect cells, not replicate libraries.
- EBV-1 and EBV-2 are not a registered sibling pair. Their reads share long identical stretches, so some planted EBV-2 reads
  are ambiguous by construction.
- Twin subtraction assumes the background allocates the same way with and without the plant; the EM arms break that at low levels.
- (b) host-homology false positives: not answerable here (EBV-positive background).
- Explore only. The protocol inventory row is drafted in `analysis/round_2026-12-02_g5explore_allocation/PFR_ROW_DRAFT.md` for the G3 checklist.
