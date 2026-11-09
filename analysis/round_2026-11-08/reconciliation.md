# Run reconciliation, 2026-11-08

Captured 2026-11-08T15:40:48.780164+00:00. Execution and result collection only; scientific sign-off stays open.

## Target evidence

| Target | Counted virus-best | Counted total | Virus-best share | Annotated spliced molecules |
|---|---:|---:|---:|---:|
| EBV (NC_007605.1) (SRR12682296) | 916606 | 920888 | 99.535% | 5148 |
| HSV-1 (SRR8315713) | 33451 | 34473 | 97.035% | 0 |
| HHV-6B RNA detected (SRR20710641) | 3469 | 3474 | 99.856% | not evaluable |
| KSHV latent (GSM5725695) | 58314 | 61011 | 95.579% | 0 |
| KSHV induced (subset) (GSM5725696) | 19490 | 20000 | 97.450% | 0 |
| KSHV BC-1 (GSM4682311) | 685302 | 686095 | 99.884% | 7 |
| HPV16 raft (SRR19537341) | 8106 | 8122 | 99.803% | 0 |
| HPV16 HN18 (SRR13419165) | 680 | 687 | 98.981% | 0 |

Source: ../round_2026-11-04/target_verdicts.tsv; negatives in target_verdict_negatives.tsv. Replay molecule counts are not primary-matrix totals. GSM5725696 uses the seeded 20,000-molecule subset; the other seven use full evidence runs.

All eight target jobs completed and their evidence tables are present. Both HPV16 negative inputs exist: raft negative detected=False (8 molecules; 0 infected called cells); HN01 has no HPV16 row. All eight strand checks are not_assessed (too_few_host_blocks). EBV has sibling ambiguity; HSV-1 and HN18 have coverage-hotspot flags. These flags stay visible and change no call.

The existing collector uses a 0.5 majority cut that the user has not frozen. Its labels are retained as exploratory_majority_rule, not adjudication; adjudication=pending_user_review. No new scientific default or CONFIDENT promotion is approved here.

## Newly completed work and remaining gaps

- HHV-6B two-step 25949103 COMPLETED; primary viral_summary.tsv exists (3111.083333 HHV-6B molecules, 8 infected called / 482 called cells).
- KSHV/BC-1 two-step 25941254_4 COMPLETED; primary viral_summary.tsv exists (658087 KSHV molecules, 2979 infected called / 11487 called cells). KSHV series twostep _3 also COMPLETED.
- KSHV follow-up 25977331: 33 COMPLETED, 3 OUT_OF_MEMORY (rows 28/31/34, induced twostep HHV-8). Earlier six combined-arm OOMs still have no completed full-depth evidence.
- HOST-05 recent rows: 25949123_4/_5 and 25949506_8/_9 COMPLETED; 25949123_3/_6/_7 and 25949506_10 FAILED. HOST-05 remains partial. Row _3 failed because the virus-only matrix has no host transcriptome for host-only cell calling. Rows _6/_7 and 25949506_10 failed at the pinned tchem second opinion (5-prime geometry no_call). These non-OOM failures were not resubmitted.
- Strand evidence 25956726_0-4 COMPLETED. All five outputs are not_assessed / too_few_host_blocks. Collected per-reference rows, including ALL_VIRAL, are in strand_evidence.tsv. No strand default changes.
- EBV coverage-map 25956750 COMPLETED. All three PNG panels opened and inspected; all three PDF files are present with valid headers. The raw STARsolo real-library path is exercised on GSM4796271 / VIRUS|NC_007605.1. This closes COVMAP-01-RUN only; broader REVIEW-C qualification, deduplicated plotting, package layout review and environment CI gates are not inferred.
- G4 25954275 FAILED during an Ensembl directory request through the deliberately closed cache-only proxy. REF-04/MECH-E remain partial. No rebuild was resubmitted.

## OOM replays

User authorized reconciliation and OOM reruns on 2026-11-08. Nine distinct full-depth calls, frozen inputs, same package and evidence code, fresh outputs. 256G, 8 CPUs, 24 hours, highmem, one array task at a time. Failed trees retained; no primary output is rewritten. No cleanup is performed by the retry wrapper (keep-intermediates).

Inputs: oom_retry_calls.tsv. Submission and live state: oom_retry_receipt.json. Source hashes: evidence_hashes.tsv. Scheduler accounting: scheduler_receipt.tsv.

Next: review completed target/strand/coverage outputs, then collect the nine retry results after successful completion. G3/G4 and held-out gates stay in force.

Submission confirmed: Slurm array `25978767_0-8`, `256G`, `highmem`, concurrency `%1`. Completion pending.

## Inspected coverage artifacts

These panels establish rendering of the raw real-library coverage tracks only. This is a technical qualification, not a biological conclusion. The source BAM holds host-filtered reads, so these panels cannot establish absence of host competition.

- [Raw coverage and genes](/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/work/star_hostvirus/covmap_ebv_13ea776/VIRUS_NC_007605.1_coveragemap.raw.png)
- [Raw unique and other-virus tracks](/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/work/star_hostvirus/covmap_ebv_13ea776/VIRUS_NC_007605.1_coveragemap_competition.raw.png)
- [Stacked raw coverage](/exports/archive/hg-funcgenom-research/mdmanurung/ViralScan-reproducibility/data/runs/work/star_hostvirus/covmap_ebv_13ea776/VIRUS_NC_007605.1_coverage_stacked.raw.png)

The target table is an exact per-sample lookup and execution audit. It is not a replacement for an interpretive figure. Scientific adjudication stays pending.

## Resume checkpoint

Checkpoint 2026-11-08T18:30:39.861097+00:00: 25978767_0 RUNNING; tasks 1-8 remain pending. Task 0 extracted 26,978,706 target reads; raw competitive BAM and UMI-deduplicated FASTA exist. Final evidence summaries are not yet complete. See resume_checkpoint.json for scheduler state, live-use availability and file metadata.

## Automatic result collection

Automatic collection submitted as 25978902 (afterany:25978767, 1 CPU, 2G, 20 minutes). It reads summary files only, writes data/runs/round_2026-11-08_oom_retry/collection/, preserves every failed/missing row, and makes no scientific adjudication. Check collection/receipt.json after it finishes; native retry outputs and failed attempts remain unchanged.

Runnable check: `python analysis/round_2026-11-08/check_oom_collector.py`.

## G4 rebuild failure (diagnosis 2026-11-08, no resubmission)

Job 25954275 failed at `_list_ensembl_files` with `Connection refused`. At package pin `d01043c`, `fetch_host_cdna` lists the Ensembl cDNA and GTF directories over the network before consulting the cache, so the closed-port proxy of commit 8e821a4 blocks the run before any cache lookup. The pin also reads its cache from `~/.cache/viralscan/ensembl/human/<file>`, while the cached release-116 files sit one level down in `human/release-116/`. Those cached files are byte-identical to the frozen build's `build/host/*.gz`. The fix needs a user decision (recorded under PLAN `REF-04`); no job was resubmitted.

## G4 attempt 2 result (job 25979186, completed 2026-11-09)

Sequence outputs are byte-identical to the frozen cat42d build (`combined.fa`, `viral.fa`, mask table, not-indexed table, host cDNA GTF, both host input files). Annotation outputs are not: `combined.gtf`, `cdna.fa` and `panel.t2g` differ, with the same 2,343 sequences. The rebuild has 58 modelled-CDS exon rows against 47, 8 more cDNA records, and GTF comment lines the frozen file lacks. This fits the rebuild reading the current GTF corpus while the frozen build used earlier file versions. That cause is not yet confirmed by hash. G4 is not passed. `viral_panel.gtf` and `viral.fa.fai` were not produced by this recipe. Details and options are under PLAN `REF-04`.
