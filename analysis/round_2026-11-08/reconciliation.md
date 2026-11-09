# Round 2026-11-08 reconciliation (G4 sections only)

The KSHV OOM-retry sections of this file stay on `codex/reconcile-2026-11-08` and are not carried here.

## G4 rebuild failure (diagnosis 2026-11-08, no resubmission)

Job 25954275 failed at `_list_ensembl_files` with `Connection refused`. At package pin `d01043c`, `fetch_host_cdna` lists the Ensembl cDNA and GTF directories over the network before consulting the cache, so the closed-port proxy of commit 8e821a4 blocks the run before any cache lookup. The pin also reads its cache from `~/.cache/viralscan/ensembl/human/<file>`, while the cached release-116 files sit one level down in `human/release-116/`. Those cached files are byte-identical to the frozen build's `build/host/*.gz`. The fix needs a user decision (recorded under PLAN `REF-04`); no job was resubmitted.

## G4 attempt 2 result (job 25979186, completed 2026-11-09)

Sequence outputs are byte-identical to the frozen cat42d build (`combined.fa`, `viral.fa`, mask table, not-indexed table, host cDNA GTF, both host input files). Annotation outputs are not: `combined.gtf`, `cdna.fa` and `panel.t2g` differ, with the same 2,343 sequences. The rebuild has 58 modelled-CDS exon rows against 47, 8 more cDNA records, and GTF comment lines the frozen file lacks. This fits the rebuild reading the current GTF corpus while the frozen build used earlier file versions. That cause is not yet confirmed by hash. G4 is not passed. `viral_panel.gtf` and `viral.fa.fai` were not produced by this recipe. Details and options are under PLAN `REF-04`.
