# FIGCHECK-01: plot-first check of three simpleaf and backend notes (2026-12-02)

Scope: result claims in `analysis/round_2026-11-26_cmp_simpleaf.md` (S), `analysis/round_2026-11-26_b1_functional.md` (B) and
`analysis/round_2026-12-01_backend_factorial.md` (F). I opened every figure named below with the image viewer, read the plotted
values (log1p axes converted back by eye) and compared them with the note. Source tables (`per_virus.tsv`, `comparison.tsv`,
`sibling_split.tsv`, `ebv_types.tsv`, `steps.tsv`) were used only to confirm exact numbers. No note was changed and no plot was made.

Verdict summary: 71 claim rows; every claim that has a figure was inspected. 54 match, 8 partly, 0 do not match, 9 have no figure (4 `unsupported: no inspected figure`, 4 `table fallback`, 1 row with both: timing is a table fallback, mapping rates are unsupported). The partial verdicts change no conclusion.

Figure paths are relative to `analysis/`. Abbreviations: S1 = `round_2026-11-26_cmp_simpleaf/SRR12682296`, S2 = `.../SRR20710641`, S3 = `.../GSM5725695`, FA = `round_2026-12-01_backend_factorial`.

## CMP-SIMPLEAF-01 (S)

| Claim | note:line | Figure | Inspected | Matches |
|---|---|---|---|---|
| EBV cells 2137 / 2647 / shared 2130 | S:36 | S1/fig_per_virus.png (title) | yes | yes |
| HHV-6B cells 8710 / 5163 / 4883 | S:38 | S2/fig_per_virus.png (title) | yes | yes |
| KSHV cells 5395 / 5690 / 5353 | S:39 | S3/fig_per_virus.png (title) | yes | yes |
| EBV molecules 645985 / 594328 (log1p 13.38 / 13.30) | S:36 | S1/fig_per_virus.png | yes | yes: bars at about 13.4 and 13.3 |
| EBV-2 molecules 16682 / 111538 | S:37 | S1/fig_per_virus.png | yes | yes: 9.7 vs 11.6 |
| EBV infected cells 2118 / 2248 | S:36 | S1/fig_per_virus.png | yes | yes: bars near 2100 and 2250 |
| EBV-2 infected cells 813 / 786 | S:37, 53 | S1/fig_per_virus.png | yes | yes: simpleaf bar slightly longer |
| HHV-6B molecules 372 / 529 | S:38 | S2/fig_per_virus.png | yes | yes: 5.9 vs 6.3 |
| HHV-6B infected cells 23 / 24 | S:38 | S2/fig_per_virus.png | yes | yes |
| KSHV molecules 57183 / 55186 | S:39 | S3/fig_per_virus.png | yes | yes: 10.95 vs 10.92 |
| KSHV infected cells 2460 / 2483 | S:39 | S3/fig_per_virus.png | yes | yes |
| EBV-1 and EBV-2 infected "both" 2040 / 559; HHV-6B both 18; KSHV both 2430 | S:36-39, 61 | none | no | table fallback: the "both" overlap is a set intersection of cell IDs; no figure plots it. `per_virus.tsv` `infected_both` gives 2040, 559, 18, 2430 and agrees. |
| Per-gene Spearman EBV 0.91 (94 genes) | S:36 | S1/fig_per_gene_Epstein-Barr_virus.png (title) | yes | yes |
| Per-gene Spearman EBV-2 0.92 (77) | S:37 | S1/fig_per_gene_Human_gammaherpesvirus_4_type_2.png (title) | yes | yes |
| Per-gene Spearman HHV-6B 0.84 (77) | S:38 | S2/fig_per_gene_Human_herpesvirus_6b.png (title) | yes | yes |
| Per-gene Spearman KSHV 1.00 (79) | S:39 | S3/fig_per_gene_Human_herpesvirus_8.png (title) | yes | yes |
| KSHV per-gene lies on identity line | S:48 | S3/fig_per_gene_Human_herpesvirus_8.png | yes | yes: 79 points on the line, a few within 0.5 log |
| EBV per-gene on identity line except a few genes where ViralScan is higher | S:49 | S1/fig_per_gene_Epstein-Barr_virus.png | yes | partly: most points track the line and about 6 genes sit well below it (ViralScan higher, up to 4 log units), but 3 to 4 genes sit above it (simpleaf higher, e.g. about 10.8 vs 7.8). The note names only one direction. |
| EBV-2 genes lower in simpleaf for every gene | S:51 | S1/fig_per_gene_Human_gammaherpesvirus_4_type_2.png | yes | partly: the cloud lies below the line, but about 3 points are on or above it (e.g. 6.7 vs 6.3, and one at x=0). "Every gene" is too strong; "nearly every gene" fits. |
| EBV-2 about 6x lower in total, same ranking | S:51 | same figure | yes | yes for ranking (rho 0.92 and a monotone cloud). The 6x is not read from the figure; `per_gene_agreement.json` ratio 0.169 gives 5.9x and agrees. |
| HHV-6B: per-gene agreement good at that depth | S:55 | S2/fig_per_gene_Human_herpesvirus_6b.png | yes | partly: most points follow the line (rho 0.84) but 5 to 6 genes with ViralScan 2 to 4.7 sit 1 to 2 log units below. "Good" is a fair summary, not a tight one. |
| simpleaf counts about 0.63x ViralScan molecules on shared cells (HHV-6B) | S:56 | S2/fig_per_virus.png | yes | yes: 5.9 vs 6.3 log1p is a ratio of about 0.65; `per_gene_agreement.json` gives 0.634. |
| simpleaf extra viruses have at most 9 molecules each and no infected cell (EBV: HPV118, Yaba-like) | S:57 | S1/fig_per_virus.png | yes | yes: bars at about 0.7 (1 molecule); no infected-cell bars |
| Same, HHV-6A and HIV-1 (HHV-6B) | S:57 | S2/fig_per_virus.png | yes | yes: HHV-6A 0.7 (1), HIV-1 1.8 (5); no infected cells |
| Same, Cercopithecine herpesvirus, HHV-1, HPV29, HPV77 (KSHV) | S:57-58 | S3/fig_per_virus.png | yes | yes: Cercopithecine 2.3 (9), others 0.7 to 1.1; no infected cells, no ViralScan bars |
| Jaccard of cell sets 0.54 on HHV-6B | S:60 | S2/fig_per_virus.png (title numbers) | yes | yes: 4883 / (8710 + 5163 - 4883) = 0.543, from the title counts; the figure does not plot the Jaccard. |
| 18 of 24 ViralScan-infected HHV-6B cells also simpleaf-infected | S:61 | none | no | table fallback: cell-ID overlap, not plotted; `per_virus.tsv` `infected_both` = 18, agrees. |
| Run times 12.7 / 4.5 / 13.5 min, 5.2-5.6 GB; mapping rates; ViralScan 36.6 / 19.5 / 62.6 min; kb pseudoalignment rates | S:65-67 | none | no | table fallback: wall-clock and memory are single readings from `simpleaf_time.txt` and `steps.tsv`, not a plotted quantity. Values agree (12:41, 4:31, 13:31; 5.18-5.61 GB; 2193, 1168, 3753 s). Mapping and pseudoalignment rates: `unsupported: no inspected figure` (not in any file I opened). |
| EBV-2 under 1 % from unique molecules: counts_unique 723 of 111930 (0.6 %), parsimony 0.9 %, cr-like 0.7 % | S:85-86 | S1/ebv_types/fig_ebv_types.png | yes | yes: labels 0.6 %, 0.9 %, 0.7 %; `ebv_types.tsv` 723 + 111207 = 111930. |
| Virus-level molecules_unique 1132 vs 448380, about 1:396 | S:86-87 | none | no | `unsupported: no inspected figure` (value is in a report field, not plotted). |
| 31-mer share median 89.5 %, 22 of 82 at least 95 % | S:94-95 | none | no | `unsupported: no inspected figure` |
| EBV-2 fraction: simpleaf parsimony-em and parsimony-gene-em 2.6 % | S:91 | S1/ebv_types/fig_ebv_types.png | yes | yes |
| EBV-2 fraction: ViralScan EM rerun 10.4 % | S:92 | same | yes | yes |
| EBV-2 fraction: sibling_weighted / unique_weighted 14.8 % | S:93 | same | yes | yes (both bars 14.8 %) |
| EBV-2 fraction: ViralScan headline 16.1 % | S:94 | same | yes | yes |
| ViralScan splits ambiguous molecules equally (so EBV-2 inherits about a fifth) | S:98-100 | same | yes | yes: counts_multimap_equal and host_conservative bars show 19.6 %. |
| Allocated ratio about 5:1 (594328 / 111538) | S:104-105 | S1/fig_per_virus.png | yes | yes: 13.3 vs 11.6 log1p is 5.3:1 |
| EBV-2 "detected" with 786 infected called cells (29.7 %) | S:102 | S1/fig_per_virus.png | yes | yes for 786; the 29.7 % is 786 / 2647 and not plotted. |
| em-cell-af: EBV-2 share 16.1 / 10.4 / 4.1 / 2.6 / 0.6 / 0.4 % | S:115-116 | S1/sibling_split_emaf/fig_sibling_split.png | yes | yes: every label matches (headline 16.1, em-cell 10.4, em-cell-af 4.1, simpleaf 2.6, unique 0.6, em-global 0.4). |
| "em-cell-af moves most of the way to simpleaf" | S:116 | same | yes | yes: 16.1 to 4.1 against a 2.6 end point |
| HHV-6B: 0.3 % headline, 0.06 % em-cell and em-cell-af, 0.3 % simpleaf; all keep HHV-6A near zero | S:120-121 | S2/sibling_split_emaf/fig_sibling_split.png | yes | yes: labels 0.3, 0.1 (rounded from 0.06; `sibling_split.tsv` 0.062 %), 0.3. The highest label is 1.1 % (counts_ambiguous_allocated), which the note does not list but is still near zero. |
| Sibling note fires: 773:1 for HHV-6A (3093 vs 4), 396:1 for EBV-2 | S:123-124 | none | no | `unsupported: no inspected figure` (report text, not plotted). |

## B1-FUNC-01 (B)

| Claim | note:line | Figure | Inspected | Matches |
|---|---|---|---|---|
| Coverage maps render for the most-read viral contig of each library | B:21 | B/{SRR12682296,SRR20710641,GSM5725695}/coverage_map.VIRUS_*.png | yes | partly: all three render (NC_007605.1, AF157706.1, NC_009333.1); "most-read" is not visible in a coverage plot. |
| Maps say `annotation_missing` | B:22 | same three | yes | yes: all three titles carry `(annotation_missing)` |
| KSHV map shows two sharp 3'-end peaks | B:22-23 | B/GSM5725695/coverage_map.VIRUS_NC_009333.1.png | yes | partly: two sharp peaks at about 17.5 kb (about 11000) and 118 kb (about 6500) are present. Whether they are 3' ends cannot be read because there is no gene track. |
| Step table: pass/fail and times (36.6, 19.5, 62.6; 88, 37, 45; 47, 49; 104, 204, 156 min) | B:9-19 | none | no | table fallback: exit codes and durations are logged facts in `steps.tsv`, not plotted quantities. All times agree with `steps.tsv`. |
| discover top candidates (EBV 2518 cells, KSHV 3057, HHV-6B 50 below Proteus phage 2336) | B:25-28 | none | no | table fallback: ranked list in `discover_candidates_top5.tsv`; all counts agree. |
| Proteus phage is likely a Kraken2 database artefact | B:27-28 | none | no | `unsupported: no inspected figure` (the note already says so) |

## CMP-STAR2P-01 (F)

| Claim | note:line | Figure | Inspected | Matches |
|---|---|---|---|---|
| First STAR index: EBV-2 share 80.0 % | F:32 | FA/SRR12682296_fig_sibling_split.png | yes | yes: A3 and A4 80.0 %, A5 80.2 % |
| First STAR index: no HHV-6B molecule | F:32-33 | FA/SRR20710641_fig_per_virus.png, FA/SRR20710641_fig_sibling_split.png | yes | yes: A3, A4, A5 have no bar in either figure |
| Exon-fixed: HHV-6B 289 molecules in 22 cells | F:33-34 | FA/SRR20710641_fig_per_virus.png | yes | yes: A3x about 5.67 log1p (289) and 22 cells |
| Exon-fixed: EBV-2 share 0.3 % | F:34 | FA/SRR12682296_fig_sibling_split.png | yes | yes: A3x 0.3 % |
| STAR Unique 62,908 EBV molecules vs 677,850 for A1 | F:38 | FA/SRR12682296_fig_per_virus.png | yes | yes: A3x about 11.05 and A1 about 13.4 log1p |
| A3em 739,420 EBV molecules in 2,309 cells (A1 2,253) | F:38-39 | FA/SRR12682296_fig_per_virus.png | yes | yes: A3em about 13.5 and A1 about 13.4; cells 2309 vs 2253 |
| KSHV: EM 59,520 vs A1 55,789 | F:39-40 | FA/GSM5725695_fig_per_virus.png | yes | yes: 10.99 vs 10.93 |
| KSHV per-gene Spearman 0.97 (EM) and 0.37 (Unique) | F:40 | FA/GSM5725695_fig_per_gene_Human_herpesvirus_8.png | yes | yes: A3em rho 0.97, A3x/A4x/A5x 0.37. The note cites `*_fig_per_virus.png`, which does not show Spearman; the per-gene figure does. |
| HHV-6B: EM 1,224 in 26 cells vs 545 in 24 | F:40-41 | FA/SRR20710641_fig_per_virus.png | yes | yes: A3em 7.1 log1p, 26 cells; A1 6.3, 24 cells |
| HHV-6B EM per-gene Spearman -0.02 | F:41 | FA/SRR20710641_fig_per_gene_Human_herpesvirus_6b.png | yes | yes: A3em rho=-0.02, points scatter with several far off the line. Same citation slip as above. |
| "Most of the gap comes from `--soloMultiMappers Unique`" | F:37 | FA/*_fig_per_virus.png | yes | yes for EBV and KSHV (A3em near A1); for HHV-6B EM overshoots A1 by 2.2x, as the note says. |
| EBV-2 share: Unique-only 0.2-0.3 %, STAR EM 1.9 % | F:44-45 | FA/SRR12682296_fig_sibling_split.png | yes | yes: A3x 0.3, A4x 0.3, A5x 0.2, A3em 1.9 |
| EBV-2 share: kb hybrid 4.2 % (4.0 % with host filter), host-conservative 16.0 %, ViralScan 2.2.0 16.5 % | F:45-46 | same | yes | yes: A1 4.2, A2 4.0, A1_hostcons 16.0, A6 16.5 (the A6 label is half hidden by the legend; value from `comparison.tsv` 0.1648) |
| STAR EM and kb em-cell-af both land at 2-4 %, equal-split at 16 % | F:46-47 | same | yes | yes |
| 2.2.0 EBV: 1,157,973 molecules in 2,387 cells (A1 677,850 in 2,253) | F:51-52 | FA/SRR12682296_fig_per_virus.png | yes | yes: A6 about 13.96 log1p, 2387 cells; A1 2253 |
| 2.2.0 HHV-6B: 1,791 in 34 cells (A1 545 in 24) | F:52 | FA/SRR20710641_fig_per_virus.png | yes | yes: A6 7.49 log1p, 34 cells |
| 2.2.0 KSHV: 83,808 in 2,747 cells (A1 55,789 in 2,483), per-gene Spearman 0.98 | F:52-54 | FA/GSM5725695_fig_per_virus.png, FA/GSM5725695_fig_per_gene_Human_herpesvirus_8.png | yes | yes: A6 11.34 log1p, 2747 cells; A6 rho 0.98 |
| 2.2.0 reports HIV-1 in 104 infected cells, no other arm does | F:55-56 | FA/SRR20710641_fig_per_virus.png | yes | yes: A6 bar at 104 in the right panel, no HIV-1 bar for any other arm |
| Low-level calls appear only in the kb arms and STAR EM | F:59-60 | FA/*_fig_per_virus.png | yes | partly: A6 (ViralScan 2.2.0, also kb-based) shows Cercopithecine, HPV and HIV-1 too, and the note's list of arms leaves A6 out. HIV-1 in A3em is 4 molecules, as stated. |
| None reaches an infected cell in a kb arm | F:61-62 | FA/*_fig_per_virus.png | yes | partly: true for A1 and A2. A6 has HIV-1 in 104 cells (the note says so two paragraphs up), and A3em has 1 infected cell for Cercopithecine in KSHV (STAR, not kb). The wording should say "A1 and A2". |
| Host filter: A2 5 % more EBV molecules than A1; same HHV-6B count | F:64-65 | FA/SRR12682296_fig_per_virus.png, FA/SRR20710641_fig_per_virus.png | yes | yes: A2 13.48 vs A1 13.43 (ratio 1.053); HHV-6B bars equal |
| STAR A4x equals A3x on all three libraries | F:65-66 | FA/*_fig_per_virus.png, FA/*_fig_per_gene_*.png | yes | yes: identical bars, identical rho (0.25, 0.16, 0.37) |
| Two-pass: A5x differs from A3x by at most 1.6 % of EBV molecules and 6 cells | F:68-69 | FA/SRR12682296_fig_per_virus.png | yes | partly: bars are indistinguishable at log scale, so the figure cannot show 1.6 % or 6 cells. `comparison.tsv` gives 63,936 vs 62,908 (1.6 %) and 973 vs 967 cells (6). HHV-6B and KSHV almost identical: yes in their figures. |

## Notes for the owner

- Mismatches that change a conclusion: none. The eight "partly" rows are wording (a direction left out, "every gene", "none in a kb arm") or a number the plot cannot resolve.
- Citation slips in F: the Spearman values in F:40-41 sit in the per-gene figures, not in `*_fig_per_virus.png`.
- Legend boxes in the three `fig_per_virus.png` files and in two `fig_sibling_split.png` files cover the A6 or A3em bars. The numbers were read from `comparison.tsv` in those cases.
