# Methods (draft)

Status: DRAFT for author review (PLAN `MS-06`). It has no Results section. It does not replace the historical package draft `docs/manuscript_draft.md`, which MS-01 retires and which this text does not use.

## How to read the source tags

Every claim carries a tag `[src: path]` or `[ref: DOI]`. A path was opened while writing this draft. Paths resolve against one of the snapshots below.

| Prefix | Snapshot |
|---|---|
| `pkg:` | ViralScan package, `origin/main` at `6c3dc584c8770e2c0c9c97d5f06f943ce11e090c` (re-checked 2026-12-02; the first draft used `50507ac3b57e510f76bb0d4a162042d29d37acf9`) |
| `pin:` | the same path at the repository's pinned package commit `3728a9699e3f193f88b5ea2e50e85c79dcc4cf23` |
| `ext:` | an upstream tool at the tag or commit named in the tag |
| none | this repository, `origin/main` at `1c4bd629` |
| `proto:` | `analysis/v3_validation/protocol.yaml` on `origin/codex/dev-infected-min2` (read only) |
| `dev:` | `analysis/v3_validation/deviations.yaml` on `origin/codex/dev-infected-min2` (read only) |

The repository pins the package at `3728a9699e3f193f88b5ea2e50e85c79dcc4cf23` [src: provenance/PACKAGE_BASE_SHA]. The package text cited here comes from a newer `main`. Every `pkg:` claim was re-checked on 2026-12-02 against `origin/main` (`6c3dc584`) and against the pin. For the cited files, `6c3dc584` and `0bd82c46` are identical. `6c3dc584` differs from `50507ac3` only in two edits to `docs/cli_reference.md` and `docs/output_reference.md` that no claim here uses. Where the pin differs from `main`, the text says so with a `[pin: ...]` tag. The differences are these.

- The pin has no `em-cell-af`, no `host-conservative-em-cell-af`, no `--multimap-af-small-thresh` and no `--multimap-af-resolution`. Its default allocation is `host-conservative` [pin:src/viralscan/defaults.py:7; pkg:src/viralscan/defaults.py:7-8]. Sections 1.3 and 1.4 describe `main` only.
- The pin has no STAR exon synthesis (`STAR-CDS-EXON-01`) and no `--kb-t2g` check. Section 2.3 describes `main` only [pin:docs/cli_reference.md, section `build star-index`].
- The `kb count` call, the `unique-weighted` pseudocount, the BUS-to-molecule rules, the `gtf_normalise.py` rules, the tool pins in `environment.yml` and the version `3.0.0b1` are the same at the pin and on `main` [pin:src/viralscan/Snakefile:225-227; pin:src/viralscan/multimapping.py:298; pin:environment.yml].
- Line numbers in `multimap.py` and `multimapping.py` move between the two commits. Both are given where a line is cited.

`[EVIDENCE NEEDED]` marks a sentence the opened files do not support. `unsupported: no inspected figure` marks a result claim with no opened figure. Both are listed in the PR report.

## 1. Counting and allocation

### 1.1 Input and molecule key

ViralScan counts molecules, not reads. The input is the corrected, sorted BUS stream from the kb and bustools stage [src: pkg:docs/v3_counting_contract.md]. A molecule is a corrected cell barcode and UMI pair (CB, UMI). The BUS read multiplicity `count` is kept for audit only under the default CB-UMI resolution [src: pkg:docs/v3_counting_contract.md, lines 8-10 and 78; pkg:docs/results.md]. Under the optional `parsimony` resolution (section 1.4) it directs graph edges [src: pkg:docs/v3_counting_contract.md, line 78; no `parsimony` text in the pin].

The package runs `kb count` with the chosen technology, an optional whitelist, an optional `--strand` flag and `--h5ad` [src: pkg:src/viralscan/Snakefile]. It then rebuilds the count matrix from the BUS records. The matrix unit is recorded as `bustools-resolved-cb-umi-molecule` [src: pkg:src/viralscan/scripts/multimap.py:611; pin:src/viralscan/scripts/multimap.py:590]. The package itself never runs `bustools count`. Its own `bustools` calls are `inspect`, `correct`, `sort` and `text` [src: pkg:src/viralscan/scripts/multimap.py:132,207-239]. The `kb count` call passes no `--mm` and no `--em` [src: pkg:src/viralscan/Snakefile:225-227; pin:src/viralscan/Snakefile:225-227].

### 1.2 Resolving a molecule to genes

Each observed equivalence class (EC) of a molecule is projected from transcripts to a set of distinct genes. The compatible gene set is the intersection of these sets across the molecule's ECs [src: pkg:docs/v3_counting_contract.md].

- One compatible gene: unique evidence. This includes a multi-transcript EC of one gene.
- More than one compatible gene: ambiguous evidence.
- An empty intersection: an unresolved collision. It receives no allocation.

An EC with no gene in the transcript-to-gene map is skipped during the intersection. A molecule whose ECs are all gene-less is unresolved [src: pkg:docs/v3_counting_contract.md].

Three invariants hold for every method: unique plus ambiguous plus unresolved equals input molecules; allocated ambiguous mass equals the number of ambiguous molecules; and `X` equals `counts_unique` plus `counts_ambiguous_allocated`. Ordering and buffer size must not change the result [src: pkg:docs/v3_counting_contract.md]. A property test checks these against an independent oracle on 40 seeded random fixtures [src: pkg:docs/v3_counting_contract.md].

### 1.3 Allocation methods

The default method is `host-conservative-em-cell-af` [src: pkg:docs/v3_counting_contract.md, lines 20-21 and 45-47; pkg:README.md, line 40]. It was made the default on 2026-12-01 (package row `MULTIMAP-DEFAULT-01`, user decision). Before that the default was `host-conservative` [src: pkg:docs/v3_counting_contract.md, line 46; pin:src/viralscan/defaults.py:7]. A run on the pinned commit therefore uses `host-conservative`. The default is provisional. `defaults_status` stays `provisional` until the defaults freeze [src: pkg:docs/v3_counting_contract.md; pkg:docs/limitations.md].

The default works in two parts [src: pkg:docs/v3_counting_contract.md].

1. A class that mixes host and viral genes sends its mass only to the compatible host genes. Viral genes get no mass from it.
2. Every other ambiguous class is allocated by a per-cell EM (`em_cell_af_abundances`). The fit uses only those classes. The cell's unique molecules enter as fixed mass.

The other methods are `host-conservative`, `equal`, `unique-weighted`, `em-global`, `em-cell`, `em-cell-af` and an opt-in `sibling-weighted` variant [src: pkg:docs/v3_counting_contract.md; pkg:README.md]. `equal` splits one unit over the compatible genes. `host-conservative` applies the host-only rule to mixed classes and splits the rest equally. `em-global` fits one model per sample. `em-cell` shrinks cell-local unique support toward the sample model [src: pkg:docs/v3_counting_contract.md]. In `unique-weighted`, each ambiguous molecule is split over its compatible genes in proportion to `w_g = u_g + c`. Here `u_g` is the cell's unique molecule count for gene `g` (zero if none) and `c` is the pseudocount. If the cell has no unique support at all, every `w_g` equals `c`, so the split is equal [src: pkg:src/viralscan/multimapping.py:904-916; pin:src/viralscan/multimapping.py:896-903 and 722-727]. The pseudocount `c` is `1.0` by default (`DEFAULTS["multimap_pseudocount"]`) [src: pkg:src/viralscan/defaults.py:83; pin:src/viralscan/defaults.py:57]. The CLI option `--multimap-pseudocount FLOAT` takes any positive value and the code raises an error for `c <= 0` [src: pkg:src/viralscan/cli/parsers.py:2481-2486; pkg:src/viralscan/multimapping.py:671-672; pkg:docs/cli_reference.md:83 and 915]. The docs sentence is: "Positive pseudocount for `unique-weighted`", default `1.0` [src: pkg:docs/cli_reference.md:83; pin:docs/cli_reference.md:81]. The same value is also the pseudocount for `sibling-weighted` and the starting offset of `em-global` (`theta = unique + c`) [src: pkg:src/viralscan/multimapping.py:304; pkg:docs/v3_counting_contract.md:88-90]. `em-cell-af` does not use it [src: pkg:src/viralscan/multimapping.py:458]. The G5 grid in section 3.4 runs `unique-weighted` at this default only, because the protocol sets no pseudocount [src: proto:analysis/v3_validation/protocol.yaml, `defaults_selection.defaults`].

### 1.4 How kb-python, alevin-fry em-cell-af and parsimony differ

The package documents the following differences. Statements about alevin-fry were checked against its source at tag v0.19.0, the version the package cites for `parsimony` [src: pkg:docs/v3_counting_contract.md, line 71]. Everything in this subsection except the stock kb-python and bustools paragraph describes `main` only [pin: no `em-cell-af` or `parsimony` text].

**kb-python and bustools.** Stock `kb count` and `bustools count` drop a molecule whose gene set is not a single gene, unless the user asks otherwise. The evidence is as follows.

- `kb count` runs `bustools count` with `--genecounts` and `--umi-gene`. It adds `--multimapping` only when the user passes `--mm` and `--em` only when the user passes the hidden `--em` flag. Both flags default to off [ext: pachterlab/kb_python tag v0.30.2 (commit `188d9c7034498d83be86a461659968dd8da2db7f`), `kb_python/count.py:469-526` and `kb_python/main.py:1355-1366`].
- Without `--multimapping` and without `--em`, `bustools count` keeps a record or a UMI only when the intersection of its equivalence classes holds exactly one gene (`gn==1`). A UMI whose classes share several genes is left out of the matrix [ext: BUStools/bustools tag v0.45.1 (commit `d4d7a283dbe9d34d2106e9ba31e2566413be6a70`), `src/bustools_count.cpp:286-348`]. With `--umi-gene`, a UMI is first reduced to the gene intersection across its records. If that intersection is empty, the records split into separate molecules and each is tested the same way [ext: same file, lines 302 and 364-396].
- With `--multimapping`, each compatible gene gets `1/gn` of the molecule [ext: `src/bustools_count.cpp:319-324 and 385-388`]. With `--em`, the single-gene molecules are fixed. The multi-gene molecules are shared by an EM with at most 100 rounds and a stopping error below 1e-3, computed as a sum of relative differences [ext: `src/bustools_count.cpp:463-508`]. The program stops with an error if both options are given [ext: `src/bustools_main.cpp:1778-1781`]. The `--em` option is absent from the help text [ext: `src/bustools_main.cpp:2812`, line commented out].
- The bustools manual gives the same default: records that pseudoalign to multiple genes are not counted. It says `-m/--multimapping` splits the count equally over the genes and `--em` estimates abundances by EM, as a more valid answer than the equal split [ext: https://bustools.github.io/manual, section `bustools count`, read 2026-12-02; no version stated on the page].

The bundled bustools is 0.45.1 [src: pkg:environment.yml]. ViralScan does not use any of these multi-gene modes. It reads the BUS stream and allocates multi-gene molecules itself (section 1.3), so its `X` matrix differs from the `kb count` matrix in these molecules [src: pkg:docs/v3_counting_contract.md, lines 12-27; pkg:src/viralscan/Snakefile:225-227]. The gene-intersection rule per CB-UMI is the same in both programs. The count of a molecule is not.

**kb ref and CDS rows.** `kb ref` reads only `gene`, `transcript` and `exon` rows and ignores `CDS` rows. It indexes a CDS-only gene as one transcript that spans the gene row [src: pkg:src/viralscan/gtf_normalise.py:1-40].

**alevin-fry (`em-cell-af`).** The `em-cell-af` method follows alevin-fry and simpleaf (`parsimony-em`), after `src/em.rs` in alevin-fry [src: pkg:docs/v3_counting_contract.md, lines 29-43]. It fits one EM per cell over all multi-gene classes. Unique molecules are fixed mass. The start value is `(unique + 0.5) * 1e-3` per gene. There is no sample prior, no pseudocount and no equal-split rule. After the loop, abundances below 0.01 molecules are set to zero. A molecule whose genes all fall below 0.01 splits equally. The iteration limit is 100, as in alevin-fry. The per-gene change limit is 1e-6 here. alevin-fry uses 1e-2 [src: pkg:docs/v3_counting_contract.md, lines 29-43; pkg:src/viralscan/multimapping.py:458].

The alevin-fry source agrees on each constant. In `SparseCellCounts::em`, single-gene classes add their counts to the gene, then each gene on the cell's support starts at `(count + 0.5) * 1e-3`. The loop runs at least `MIN_ITER = 2` and at most `MAX_ITER = 100` rounds. A round counts as unconverged when a gene with new abundance above `ALPHA_CHECK_CUTOFF = 1e-2` changes by more than `REL_DIFF_TOLERANCE = 1e-2` in absolute value, despite the name. Afterwards, any abundance below `MIN_OUTPUT_ALPHA = 0.01` is set to zero [ext: COMBINE-lab/alevin-fry tag v0.19.0 (commit `1117219ec9cbd070293df0a329a37d9fc44be44a`), `src/em.rs:29-34 and 659-728`]. One difference from the package text is that alevin-fry gives the 1e-2 test only to genes above 1e-2, and the package text does not mention that cutoff [ext: `src/em.rs:30 and 704-717`]. `quant -r` accepts `trivial`, `cr-like`, `cr-like-em`, `parsimony`, `parsimony-em`, `parsimony-gene` and `parsimony-gene-em`, and the option is required [ext: `src/quant.rs:109-115`; `src/main.rs:304-309`]. The simpleaf `quant` docs list the same values for `--resolution` and say no more about them [ext: https://simpleaf.readthedocs.io/en/latest/quant-command.html, read 2026-12-02]. Alevin, the predecessor, also resolves UMIs with transcript-level constraints and keeps gene-multimapping reads instead of discarding them [ref: 10.1186/s13059-019-1670-y]. The alevin-fry paper introduces the framework for quantifying sc/snRNA-seq data [ref: 10.1038/s41592-022-01408-3]. The abstracts do not describe `parsimony-em` or the EM constants, so the source files above are the evidence for them.

**Differences between `em-cell-af` and alevin-fry.** ViralScan resolves molecules by intersecting ECs per CB-UMI. alevin-fry resolves them with a UMI graph. ViralScan fits every cell. alevin-fry resolves cells below its tiny-cell read threshold by winner-take-all. The threshold is `--small-thresh`, default 100 reads. The fast path applies `cr-like` winner-take-all rules whatever `-r` says, unless the splicing-ambiguity model is not winner-take-all [ext: COMBINE-lab/alevin-fry tag v0.19.0 (commit `1117219ec9cbd070293df0a329a37d9fc44be44a`), `src/main.rs:338-340`; `src/quant.rs:625-630 and 1005-1021`]. The optional `--multimap-af-small-thresh N` is off by default. When set, a cell with fewer than `N` molecules splits each ambiguous molecule equally. `N` counts molecules, not reads, so it is not the same unit as the alevin-fry threshold [src: pkg:docs/v3_counting_contract.md].

**Parsimony resolution (`--multimap-af-resolution parsimony`).** This option is a port of alevin-fry's `quant -r parsimony-em` (v0.19.0, `src/pugutils.rs`) [src: pkg:docs/v3_counting_contract.md]. It replaces the CB-UMI intersection. Per cell, a node is a transcript set of an EC plus a UMI, weighted by the summed BUS read count. Two nodes link when their transcript sets overlap and their UMIs are equal or differ at one position. A one-edit edge points from the UMI with at least twice the reads of the other, else it runs both ways. Each weakly connected component is covered greedily by the largest arborescence that one transcript explains. A covered set is one molecule, and its genes are the intersection of its transcript sets. A component above 1000 vertices uses alevin-fry's cr-like rule per UMI [src: pkg:docs/v3_counting_contract.md, lines 69-86]. In alevin-fry the threshold is `--large-graph-thresh`, and the default is 1000 when a parsimony strategy is chosen and 0 otherwise [ext: COMBINE-lab/alevin-fry tag v0.19.0 (commit `1117219ec9cbd070293df0a329a37d9fc44be44a`), `src/main.rs:335 and 751`; `src/pugutils.rs:1609-1612`]. The edge rule (a UMI with at least twice the reads of its neighbour gets the directed edge) is in `src/pugutils.rs:56-67`.

Parsimony differs from the default CB-UMI resolution in these ways [src: pkg:docs/v3_counting_contract.md]:

- The `unique` layer and the audit change, because one-edit UMIs of one gene merge into one molecule.
- A CB-UMI whose ECs do not overlap is two molecules, not a collision.
- It applies to `em-cell-af` and the default only. Other methods and `--multimap-molecule-assignments` are refused with it.

Parsimony differs from alevin-fry in two ways. Ties between equal-size arborescences resolve in sorted vertex order, where alevin-fry's order depends on a hash. No cell takes the tiny-cell winner-take-all path [src: pkg:docs/v3_counting_contract.md].

### 1.5 Host-virus ambiguity and what the audit counts

The audit counts a host-virus boundary molecule once. It is a resolved CB-UMI whose final intersection holds at least one host gene and one viral gene. The audit cannot see fragments that STAR host filtering discarded, because their viral compatibility is not observed in the retained BUS stream [src: pkg:docs/v3_counting_contract.md]. Gene roles (`host`, curated viral roles, `unknown`) come from the run's Virus Identity table, and `index_kind` records `host_only`, `combined` or `virus_only` [src: pkg:docs/v3_counting_contract.md].

### 1.6 Exploratory allocation comparisons (design only)

Two merged notes compare allocation and backends. Both are explore-only and descriptive. They feed no default and no G5 choice [src: analysis/round_2026-12-02_g5explore_allocation.md; analysis/round_2026-12-01_backend_factorial.md]. This draft reports their design and no result number.

- *Planted-EBV allocation comparison.* Eight allocation arms were re-run with `viralscan rerun multimap` on one planted EBV library (SRR12682296) and its unplanted twin. The arms are six methods plus the two `parsimony` variants. Scoring uses planted cell blocks as the unit, twin subtraction, 1000 cell-bootstrap resamples per block and one seed. The note lists its limits: exact planted reads, one library, one run, and EBV-1 and EBV-2 not registered as a sibling pair [src: analysis/round_2026-12-02_g5explore_allocation.md].
- *Backend factorial.* kb arms (with and without a host-read filter) and STARsolo `GeneFull` arms (`Unique` and `Unique EM`; one-pass and two-pass) were compared on EBV SRR12682296, HHV-6B SRR20710641 and KSHV GSM5725695, on the cells that arm A1 called. The note says that STAR arms on the first index are wrong for CDS-only genes (section 2.3) and that the A6 count layer was not checked against the 2.2.0 documentation [src: analysis/round_2026-12-01_backend_factorial.md].

Result claims from these notes are `unsupported: no inspected figure` in this draft. A result sentence needs an opened figure from the note's folder first.

## 2. Reference construction and exon synthesis

### 2.1 Reference builder

`viralscan build ref` builds a combined host and virus kallisto reference. It downloads the host cDNA FASTA and GTF from Ensembl and the viral FASTA and GTF from NCBI. It concatenates them and runs `kb ref`, unless `--no-kb-ref` is given [src: pkg:docs/cli_reference.md]. A pinned `--ensembl-release` keeps the cache keyed by release. Without a pin the builder reads the current release and stops if it cannot [src: pkg:docs/cli_reference.md]. `--genome-dlist` supplies a full host genome as a kallisto D-list and for host-homology measurement. The same page warns that this is the weakest of the three host-control options measured [src: pkg:docs/cli_reference.md]. The viral annotations come from a curated GTF panel, described in `pkg:docs/reference_panel.md`. Its Zenodo DOI is not registered, so its distribution is open (PLAN `REF-11`) [src: pkg:docs/reference_panel.md; PLAN.md].

### 2.2 Exon synthesis for kb

`kb ref` ignores `CDS` rows [src: pkg:src/viralscan/gtf_normalise.py]. The build-time normaliser (PLAN `REF-13`) handles this without rewriting the shipped GTFs. Its rules, in the module's order, with rule 6 above being its rule 7 [src: pkg:src/viralscan/gtf_normalise.py:20-39]:

1. A gene that already has `exon` rows, or has no `gene` or `CDS` rows at all, passes through unchanged.
2. A CDS-only gene gets one transcript per gene-row copy, with ID equal to `gene_id`. Its CDS rows are retagged to it. Its exon is the gene span, so the kb cDNA is unchanged from the plain default.
3. Introns are removed only when all CDS rows of the gene belong to one protein. Gaps shorter than 11 bp count as programmed frameshifts, not introns.
4. A short list of genes keeps both the spliced and the span transcript.
5. Repeat copies stay separate. Origin-wrapping genes keep the last gene row, and this is recorded as `wrap_last_row`.
6. A CDS-bearing gene with no gene row gets one spanning its CDS rows.

Every emitted transcript row carries a `viralscan_norm` tag [src: pkg:src/viralscan/gtf_normalise.py]. The bundled builder gives `kb ref` this normalised view [src: pkg:docs/panel_integrity.md]. The structure checks report counts for the local GTF corpus only. They are not figures for the shipped panel, so this draft does not quote them [src: pkg:docs/panel_integrity.md; pkg:CLAUDE.md].

### 2.3 Exon synthesis for STAR

This subsection describes `main`. The pinned commit has no exon synthesis and no `--kb-t2g` option [pin:docs/cli_reference.md, section `build star-index`; pkg:docs/cli_reference.md:677-699 and 1307-1308; pkg:src/viralscan/star_hostvirus.py:121-176].

STAR builds genes from `exon` lines only. Most viral GTFs are CDS-only [src: pkg:docs/cli_reference.md]. `viralscan build star-index` therefore adds one `exon` over the `gene` row of every viral gene that has none. This is the span `kb ref` indexes, so STAR and kb count the same viral genes. The host GTF is copied as given. The build writes `star_hostvirus_index.json` with input sha256 values, the STAR version, the arguments and the number of exons synthesized. `run` refuses an older index (manifest schema `/1`). `--kb-t2g` stops the build when the STAR and kb viral gene sets differ [src: pkg:docs/cli_reference.md; pkg:docs/output_reference.md].

The audit `STAR-CDS-AUDIT-01` measured the gap on the earlier index (table fallback stated in the note: it tallies GTF features and `geneInfo.tab` lines and plots nothing). In the old `cat42d_hostvirus_2.7.11b` index, 2,462 viral gene IDs on 164 contigs were CDS-only. The exon-fixed index adds 2,461 genes (`geneInfo.tab` 42,260 against 44,721 lines). EBV-1 `NC_007605.1` has 80 CDS-only genes of 96, and EBV-2 `NC_009334.1` has exons for all 82 genes [src: analysis/audits/2026-12-01_star_cds_exon_impact.md]. The audit sorted 22 recorded claim rows: 8 affected, 12 not affected, 2 unclear. No detection call changed, because STAR stays labels only [src: analysis/audits/2026-12-01_star_cds_exon_impact.md]. The fix is package row `STAR-CDS-EXON-01` (PR #277) [src: analysis/audits/2026-12-01_star_cds_exon_impact.md].

### 2.4 Rebuild record for the frozen panel (REF-04)

The G4 gate asks whether frozen inputs rebuild the reference panel. The record is as follows [src: PLAN.md, row `REF-04`].

- The `cat42d` panel has 2,343 sequences. The host inputs are Ensembl release 116 cDNA and GTF files.
- Attempt 1 (job 25954275) failed after one minute at the Ensembl directory listing (`Connection refused`).
- Attempt 2 (job 25979186, option a) completed. `combined.fa`, `viral.fa`, the low-complexity mask, `catalogued_not_indexed.tsv`, the host GTF and both host `.gz` inputs were byte-identical. `combined.gtf`, `cdna.fa` and `panel.t2g` were not.
- The difference is annotation. The rebuild read a local GTF corpus that had changed since the frozen build. The local GTFs were untracked in git from 2026-07-21, so git cannot supply the frozen inputs. They survive only inside the frozen `combined.gtf`.
- On 2026-11-09 the user redefined G4 as a sequence rebuild plus an annotation hash check against the frozen build. The rebuild's different annotation is recorded and not adopted. The hash check itself has not yet been run as a gate. The protocol text amendment still needs the usual review.

## 3. Validation protocol

The v3 validation protocol is `viralscan-v3-validation`, version 0.4.0, status `draft`. Its freeze fields are null, and `training_allowed` and `holdout_allowed` are false [src: proto:analysis/v3_validation/protocol.yaml]. The workflow matrix has not been executed under the frozen protocol, so no eligible result exists [src: pkg:docs/workflow_comparison.md]. This section describes the design as drafted. Values can change before the freeze.

### 3.1 Scope and workflows

The scope is human host, droplet scRNA-seq, paired-end reads, with 10x v2, 10x v3 and Drop-seq geometries. 10x 5-prime libraries are in scope by geometry, but no 5-prime accuracy claim is allowed until a read model exists. The primary workflow is combined host plus virus, with the primary allocation `host-conservative-em-cell-af` [src: proto:analysis/v3_validation/protocol.yaml].

The matrix compares five workflow families: ViralScan combined (`W1`), exact-fragment two-step (`W2`), STARsolo (`W3`, `W4`), traditional host subtraction (`W5`, `W6`) and dedicated tools (`W7`–`W9`, native and matched-index arms). ViralScan 2.2.0 (`W10a`, `W10b`) is a predecessor comparison [src: pkg:docs/workflow_comparison.md]. A DEV record dropped VIRTUS on 2026-11-04 [src: dev:analysis/v3_validation/deviations.yaml, DEV-040; proto:analysis/v3_validation/protocol.yaml, `execution_readiness`]. The matched-index arm carries every primary cross-tool claim. Native-arm numbers never share a table with matched-arm numbers without disclosure [src: proto:analysis/v3_validation/protocol.yaml, `workflow_matrix.arm_claim_scope`].

### 3.2 Cell anchor, features and count layers

One outcome-independent cell anchor serves every workflow row. It comes from the truth droplet membership for synthetic data, a published list built without viral outcomes, or one shared host-only `DropletUtils::emptyDrops` call (FDR 0.01, `lower` 100, 10,000 iterations). Per-tool cell lists and tool-output intersections are invalid anchors. The knee caller is removed [src: proto:analysis/v3_validation/protocol.yaml, `harmonization.cell_universe`]. The feature universe is a frozen common target-gene intersection [src: proto:analysis/v3_validation/protocol.yaml, `harmonization.feature_universe`].

The cross-tool primary layer is `counts_unique`, as an integer unique-molecule count. Ambiguity-aware outputs are secondary and are never mixed into the parity comparison [src: proto:analysis/v3_validation/protocol.yaml, `harmonization.count_layers`].

### 3.3 Partitions, generation and uncertainty

The allocation unit is the background donor library for real-background datasets, and the generated sample for synthetic ones. Everything derived from one library lands wholly in training or wholly in holdout. At least ten donor libraries per chemistry are required [src: proto:analysis/v3_validation/protocol.yaml, `partitions.unit`]. Generated samples have 2,000 cells and 25,000 reads per cell, with 3,000 empty barcodes. The sibling pairs are HHV-6A/HHV-6B, HSV-1/HSV-2 and EBV/KSHV [src: proto:analysis/v3_validation/protocol.yaml, `partitions`].

Uncertainty comes from a donor-level cluster bootstrap with 2,000 replicates and a 95 % interval. With fewer than three resampling units the interval is reported as not estimable [src: proto:analysis/v3_validation/protocol.yaml, `calibration.uncertainty`]. The root seed and four stage seeds are fixed in the protocol. The generation seed is pending [src: proto:analysis/v3_validation/protocol.yaml, `seeds`].

### 3.4 Default selection

Tuning uses the training partition only. Data already seen are context only (rule R2.2). A hard constraint binds every default: zero probable and zero strong calls on synthetic host-only and planted host-homology training negatives. Among eligible candidates within one standard error of the best, the most conservative wins [src: proto:analysis/v3_validation/protocol.yaml, `defaults_selection`]. The `multimap_allocation` grid is `host-conservative`, `unique-weighted`, `em-global`, `em-cell`, `em-cell-af` and `host-conservative-em-cell-af`, scored on weighted allocation L1 error. The EM modes use max-iter 100 and tolerance 1e-6. The G5 winner replaces the primary allocation through a recorded amendment before the defaults freeze [src: proto:analysis/v3_validation/protocol.yaml, `defaults_selection.defaults`].

### 3.5 Deviation records

Amendments append to a ledger. Records are never edited [src: dev:analysis/v3_validation/deviations.yaml, header]. The records relevant to the methods are listed here by number only. Their digests can move and are not quoted.

- DEV-040 (2026-11-04) dropped VIRTUS and set the pre-freeze rule that only acquisition and content hashing may run before the EVID-06 freeze.
- DEV-042 and DEV-044 added `em-cell-af` and then `host-conservative-em-cell-af` to the allocation grid and made the latter the primary allocation. DEV-043 corrected DEV-042.
- DEV-045 records the package change of `infected_min_molecules` from 1 to 2 (user decision 2026-11-09).
- DEV-046 fixes findings of independent review round 16.
- DEV-047 and DEV-048 inventory development runs as pre-freeze rows (`PFR-18` to `PFR-20`).

DEV-042 to DEV-048 are marked `DRAFT, proposed_pending_user_signoff`. The G3 freeze and sign-off stay with the user [src: dev:analysis/v3_validation/deviations.yaml].

## 4. Software and environment

This text describes ViralScan version 3.0.0b1 [src: pkg:src/viralscan/__init__.py]. The package needs Python 3.10 or newer [src: pkg:pyproject.toml]. The canonical toolchain is Python 3.11 on linux-64 from `environment.yml` [src: pkg:environment.yml; pkg:pyproject.toml].

| Tool | Version | Source |
|---|---|---|
| kb-python | 0.30.2 | [src: pkg:environment.yml] |
| kallisto, bundled with kb-python | 0.52.0 | [src: pkg:environment.yml; pkg:environment.tools.lock.txt] |
| bustools, bundled with kb-python | 0.45.1 | [src: pkg:environment.yml; pkg:environment.tools.lock.txt] |
| STAR | 2.7.11b | [src: pkg:environment.yml] |
| snakemake | 9.23.1 | [src: pkg:environment.yml] |
| samtools | 1.23.1 | [src: pkg:environment.yml] |
| minimap2, BLAST, CD-HIT | 2.31, 2.17.0, 4.8.1 | [src: pkg:environment.yml] |
| R, DropletUtils | 4.5.3, 1.30.0 | [src: pkg:environment.yml] |
| tchem (optional, release asset) | 0.1.0 | [src: pkg:environment.yml; pkg:environment.tools.lock.txt] |

`kb` runs its own bundled kallisto and bustools, so the kallisto and bustools pins are the versions that bundle ships [src: pkg:environment.yml]. The file `environment.tools.lock.txt` is a manifest of the gate environment with binary hashes. Its header says the real lockfiles still need to be produced [src: pkg:environment.tools.lock.txt]. The viral GTF distribution via Zenodo is open (PLAN `REF-11`) [src: PLAN.md]. Analyses in this repository run against the pinned package commit given above [src: CLAUDE.md].

## 5. Limitations

The following points restate the package's limitations page [src: pkg:docs/limitations.md]. The page says that no sensitivity, specificity or tool comparison has been established for v3, because the truth-panel gates are open.

- **A nonzero count is not an infection.** A viral molecule is evidence of viral sequence in a droplet. Host homology, endogenous viral elements, ambient RNA, barcode swapping and doublets can put viral sequence in an uninfected cell.
- **A zero is a statement about depth and capture.** "Not detected" means no molecule passed the gates at the sequenced depth. Poly-A capture varies by virus and gene. `informative_negative` is false unless a control or measured capture supports the negative. `indeterminate` is not a negative.
- **Chemistry and sample type.** Only single-cell data with a cell-barcode and UMI geometry are supported. 3' chemistries are the supported default. For 10x 5' and unconfirmed libraries, `run` stops unless `--strand` is stated, and no accuracy claim is made for 5'. Human host droplet data is the design target. Other hosts are not validated.
- **Allocation and thresholds are model choices.** The default allocation, the infected-cell rule (`--infected-min-molecules`, default 2.0) and the detection gate are provisional and not validated against the truth panel.
- **Gene programmes.** Programme states exist for a small set of viruses. The `reactivating` state is exploratory. The `mixed` state depends on viral load. They describe marker evidence, not a verified biological state.
- **References and annotations.** Results depend on the reference index. The viral panel is a curated working set. A virus absent from the index cannot be detected.

Two further limits come from this draft's sources. The STARsolo comparison needs the exon-fixed index (section 2.3) [src: analysis/audits/2026-12-01_star_cds_exon_impact.md]. The exploratory notes are single-library, single-run and descriptive [src: analysis/round_2026-12-02_g5explore_allocation.md; analysis/round_2026-12-01_backend_factorial.md].

## Open items for the authors

- Move the pin `provenance/PACKAGE_BASE_SHA` to a package commit that holds `em-cell-af`, the hybrid default and `parsimony`, or describe the pinned behaviour only. At `3728a969` sections 1.3, 1.4 and 2.3 do not hold (section "How to read the source tags").
- Check the `parsimony` resolution against the alevin-fry paper's own text. Only the abstracts were read here (section 1.4).
- Confirm the exact bustools manual version. The page states none (section 1.4).
- Run the G4 annotation hash check and amend the protocol text before citing G4 as passed (section 2.4).
- Wait for DEV-042 to DEV-048 sign-off before describing the protocol as frozen (section 3.5).
- Any Results text needs an opened figure per claim, per the plot-first rule.

## References

Each entry was matched to its PubMed record on 2026-12-02 (authors, year, journal, volume and pages).

1. Srivastava A, Malik L, Smith T, Sudbery I, Patro R. Alevin efficiently estimates accurate gene abundances from dscRNA-seq data. Genome Biol 20:65 (2019). [ref: 10.1186/s13059-019-1670-y; PMID 30917859]
2. He D, Zakeri M, Sarkar H, Soneson C, Srivastava A, Patro R. Alevin-fry unlocks rapid, accurate and memory-frugal quantification of single-cell RNA-seq data. Nat Methods 19:316-322 (2022). [ref: 10.1038/s41592-022-01408-3; PMID 35277707]
3. He D, Patro R. simpleaf: a simple, flexible, and scalable framework for single-cell data processing using alevin-fry. Bioinformatics 39(10) (2023). [ref: 10.1093/bioinformatics/btad614; PMID 37802884]

The request named simpleaf as He et al. 2022 in Nat Methods. That is the alevin-fry paper (entry 2). The simpleaf paper is entry 3. The Srivastava 2019 paper is Alevin, not alevin-fry. No reference for kb-python or bustools was added, because none was confirmed here. Their tool tags and source files stand in the text.
