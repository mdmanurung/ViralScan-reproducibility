# CMP-SIMPLEAF-01: simpleaf (alevin-fry) against ViralScan 3.0.0b1 on three herpesvirus libraries

simpleaf finds the same viruses and nearly the same infected cells as ViralScan on all three libraries.
Its one systematic difference is the EBV type 1 / type 2 split. It adds no virus that ViralScan misses.
This round gives no reason to add a `--quantifier` backend for 3.0; kb stays the default.

## Setup

ViralScan: package `3728a96` (3.0.0b1), `run --kb-params auto` on the cat42d index with `--gtf viral_panel.gtf`,
package defaults otherwise (`data/runs/round_2026-11-26_b1_functional_r2/<ID>/run`, driver `scripts/functional_check_b1.sh`).

simpleaf 0.31.0, alevin-fry 0.19.0, piscem 0.25.0 (`scripts/cmp_simpleaf/`). User choices (2026-11-26):

- index `--ref-type spliced+intronic` on the Ensembl 116 GRCh38 primary assembly and Ensembl 116 GTF, the cat42d host release;
- `--resolution parsimony-em`;
- cell list `--knee`.

Everything else is the simpleaf default (k 31, m 19, rlen 91). The viral targets are the 6175 cat42d viral cDNA records from
`cdna.fa` (the kb index input), added verbatim with `--spliced`. Both tools therefore count the same viral sequences;
differences come from mapping, cell calling and UMI resolution. One index difference stays: the kb index carries the cat42d
`dlist.fa` mask, and simpleaf has no equivalent. Chemistry per library is the simpleaf registry name for ViralScan's
`check chemistry` call (10xv2, 10xv2-5p, 10xv3). Input hashes: `round_2026-11-26_cmp_simpleaf/index_inputs.sha256`.

`scripts/cmp_simpleaf/compare.py` compares:

- the cell sets (simpleaf knee cells against ViralScan called cells);
- per virus: molecules and infected cells (at least the run's `infected_min_molecules`, 2.0, in the tool's own cell set);
- per viral gene: molecules on the shared cells, simpleaf S+U+A against ViralScan's multimap-allocated counts
  (`adata_multimap.h5ad` X, host-conservative). Raw kb gene counts are kept as a column but not plotted: they drop UMIs
  shared by overlapping viral genes.

## Results

| Library | Cells simpleaf / ViralScan / shared | Main virus | Molecules simpleaf / ViralScan | Infected cells simpleaf / ViralScan / both | Per-gene Spearman (genes) |
|---|---|---|---|---|---|
| EBV SRR12682296 (10xv2) | 2137 / 2647 / 2130 | Epstein-Barr virus | 645985 / 594328 | 2118 / 2248 / 2040 | 0.91 (94) |
| | | Human gammaherpesvirus 4 type 2 | 16682 / 111538 | 813 / 786 / 559 | 0.92 (77) |
| HHV-6B SRR20710641 (10xv2-5p) | 8710 / 5163 / 4883 | Human herpesvirus 6b | 372 / 529 | 23 / 24 / 18 | 0.84 (77) |
| KSHV GSM5725695 (10xv3) | 5395 / 5690 / 5353 | Human herpesvirus 8 | 57183 / 55186 | 2460 / 2483 / 2430 | 1.00 (79) |

Figures, per library under `round_2026-11-26_cmp_simpleaf/<ID>/`:

- `fig_per_virus.png`: molecules and infected cells per virus, both tools.
- `fig_per_gene_<virus>.png`: per-gene molecules on shared cells, log1p, with the identity line.

What the figures show:

- KSHV per-gene molecules lie on the identity line (`GSM5725695/fig_per_gene_Human_herpesvirus_8.png`).
- EBV per-gene molecules lie on the identity line except for a few genes where ViralScan is higher
  (`SRR12682296/fig_per_gene_Epstein-Barr_virus.png`).
- EBV type 2 genes are lower in simpleaf for every gene, by about 6x in total, with the same ranking
  (`SRR12682296/fig_per_gene_Human_gammaherpesvirus_4_type_2.png`). Infected-cell counts still agree (813 / 786;
  `SRR12682296/fig_per_virus.png`). The two tools allocate molecules compatible with both EBV strains differently:
  EM in simpleaf, host-conservative allocation in ViralScan. Which split is right is not measured here.
- HHV-6B has few molecules. Per-gene agreement is good at that depth (`SRR20710641/fig_per_gene_Human_herpesvirus_6b.png`);
  simpleaf counts about 0.63x ViralScan's molecules on the shared cells.
- simpleaf's extra viruses have at most 9 molecules each and no infected cell: HPV118 and Yaba-like disease virus (EBV); HHV-6A and
  HIV-1 (HHV-6B, `SRR20710641/fig_per_virus.png`); Cercopithecine herpesvirus, HHV-1, HPV29, HPV77 (KSHV).

The cell sets differ most on HHV-6B (Jaccard 0.54): the knee keeps 8710 barcodes against ViralScan's 5163 called cells.
That is a cell-calling difference, not a viral one; 18 of the 24 ViralScan-infected cells are also simpleaf-infected.

## Cost

simpleaf mapping and quantification took 12.7 min (EBV), 4.5 min (HHV-6B) and 13.5 min (KSHV) on 16 threads, with 5.2-5.6 GB peak
memory (`<ID>/simpleaf_time.txt`); mapping rates 90.2 %, 51.8 % and 82.1 %. ViralScan `run` took 36.6, 19.5 and 62.6 min on
8 threads (kb pseudoaligned 70.7 %, 45.6 % and 51.5 %). The ViralScan time covers the whole pipeline (detection, multimap,
sensitivity, report), not counting alone, and used half the threads, so the times are not like for like.

## Decision for the user

A `--quantifier simpleaf` backend would mainly buy speed and intron-aware host counts. It would not add detections on these
libraries. The EBV strain split is the one open question; it concerns ViralScan's sibling allocation (try `rerun multimap
--multimap-method em` against the EBV-2 numbers), not the quantifier. Scoping a backend is the user's call.

## Follow-up: how the tools split EBV-1 and EBV-2 (user request 2026-11-26)

Figure: `round_2026-11-26_cmp_simpleaf/SRR12682296/ebv_types/fig_ebv_types.png`; table `ebv_types.tsv` (script
`scripts/cmp_simpleaf/ebv_types.py`). Totals are over the 2130 cells both tools call. The simpleaf arms re-quantify the same
mapping (`simpleaf quant --map-dir`), so only the UMI resolution changes.

The two references are near copies. The median EBV-2 transcript shares 89.5 % of its 31-mers with EBV-1, and 22 of 82 share at
least 95 %. Most molecules on EBV genes are therefore compatible with both strains.

Molecules unique to one gene put EBV-2 at under 1 %: ViralScan `counts_unique` 723 of 111930 (0.6 %), simpleaf `parsimony` 0.9 %
and `cr-like` 0.7 % (both drop multi-gene UMIs). At virus level ViralScan's `molecules_unique` is 1132 for EBV-2 against 448380
for EBV-1, about 1:396.

The methods differ only in how they hand out the ambiguous molecules:

| Method | EBV-2 fraction |
|---|---|
| simpleaf `parsimony-em` / `parsimony-gene-em` | 2.6 % |
| ViralScan EM rerun (`rerun multimap --multimap-method em`) | 10.4 % |
| ViralScan `sibling_weighted` / `unique_weighted` layers | 14.8 % |
| ViralScan headline (host-conservative; ambiguous viral molecules split equally) | 16.1 % |

simpleaf's EM follows the unique evidence, so the ambiguous molecules go almost all to EBV-1. ViralScan's default splits a
molecule compatible with both strains equally between them, whatever the unique evidence says, so EBV-2 inherits about a fifth
of the shared signal.

Consequence in the ViralScan report: EBV-2 is `detected` with 786 infected called cells (29.7 %), and `sibling_crossmap_note`
is empty. `check_sibling_crossmapping` (detection.py) flags the weaker sibling only when the dominant:weaker ratio is at least
`SIBLING_CROSSMAP_RATIO_THRESHOLD` = 50, and it computes that ratio on the allocated totals (594328 / 111538, about 5:1). The
allocation it is meant to doubt hides the 396:1 unique-molecule ratio.

Whether this library holds any EBV-2 is not settled here: 723 unique-gene molecules could be low-level EBV-2 or EBV-1 strain
variants hitting EBV-2-specific k-mers. Either way the EBV-2 call rests on molecules split by rule, not on evidence for EBV-2.

## em-cell-af and the unique-molecule sibling note (package a57a432, 2026-11-27)

`rerun multimap --multimap-method em-cell-af` (PLAN EM-CELL-AF-01, PR #262) on the same three runs. Figure:
`round_2026-11-26_cmp_simpleaf/SRR12682296/sibling_split_emaf/fig_sibling_split.png` (inspected); tables `sibling_split.tsv`.

EBV-2 share of EBV molecules on the 2130 shared cells: host-conservative 16.1 %, em-cell 10.4 %, em-cell-af 4.1 %,
simpleaf parsimony-em 2.6 %, unique-only 0.6 %, em-global 0.4 %. em-cell-af moves most of the way to simpleaf without
matching it. Known remaining differences: ViralScan resolves molecules by CB-UMI over kb classes while alevin-fry uses its
UMI graph on piscem mappings; the simpleaf index adds intronic sequence; float precision.

HHV-6B library (SRR20710641, `SRR20710641/sibling_split_emaf/`): HHV-6A gets 0.3 % (headline), 0.06 % (em-cell and
em-cell-af) and 0.3 % (simpleaf) of HHV-6 molecules; all methods keep HHV-6A near zero.

The sibling note now fires on unique molecules (PR #263): EBV-2 "396:1 ratio of unique molecules vs Epstein-Barr virus
(448380 vs 1132)"; HHV-6A "773:1 ... vs Human herpesvirus 6b (3093 vs 4)". KSHV has no sibling in the panel, so no note.
Whether em-cell-af becomes a default is decided at G5 (DEV-042 draft, repro PR #41).
