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
