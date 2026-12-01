# CMP-STAR2P-01: viral quantification across kb and STARsolo arms (explore)

Status: explore only, descriptive. No arm is called right, and no default changes from this note.
Arm A6 (ViralScan 2.2.0) was still running on 2026-12-01; it shows as `missing` and gets its own addendum.

## Question

Does the viral count of a library change with the quantification backend (kb-python against STARsolo
GeneFull), with a host-read filter, or with STAR two-pass mapping? The user asked for this comparison
on 2026-12-01 (grill answers Q1a-Q5a: explore only, STAR-GATE-01 stands, `--soloMultiMappers Unique`,
A1 called cells, descriptive).

## Arms and data

| Arm | Backend | Host filter | Notes |
|---|---|---|---|
| A1 | kb, hybrid default `host-conservative-em-cell-af` | no | headline |
| A1_hostcons | kb, `host-conservative` | no | the run's own X |
| A2 | kb, hybrid default | yes | |
| A3 / A4 / A5 | STARsolo GeneFull, Unique | no / yes / no | two-pass / two-pass / one-pass; first index, which dropped CDS-only viral genes |
| A3x / A4x / A5x | the same | the same | exon-fixed index (package PR #277) |
| A6 | ViralScan 2.2.0 | no | pending |

Libraries: EBV SRR12682296 (10xv2, forward), HHV-6B SRR20710641 (10xv2, reverse), KSHV GSM5725695 (forward).
All counts are on the cells A1 called. Script: `scripts/backend_factorial/compare.py`. Outputs: the
`comparison.tsv` and figures under `analysis/round_2026-12-01_backend_factorial/`, prefixed by library.

## Results

**The first STAR index made the STAR arms wrong, and the exon fix repairs them.** On the first index,
STAR gave EBV-2 an 80.0 % share of EBV molecules and found no HHV-6B molecule. On the exon-fixed
index, the EBV-2 share is 0.3 % and HHV-6B has 289 molecules in 22 cells
(`SRR12682296_fig_sibling_split.png`, `SRR20710641_fig_per_virus.png`). Every claim built on A3-A5 must
use A3x-A5x instead (repro STAR-CDS-AUDIT-01, PR #44).

**STAR Unique counts fewer viral molecules than kb.** On the exon-fixed index, STAR counts 62,908 EBV
molecules against 677,850 for A1, 289 HHV-6B molecules against 545, and 24,570 KSHV molecules against
55,789 (`*_fig_per_virus.png`). Infected cells (>= 2 molecules) are closer: EBV 967 against 2,253,
HHV-6B 22 against 24, KSHV 2,103 against 2,483. `--soloMultiMappers Unique` drops every read that maps
to more than one gene, so reads shared between EBV-1 and EBV-2 or between overlapping viral genes are
lost. kb keeps them and allocates them. The two backends therefore measure different things, and the
gap is no evidence that either is wrong. The per-gene Spearman of A3x against A1 is 0.25 (EBV),
0.16 (HHV-6B) and 0.37 (KSHV).

**The EBV-2 share depends on how multimapping molecules are allocated.** Unique-only STAR gives
EBV-2 0.2-0.3 %. That matches the 396:1 unique-molecule ratio seen earlier. kb gives 4.2 % (hybrid
default), 4.0 % with the host filter and 16.0 % under `host-conservative`
(`SRR12682296_fig_sibling_split.png`). The truth for this library is unknown. The planted-EBV
explore run of 2026-12-02 (PR #46) shows the opposite error on planted reads: every method moves
EBV-2 molecules onto EBV-1. These two results do not settle the true EBV-2 content of SRR12682296.

**Low-level calls appear only in the kb arms.** HIV-1 (HHV-6B library), Cercopithecine herpesvirus
(EBV and KSHV libraries) and HPV 77/118 have a few molecules in A1/A2 and none in any STAR arm,
and none of them reaches an infected cell (`*_fig_per_virus.png`). They are candidates for
cross-mapping. This note does not test that.

**The host filter changes little.** In kb, A2 has 5 % more EBV molecules than A1 and the same
HHV-6B count. In STAR, A4x equals A3x on all three libraries. STAR maps to a combined host+virus
index, so a read the filter removes would not map uniquely to a viral gene anyway.

**Two-pass mapping changes nothing measurable.** A5x (one-pass) differs from A3x (two-pass) by at
most 1,028 EBV molecules (1.6 %) and 6 cells, with HHV-6B and KSHV almost identical.

## Limits

- One library per virus, one run each, no truth. Descriptive only.
- STAR used `--soloMultiMappers Unique` (approved); EM or Uniform multimapper modes were not run.
- A6 (2.2.0) is missing until its jobs finish.
- These runs are development exposure on context-only libraries and must be inventoried before G3
  is signed (PFR row with DEV-047, see repro PR #45).
