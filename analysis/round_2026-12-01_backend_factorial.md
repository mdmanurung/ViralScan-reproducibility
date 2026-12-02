# CMP-STAR2P-01: viral quantification across kb and STARsolo arms (explore)

Status: explore only, descriptive. No arm is called right, and no default changes from this note.
A6 (ViralScan 2.2.0) is included for all three libraries.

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
| A3em | STARsolo GeneFull, `--soloMultiMappers Unique EM`, two-pass | no | exon-fixed index; reads `UniqueAndMult-EM.mtx`; UMI collapsing stays 1MM_All (STAR has no parsimony step) |
| A6 | ViralScan 2.2.0 | no | counts = `counts_original` + `counts_corrected` layers (comparer's earlier choice) |

Libraries: EBV SRR12682296 (10xv2, forward), HHV-6B SRR20710641 (10xv2, reverse), KSHV GSM5725695 (forward).
All counts are on the cells A1 called. Script: `scripts/backend_factorial/compare.py`. Outputs: the
`comparison.tsv` and figures under `analysis/round_2026-12-01_backend_factorial/`, prefixed by library.

## Results

**The first STAR index made the STAR arms wrong, and the exon fix repairs them.** On the first index,
STAR gave EBV-2 an 80.0 % share of EBV molecules and found no HHV-6B molecule. On the exon-fixed
index, HHV-6B has 289 molecules in 22 cells and the EBV-2 share falls to 0.3 %
(`SRR12682296_fig_sibling_split.png`, `SRR20710641_fig_per_virus.png`). Every claim built on A3-A5
must use the exon-fixed arms instead (repro STAR-CDS-AUDIT-01, PR #44).

**Most of the STAR-versus-kb molecule gap comes from `--soloMultiMappers Unique`.** STAR Unique counts
62,908 EBV molecules against 677,850 for A1. STAR with EM (A3em) counts 739,420 EBV molecules in 2,309
infected cells (A1: 2,253). For KSHV, EM gives 59,520 molecules against 55,789 for A1, with a per-gene
Spearman of 0.97 against A1 (Unique: 0.37). For HHV-6B, EM gives 1,224 molecules in 26 cells against 545
in 24 for A1, and the per-gene Spearman is -0.02 (`*_fig_per_virus.png`, `*_comparison.tsv`).
HHV-6B has few cells and molecules, so one library does not tell whether EM or kb is closer to the truth.

**The EBV-2 share differs by how multimapping molecules are allocated.** Unique-only STAR gives
0.2-0.3 %, STAR EM 1.9 %, kb hybrid default 4.2 % (4.0 % with the host filter), kb host-conservative
16.0 % and ViralScan 2.2.0 16.5 % (`SRR12682296_fig_sibling_split.png`). Two allocation methods that
share no code, STAR EM and kb em-cell-af, land at 2-4 %, and the equal-split methods land at 16 %.
The truth for this library is unknown. The planted-EBV explore run (repro PR #46) shows every method
moves EBV-2 molecules onto EBV-1, so a low share here is not evidence of accuracy.

**ViralScan 2.2.0 counts more molecules and more cells than the current kb arms.** EBV: 1,157,973
molecules in 2,387 cells (A1: 677,850 in 2,253). HHV-6B: 1,791 molecules in 34 cells (A1: 545 in 24).
KSHV: 83,808 molecules in 2,747 cells (A1: 55,789 in 2,483), with a per-gene Spearman of 0.98 against A1
(`GSM5725695_fig_per_virus.png`).
On the HHV-6B library, 2.2.0 also reports HIV-1 in 104 infected cells, which no other arm reports
(`SRR20710641_fig_per_virus.png`). This note does not say whether those calls are real; the 2.2.0
arm has no host-virus ambiguity handling that the current runs apply.

**Low-level calls appear in the kb arms, STAR EM and ViralScan 2.2.0.** HIV-1 (HHV-6B library), Cercopithecine
herpesvirus (EBV and KSHV) and HPV 77/118 have a few molecules in A1/A2 and, for Cercopithecine
herpesvirus in KSHV, in A3em. None of them reaches an infected cell in A1 or A2 (A6 reports HIV-1 in 104 cells on the HHV-6B library, see above)
(`*_fig_per_virus.png`). They are candidates for cross-mapping. This note does not test that.

**The host filter changes little.** In kb, A2 has 5 % more EBV molecules than A1 and the same HHV-6B
count. In STAR, A4x equals A3x on all three libraries. STAR maps to a combined host+virus index, so a
read the filter removes would not map uniquely to a viral gene anyway.

**Two-pass mapping changes little.** A5x (one-pass) differs from A3x (two-pass) by at most
1.6 % of EBV molecules and 6 cells, with HHV-6B and KSHV almost identical.

## Limits

- One library per virus, one run each, no truth. Descriptive only.
- STAR Uniform, Rescue and PropUnique multimapper modes were not run; EM was added on request (A3em, two-pass, raw reads only).
- The A6 count layer (`counts_original` + `counts_corrected`) is the comparer's earlier choice and has not been checked against 2.2.0 documentation.
- These runs are development exposure on context-only libraries and must be inventoried before G3
  is signed (PFR row with DEV-047, see repro PR #45).

Wording corrected 2026-12-02 after the figure check (`analysis/round_2026-12-02_figure_check.md`): the log-scale bars cannot resolve the 1.6 % and 6-cell two-pass differences; read them from `comparison.tsv`.
