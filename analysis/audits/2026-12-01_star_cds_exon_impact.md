# STAR CDS-only exon gap: impact on recorded claims (STAR-CDS-AUDIT-01)

Date: 2026-12-01. Package cause: PLAN `STAR-CDS-EXON-01` (package PR #277).

table fallback: this audit sorts recorded text claims by reading them and by tallying GTF features and STAR `geneInfo.tab`
line counts. It plots nothing, and making a plot needs a grill plan. Conclusions below cite the tallies and the files read,
not figures.

## Answer

Of 22 recorded claim rows, 8 are affected, 12 are not affected and 2 are unclear. Every affected row is a STARsolo `GeneFull`
or `star_molecules` number for EBV, HSV-1 or the Serratus anellovirus panel. The 12 unaffected rows use alignment records,
host-only indexes, or planned runs with no result yet. No detection call changed, because STAR stays labels only
(STAR-GATE-01).

## How the gap was measured

STAR builds genes from `exon` lines only. A gene with `gene` and `CDS` rows but no `exon` row is absent from `geneInfo.tab`.

| Reference | Built | Viral genes in GTF | CDS-only | Evidence |
|---|---|---|---|---|
| `cat42d_hostvirus_2.7.11b` (old star-index) | 2026-12-01 16:02 | 6,115 gene ids on 2,343 contigs | 2,462 gene ids on 164 contigs (145 contigs fully CDS-only) | GTF tally |
| `cat42d_hostvirus_2.7.11b_exonfix` | 2026-12-01 18:23 | same | 1 | GTF tally; `geneInfo.tab` lines 42,260 (old) vs 44,721 (exonfix) = 2,461 genes added |
| `references/starsolo/.../viral_genome.gtf` (June reference-strategy STARsolo, also the covid combined index) | 2026-06-27 | 4,650 | 2,354 | GTF tally; 2,296 with exons matches the 2,292 recorded in the covid finding |
| `starsolo_p22_6/GRCh38_EBV_combined.gtf` (P22.6 and P22.10 EBV STARsolo) | 2026-06-24 | 96 EBV genes | 79 | GTF tally; STAR `geneInfo.tab` holds 16 `EPSTEIN_*` genes |

The 2,461 figure comes from STAR's own gene table. My GTF tallies give 2,458 to 2,462 depending on how rows without a `CDS`
are counted. The exonfix index in `data/` held temporary `SA_*` files and no `Genome` or `SA` file when read, so it looked
unfinished. I did not check its manifest.

Viruses named in this audit (CDS-only genes / genes, old cat42d GTF): EBV-1 `NC_007605.1` 80/96, HHV-6B `AF157706.1` 97/97,
HHV-6A `NC_001664.4` 88/88, HHV-7 `NC_001716.2` 86/86, KSHV `NC_009333.1` 78/98, HSV-1 `NC_001806.2` 61/79,
HSV-2 `NC_001798.2` 77/79, VZV `NC_001348.1` 72/73, HCMV `NC_006273.2` 152/187, SARS Tor2 `NC_004718.3` 13/13.
EBV-2 `NC_009334.1` has exons for all 82 genes. That asymmetry explains STARsolo placing EBV-2 at 80 % of EBV molecules
on SRR12682296 against 4 % for kb.

The June references list HHV-6B as `HUM_HERP6B_*` pseudocontigs with exon rows, so the June HHV-6B rows are not affected.
The Oct 2026 `star_hostvirus` index (`viralscan_work/star_confirm_accept_2026-10/index`) is not readable from this checkout.
Its gap is inferred from the package code path (`write_reference` passed the viral GTF through), its 2,343 `VIRUS|` contigs
(same count as the cat42d manifest) and the EBV figures in STAR-ACCEPT-01. Treat it as inferred.

## Claim table

Verdicts: affected = gene-level count on a CDS-only reference for the virus concerned; not affected = alignment-level,
exon-annotated, or host-only; unclear = reference not recorded or not readable.

| # | Claim and location | Virus | Count type | Verdict | Evidence |
|---|---|---|---|---|---|
| 1 | STAR-ACCEPT-01 molecules: EBV 941,111, EBV-2 724,380 (`PLAN.md`, archive copy) | EBV-1, EBV-2 | `star_molecules` (Solo CB+UB) | affected | EBV-1 80/96 CDS-only, EBV-2 fully exon-annotated; EBV-2 molecules exceed its 502,137 primary reads |
| 2 | `star_*` label columns in any `viral_summary.tsv` from `--star-confirm` on the old index (spike-grid bundles, Track A, untracked under `data/`) | all 164 CDS-only viruses | `star_molecules` only | affected, values not tracked here | `star_reads_primary` and `star_reads_any` are BAM counts and stay valid |
| 3 | P22.6 EBV STARsolo: 76.48 % cells with 1 or more UMI, 9.80 % with 10 or more, 16 genes, EBNA genes 0 UMI (`BENCHMARK_COMPARISON.md`) | EBV | GeneFull | affected | `geneInfo.tab` has 16 `EPSTEIN_*` genes of 96. The text blames splicing; the cause is missing exon rows |
| 4 | P22.10 matched barcodes: STAR 47,670 vs ViralScan 86,489 EBV UMI, ratio 0.5512, Spearman 0.4525, tier_star rows (`results/matched_barcode_comparison.tsv`) | EBV | GeneFull | affected | same genome as claim 3 (`Log.out` genomeDir `starsolo_p22_6/genome_GRCh38_EBV`) |
| 5 | Reference-strategy 2x2 STARsolo rows for EBV (45,896 / 45,939 anchor UMI) and HSV-1 (19) (`harmonized_2x2_unique.tsv`, `numbers.json`, `.living/findings/reference_strategy_2x2.md`, `results/reference_strategy_benchmark.tsv`) | EBV, HSV-1 | GeneFull | affected, already flagged as confounded (F-006) | EBV 79/94 and HSV-1 61/79 CDS-only in the June reference |
| 6 | "ViralScan 18x / 3.7x STARsolo" headline (`REFERENCE_STRATEGY_BENCHMARK.md`) | EBV, HHV-6B | GeneFull | affected for EBV; already marked DO NOT CITE | banner at top of file |
| 7 | Covid x213 STARsolo combined cross-check: 0 viral UMI (job 25140486) (`.living/findings/covid-viralscan-no-sars2-anellovirus-dominant.md`, review F14) | anelloviruses | GeneFull | affected, already explained as a GTF artifact | 2,354 of 4,650 genes CDS-only |
| 8 | "SARS-CoV-2 = 0 confirmed in both kb and STARsolo" (same finding, ~line 153) | SARS-CoV-2 | GeneFull | unclear, STARsolo half uninformative | the Serratus GTF has no `NC_045512`; its SARS contig `NC_004718.3` is 13/13 CDS-only. Reference of job 25140486 not recorded. The kb half stands |
| 9 | Same finding: "EBV counted fine in P22.6 because its GTF has exons" | EBV | GeneFull | affected, statement is wrong | only 16 of 96 EBV genes have exons |
| 10 | DISC-13 route (i) `build_star_evidence` molecules (distinct CB+UB from `viral.bam`) (`PLAN.md`) | CDS-only viruses | UB-tag molecules | unclear: code only, no recorded run | UB is `-` for reads in genes STAR does not know |
| 11 | WP3 note "93.6 % of gene IDs have no `exon` record, which STARsolo comparators cannot count" (`PLAN.md`) | panel | GTF structure | not a result; consistent with this audit | earlier identification of the same mechanism |
| 12 | SPIKE-01 smoke, SPIKE-VERDICT, F-028: STAR threshold at 3 or fewer spiked UMIs; 0 to 8 non-spike STAR reads in nulls (`results_2026-10-23/`, `.living/findings/spikein-flank-index-retired.md`) | HHV-6B (`AF157706.1`, CDS-only), EBV | any alignment on a truth contig (`score_condition.py` `STAR_MIN = 1`, `star_n_source_contig_any`) | not affected | no UB, GeneFull or `Solo.out` read in `score.py`, `score_condition.py`, `grid.py`. Second-order caveat below |
| 13 | STAR-GATE-01 (labels only) | all | read level (claim 12) | not affected | rests on claim 12 and on host competition being unmeasured |
| 14 | STAR-ACCEPT-01 read counts: EBV 1,170,981 and EBV-2 502,137 primary reads, 1,204,497 on both, 2,343/2,343 contigs with equal record counts, R01_SOC4 zero-viral path, exit-139 fallback | EBV | BAM records | not affected | alignment-level |
| 15 | DISC-12-HH host-loss and raw realignment (1,673,118 EBV reads, none off EBV contigs) | EBV, HHV-6B | BAM records | not affected | alignment-level |
| 16 | Track A flank audits (HHV-6B 28,246,464 reads, 8.9 % in 3' flank; EBV 1,170,981 / 502,137 reads), coverage maps, F-027 | HHV-6B, EBV | BAM records, own audit GTF | not affected | read positions only |
| 17 | Track A anellovirus STAR search: 0 molecules in 13 HHV-6B and 3 EBV libraries; v3 plant gates 94 to 98 % STAR recovery (`REPORT_2026-10-19.md`) and ANDET-09e (1067 of 1110 planted molecules) | anelloviruses | Solo molecules on the `anello_star` index | not affected | positive controls recover about 95 % of planted molecules, so that index counts. Its GTF is built by the package `build_bundled_panel_ref.py`, which I did not read |
| 18 | Host filter and host cell calling: covid STAR host filter removes 95 %; twostep arms; DSR-15, Q153, DEF-05 emptyDrops on host `GeneFull`; `hsv1_SRR8315713.md` | host | host-only index | not affected | host GTF has exons |
| 19 | Covid read-origin: 0 viral-primary reads in 4,500,299 primary alignments (F-005, CAT-30 retraction) | anelloviruses | BAM records | not affected | alignment-level |
| 20 | HHV-6B 1.9x unique UMI vs STARsolo (988 vs 519, anchor 3,517; manuscript row; `.living/decisions.md` 2026-07-06) | HHV-6B | GeneFull | not affected | 97 `HUM_HERP6B_*` single-gene contigs with exon rows. HHV-6A (`NC_001664.4`, 88/88 CDS-only) sits in the same reference, so cross-mapped HHV-6A reads were uncounted; the effect on 519 is not measured |
| 21 | CMP-01 to CMP-05, SCI-04, protocol W3 and W4 (`protocol.yaml`) | EBV, HHV-6B, HSV-1 | planned | not affected, nothing run | rerun rule: build STARsolo references with exon rows |
| 22 | Claim registry (`claims/registry.json`) | none | none | not affected | no claim cites STAR counts |

Tally: affected rows 1 to 7 and 9 (8); unclear rows 8 and 10 (2); not affected rows 11 to 22 (12). Rows 3 and 4 share one
reference, as do rows 5 and 6, so the affected rows reduce to four independent measurements: the Oct 2026 `star_confirm`
EBV run, the P22 EBV STARsolo run, the June 2x2 STARsolo rows and the covid STARsolo cross-check.

## What changes and what stands

Changes. STARsolo and `star_molecules` numbers for EBV, HSV-1 and the anellovirus panel no longer measure those viruses. The
EBV STARsolo cell fractions (rows 3 and 4) are lower bounds, and the stated reason (splicing) is wrong. The EBV-1 versus
EBV-2 molecule shares in STAR-ACCEPT-01 are wrong in direction and size. The STARsolo half of "SARS-CoV-2 = 0 confirmed" is
uninformative.

Stands. Every spike-in detection threshold, the F-028 verdict, STAR-GATE-01, the flank audits, F-027, the Track A anellovirus
verdicts, the covid read-origin result and all host-filter results rest on read or host counts. The STAR spike-in arm
therefore carries no gene-level bias on HHV-6B, EBV or any other virus, and its limits are not biased low by this gap. A
second-order effect remains: STAR builds its splice junction database from exon rows, so spliced reads at CDS-only genes
(EBV) had no annotated junctions on the old index. That may move a few alignments; it is not measured here.

## Locations annotated

Append-only notes dated 2026-12-01 were added to: `PLAN.md` (STAR-ACCEPT-01, STAR-GATE-01, WP3 gene-ID note, CMP-02),
`.living/decisions.md` (STAR-02 summary rules), `.living/learnings.md` (2026-07-04 benchmark entry),
`.living/findings/reference_strategy_2x2.md`, `.living/findings/covid-viralscan-no-sars2-anellovirus-dominant.md`,
`BENCHMARK_COMPARISON.md` (P22.6), `analysis/reference_strategy_benchmark/REFERENCE_STRATEGY_BENCHMARK.md`.

Not edited, by design:
- `provenance/PLAN_archive_2026-10.md`: frozen archive of done rows.
- `analysis/reference_strategy_benchmark/outputs/numbers.json` and `harmonized_2x2_unique.tsv`: registered values, hash-referenced.
- `results/matched_barcode_comparison.tsv`, `results/reference_strategy_benchmark.tsv`: data tables; a note row would break parsers.
- `analysis/spikein_detection_limit/results_2026-10-23/*`: listed in `SHA256SUMS`, and not affected.
- `analysis/v3_validation/protocol.yaml`: frozen protocol, `check_g3_diff.py` gate; the W3 and W4 rerun rule is in PLAN `CMP-02`.
- `claims/registry.json` and `analysis/v3_artifact_inventory.tsv`: no STAR claim exists, so no status change was needed. No hashed
  file was edited, so no re-pin was needed.

## Not checked

- Package `docs/manuscript_draft.md` section 3.3 (EBV STARsolo comparison): the package repo was out of scope.
- The covid STARsolo reference for job 25140486 and the Oct 2026 `star_hostvirus` GTF: not readable from this checkout.
- `provenance/migration_tests/**` and `analysis/ideas/**` hits are file lists and brainstorm text, not claims.
