# G3 amendment draft, 2026-11-04

Status: draft for the next independent review round and the user's sign-off. Nothing freezes.
Protocol 0.3.0 becomes 0.4.0. Top-level `status` stays `draft`. No section status, factor status,
`freeze.*` or execution flag moves. Ledger records: `DEV-034` to `DEV-041` in `deviations.yaml`
(`DEV-034` to `DEV-037` the draft, `DEV-038` review round 13, `DEV-039` a pre-freeze deviation, `DEV-040` the user decisions of 2026-11-04, `DEV-041` the closing of `EVID06-OV-1` and the deletion of the unopened chem outputs).
Decision source "Q<n>" means user decision Q<n>, 2026-11-04.

## Changes

| Section | Old | New | Source | Record |
|---|---|---|---|---|
| `workflow_matrix.workflows` | W10a, W10b (ViralScan 2.2.0 native and matched, 12 rows) | removed | Q6 | DEV-034 |
| `workflow_matrix.expected_row_count` | 98 | 86 | Q6 | DEV-034 |
| `workflow_matrix.predecessor_*` (layer, comparable axes, incomparable-axes rule) | scored 2.2.0 comparison on `counts_original` | removed; `predecessor_comparison_rule` says 2.2.0 is not a comparator | Q6 | DEV-034 |
| `workflow_matrix.excluded_workflows` | `X_kallisto_two_step` | adds `X_viralscan_2_2_0_head_to_head`, `X_translated_protein_search` | Q6, Q7 | DEV-034 |
| `references` | `legacy_v2_native_panel` | removed (no row uses it) | Q6 | DEV-034 |
| `execution_readiness` blocker `tool_environments` | lists `viralscan-2.2.0` | drops it (the validator ties this text to the comparator tools) | Q6 | DEV-034 |
| `exclusions` | X1 to X5 | adds `X6_translated_search`: experimental, never changes `detected`, tier or any endpoint | Q7 | DEV-034 |
| `exclusions` `X3_legacy_or_private` | private clinical results need ethics documentation | adds: in-house COVID x213 and x216 (DSR-04) are a private negative control only, never in public results | Q14 | DEV-034 |
| `datasets` `anellovirus_orthogonal_positive` | claim-gating, screening support only without it | wording restates Q17: no anellovirus detection claim without an orthogonally confirmed positive | Q17 | DEV-034 |
| `protocol_version` | 0.3.0 | 0.4.0 (re-derives stage seeds; none used yet) | whole amendment | DEV-034 |
| `references.curated_human_virus` purpose and index asset | cat42d "stays a candidate until the G4 freeze"; index locator null | cat42d is the v3 production reference; locator `data/references/panel_builds/viral_ref_cat42d`; no hash until the G4 rebuild | Q9, Q16 | DEV-035 |
| `execution_readiness` blocker `production_reference` | "reference, D-list and calibrated safeguards pending" (task REF-09) | G4 = byte-identical rebuild of cat42d plus the GRCh38 D-list (task REF-04); REF-08 and REF-09 run in the truth panel training arm and report at G5 | Q9, Q16 (supersedes Q71) | DEV-035 |
| `principal_risks` | existing items | adds a frozen-panel item: HPV-11, ANELLO-13 and CAT-08 go to 3.1 | Q16 | DEV-035 |
| `factors[viral_abundance]` `pending_reason` | "Proposed by DEF-00" | cites the user decision VAL-01 D3 (levels 1, 3, 10, 30, 100, 300, 1000 unchanged) | VAL-01 D3, 2026-10-05 | DEV-036 |
| `factors[sibling_virus_similarity]` `pending_reason` | "Proposed by DEF-00" | cites VAL-01 D2 | VAL-01 D2, 2026-10-05 | DEV-036 |
| `factors` infected_cell_fraction, host_virus_homology, low_complexity, pcr_duplication, cb_umi_collisions, ambient_index_hopping | "Proposed by DEF-00; frozen at G3" | levels unchanged; `pending_reason` marks `proposed_pending_user_signoff` with a rationale | none recorded; for the user to sign | DEV-036 |
| `seeds.generation` `pending_reason` | no proposal | proposes 20260727005 (`proposed_pending_user_signoff`); `value` stays null | none recorded; for the user to sign | DEV-036 |
| `datasets` | 14 rows | adds `evid06_gse182227`, `evid06_gse166766`, `evid06_gse268542`, `evid06_gse120926`, `evid06_gse184257` and reserve `evid06_gse139324_reserve`: external-evaluation, contextual, no workflow row, assets pending until the verdict code and thresholds are frozen | Q18 to Q20 | DEV-037 |
| `harmonization` digests, schema consts, `frozen_inputs` | `contract_sha256` 16e464a6, `dependent_fields_sha256` 77238132 | 5db74530 and c8c024d6 (the dependent-fields digest covers the dataset list and exclusions); schema consts and `schema_sha256` follow; `frozen_inputs.contract_sha256` e3ad3698 | consequence of the above | DEV-034, DEV-037 |

Also changed outside the protocol: `scripts/gen_workflow_comparison.py` footer (no 2.2.0 rows),
three tests that asserted 2.2.0 is a comparator, and new tests for the items above.

## Values approved by the user (2026-11-04)

The user approved `seeds.generation` and every factor level below on 2026-11-04 (`DEV-040`). Status stays `pending` and the value stays
`null`; the formal G3 sign-off follows the round-14 external review and is not given here.

| Field | Approved value | Rationale |
|---|---|---|
| `seeds.generation` | 20260727005 | Next integer in the 20260727 series after `seeds.bootstrap`; distinct from every stage seed; the generator is Python, so the R integer limit of Q154 does not apply |
| `host_virus_homology` | none, repeat_homology | REF-07 found the homology 98.8 percent low-complexity (F-023); 89 clusters, 70 training and 19 holdout, assigned whole |
| `infected_cell_fraction` | 0.01, 0.04, 0.15 | 20, 80 and 300 designated cells of 2,000 |
| `low_complexity` | 0, 0.01, 0.05 | brackets the measured artefact classes |
| `pcr_duplication` | 2, 5, 10 | low to heavy duplication at 25,000 reads per cell |
| `cb_umi_collisions` | 0, 0.005, 0.02 | collision fraction of viral molecules |
| `ambient_index_hopping` | 0, 0.01, 0.05 | relocated fraction per virus |

## Revision after review round 13 (DEV-038)

Both reviewers returned does-not-pass (`sci05_review_round13.yaml`). Only `frozen_inputs` moves; the schema is unchanged.

| Finding | Change |
|---|---|
| R13-F1, F1, F2 | GSE184257 gate (KSHV latent-veto against total KSHV molecules) is viral-state, so outcome-generating. It waits for G3 clearance and the EVID-06 freeze; results cannot change EVID-06 rules, labels or exclusions. `proposed_pending_user_signoff`: it reverses Q3 "Set 3 now" in favour of Q19 |
| F1 (global rule) | Acquisition and hashing may precede the freeze for any dataset; no run that yields a call, count, tier, label or verdict precedes it. Set 3 (GSM6249889-92) was downloaded 2026-11-04, hashes recorded, no run |
| F3 | "Other virus" splits into unexpected-but-plausible, endogenous or integrated, and technical artefact |
| F4 | GSE139324 reserve re-scoped as HPV specificity substrate (CD45-sorted cells hold no tumour-cell HPV; cannot test sensitivity) |
| F5 | GSE120926 non-malignant libraries: "EBV status unverified", out of the negative tally |
| F6, F7, F9, F14 | KSHV truth is reporter based (cat42d KSHV accession unconfirmed; catalog lists NC_009333.1, paper used GQ994935.1); per-library reporting, no pooling; per-library chemistry and 5-prime strand calibration; cat42d is production pending G4 hashes |
| R13-F2 | `seeds.generation` consumer contract: production mode must consume or enforce the signed value; stale wording removed |

For the user only, not adopted: F8 (hold one virus or chemistry out of tuning), F10 (depth, strain divergence, foreign-virus ambient, co-infection), F11 (2.2.0 concordance), F12 (VIRTUS registry), F13 (record base 69abcc6 as the authoritative before-state).

## Open points for the user

- Closed 2026-11-04 (user decision, `DEV-041`): `EVID06-OV-1`. Step 2 "flagged as endogenous or integrated" means the `eve_or_integration_like_hotspot` row of
  `interpretation_flags.tsv` has `status` `flagged`, or `host_viral_ambig_fraction` in `viral_summary.tsv` (host-virus mixed molecules over unique viral plus
  mixed molecules) is at least 0.5. Step 3 "orthogonal support" means an independent assay, or the study's own report, naming that virus in that sample;
  another computational call on the same reads does not count. The step order stays as `DEV-040` proposed. No other threshold was added.
- Closed 2026-11-04 (user decision, `DEV-041`): the four unopened Set 3 chem outputs (`DEV-039`) were deleted unopened. The check reruns after the EVID-06 freeze.
- Decided 2026-11-04 (no longer open): VIRTUS is dropped; the EVID-06 bar on accuracy-type claims stays; the GSE184257 gate ordering is approved.
- The E1 acceptance text still lists `viralscan-2.2.0` among tools that declare no invariant. It is left alone (endpoints sit under the dependent-fields digest) and stays true.

## Revision after the user's decisions of 2026-11-04 (DEV-039, DEV-040)

The user approved the 20 recommendations of the afternoon grill. G3 is not signed; the formal sign-off follows round 14.

| Item | Change | Record |
|---|---|---|
| GSE184257 gate ordering | `proposed_pending_user_signoff` becomes user-approved: the gate runs after G3 clearance and the EVID-06 freeze (replaces Q3 "Set 3 now") | DEV-040 |
| Pre-freeze rule | Before the EVID-06 freeze only acquisition and content hashing are allowed. Dataset text that placed the chemistry check before the outcome run now places it after the freeze | DEV-040 |
| Deviation | `check-chemistry` job 25956713 ran on GSM6249889-92 on 2026-11-04, 13:27-13:31, before the rule. It reports barcode geometry only (no call, count, tier, label or verdict). Four 67-byte outputs under `data/runs/round_2026-11-04_veto/chem/` were opened by nobody and were deleted unopened on 2026-11-04 by user decision (`DEV-041`); the check reruns after the EVID-06 freeze. Inventory row `PFR-16` | DEV-039, DEV-041 |
| Other-virus rule | Three classes user-approved. The class assignment is now an ordered text in the five EVID-06 datasets (study report, then endogenous or integrated flag, then orthogonal support, then artefact; only the artefact is a disagreement). The tests for steps 2 and 3 were open item `EVID06-OV-1`, closed by `DEV-041` (see the open points above) | DEV-040, DEV-041 |
| VIRTUS | Dropped from v3, possible 3.1: rows W9a and W9b (12), reference `virtus_native_panel`, the VIRTUS prose, the blocker text and the E1 list. `X_virtus` joins `excluded_workflows`. `expected_row_count` 86 becomes 74 | DEV-040 |
| `seeds.generation`, factor levels | User-approved (see the table above) | DEV-040 |
| Strand fallback | Kept. A per-chemistry strand default may only enter by a later ledgered amendment before the freeze | DEV-040 |
| EVID-06 | The bar on accuracy-type claims stays | DEV-040 |
| Digests | `workflow_matrix` 29aaf47c to 66b2d0c5. Because `supported_scope` and `endpoints` changed, `harmonization.dependent_fields_sha256` c8c024d6 to 9b294410 and `contract_sha256` 5db74530 to a44536df; the schema consts and `frozen_inputs.schema_sha256` follow | DEV-040 |

## Addendum 2026-11-26: em-cell-af joins the allocation grid (DEV-042, DRAFT)

User decision 2026-11-26: `em-cell-af` joins the G5 `multimap_allocation` grid through a deviation row before G3 sign-off. Nothing is signed or frozen.

| Item | Change | Record |
|---|---|---|
| Grid | `multimap_allocation` becomes `[host-conservative, unique-weighted, em-global, em-cell, em-cell-af]` | DEV-042 |
| Scoring | Training planted strata only, by the registered `multimap_allocation` objective (weighted allocation L1 error per index kind); no per-stratum endpoint is registered. The D25, D13, D24, D3 and D5 endpoints named in the original DEV-042 text are withdrawn (DEV-043); E1 count invariants and `docs/v3_counting_contract.md` still apply | DEV-042, DEV-043 |
| Determinism | EM is deterministic; no seed | DEV-042 |
| Unchanged | Objective; tie-breaker; seeds; hard constraint R2.3; `holdout_evaluations_allowed: 1`; schema constants. DEV-042 left the default `host-conservative`; DEV-044 changed it (next addendum) | DEV-042, DEV-044 |
| Label | Motivated by seen library EBV SRR12682296 (explore, seen data, not evidence; R2.2) | DEV-042 |
| Digests | `frozen_inputs.contract_sha256` 2d2dc15f to 0016e18d | DEV-042 |

Open for the user: sign DEV-042; the package `codex/em-cell-af` contract amendment must merge first (protocol A3); alevin-fry citation unchecked `[AUTHOR CHECK]`;
`sibling-weighted`, the EBV-1/EBV-2 pair, an abundance-ratio factor and the objective weights stay undecided; the 2026-11-26 runs on seen libraries are not in `pre_freeze_runs.inventory`.

## Addendum 2026-12-01: primary allocation host-conservative-em-cell-af (DEV-044, DRAFT)

User decision 2026-12-01 ("amend protocol"): the package default multimap method is `host-conservative-em-cell-af`; the protocol follows through a deviation row before G3 sign-off. Nothing is signed or frozen.

| Item | Change | Record |
|---|---|---|
| Primary allocation | `supported_scope.primary_allocation` and both `allocation_method` fields: `host-conservative` to `host-conservative-em-cell-af` | DEV-044 |
| Labels | `viralscan-product-evidence-X-host-conservative*` count_layer labels gain `-em-cell-af` | DEV-044 |
| Grid | `multimap_allocation` adds `host-conservative-em-cell-af` as a sixth level (user to confirm) | DEV-044 |
| Unchanged | Objective, tie-breaker, seeds, H5 and E6 wording, `holdout_execution_allowed: false` | DEV-044 |
| Digests | `harmonization.contract_sha256` a44536df to 5f5597e3; `dependent_fields_sha256` 9b294410 to ab6f98df; `frozen_inputs.contract_sha256` 80c83417 to a37f6857; schema constants and `schema_sha256` follow | DEV-044 |

Seen-library numbers (EBV SRR12682296, context-only; unsupported: no inspected figure): EBV-2 share 16.1 % host-conservative, 4.1 % em-cell-af, 2.6 % simpleaf parsimony-em. They motivate the default and support no accuracy claim.

## Addendum 2026-12-01: infected-cell rule (DEV-045, DRAFT)

User decision of 2026-11-09, recorded now: a detected infected cell requires at least 2 viral molecules (`infected_min_molecules` 1 to 2 in the package). The protocol does not encode this setting: D4 and D5 score the probable-tier call (`m(c,v) >= M`, `M` on the grid {1, 2, 3, 5, 10}), not the run-level infected-cell summary. Only `frozen_inputs.recorded_deviations` gains `DEV-045`; `frozen_inputs.contract_sha256` moves a37f6857 to bd578350. No other digest moves. Measurement: `analysis/round_2026-11-09_infected_min2/` (descriptive, development data, no accuracy claim). Agent decision (autonomous mode): no D4 or D5 text change; the user confirms.

## Addendum 2026-12-01: round 16 review fixes (DEV-046, DRAFT)

Independent review round 16 (PASS with conditions, at `e1e71109`) found stale text and two gaps. Nothing is signed or frozen.

| Item | Change | Record |
|---|---|---|
| Grid note | The `multimap_allocation` note now says DEV-044 made `host-conservative-em-cell-af` the primary allocation and sixth grid level (it said the default stays `host-conservative` until G5) | DEV-046 (M1) |
| G5 winner | One sentence: the G5 `defaults_selection` winner for `multimap_allocation` replaces `supported_scope.primary_allocation` (and the endpoint `count_layer` labels) through a ledgered amendment before DEF-FREEZE-01; ties follow the existing tie-breaker (`conservative_direction` `host-conservative`). Agent decision under the 2026-12-01 autonomous-release directive; you may reverse it at sign-off | DEV-046 (M2) |
| Exposure | `pre_freeze_runs.inventory` gains `PFR-17` (2026-11-09 to 2026-12-01): the infected-label read behind DEV-045, the 2026-11-26 comparison and functional runs, the 2026-12-01 backend factorial (explore only) and the HPV16 GSE189670 libraries. HPV16 GSE189670 is unregistered, so the context-only exemption does not cover it; the row is outcome-generating | DEV-046 (M3) |
| DEV-045 text | By `field_corrections`: the description named DEV-042 for DEV-045; `infected_min_molecules` is already 2.0 in the pin `3728a969` (`defaults.py:45`), so the change predates the record; the justification now states the dataset roles that were checked | DEV-046 (m1, m2) |
| Digests | `pre_freeze_runs.inventory_sha256` 8a5f724f to 42cb8256; `frozen_inputs.contract_sha256` bd578350 to e147ce81. Harmonization, calibration, schema and workflow_matrix digests do not move | DEV-046 |

## Addendum 2026-12-02: exposure row PFR-18 (DEV-047, DRAFT)

Adds `pre_freeze_runs` row `PFR-18` (outcome-generating, 2026-12-01 to 2026-12-02) for three development runs on context-only libraries: the G5-EXPLORE-ALLOC-01 allocation comparison on planted EBV SRR12682296 (repro PR 46), the CMP-STAR2P-01 backend factorial on EBV SRR12682296, HHV-6B SRR20710641 and KSHV GSM5725695 (repro PR 47), and fetch-sra checks on EBV SRR12682296 and HHV-6B SRR20710641. Nothing feeds a G5 choice. The two notes are tracked files (PR 46 and PR 47 merged) and are recorded as location repo with sha256 re-hashed on 2026-12-02. Digests: `pre_freeze_runs.inventory_sha256` 42cb8256 to be667b3d; `frozen_inputs.contract_sha256` e147ce81 to 1bb4d467. Nothing else moves. Not signed.

## Addendum 2026-12-02 (2): exposure rows PFR-19 and PFR-20 (DEV-048, DRAFT)

Adds `pre_freeze_runs` rows `PFR-19` (outcome-generating, 2026-11-02 to 2026-11-04: KSHV GSE190558 GSM5725695 to GSM5725698 and GSE154900 GSM4682311 on package de55424 and 5b419d4; arms, `_r2` reruns, programmes, DSR-02 `_r2` rows, mixed-cell diagnosis, veto fit and training gate) and `PFR-20` (2026-11-26 to 2026-11-27: FUNC-NEW-01 fetch and run on GSE351695, GSE230239 and GSE154900, repro commits 31c42136 and 5fa44a77, package bce1abb). Both protocol datasets are context-only. GSE351695 and GSE230239 are not protocol datasets and sit under `other_datasets`; no result informs a protocol decision. The `PFR-19` pre-registration (30d86ec4) and gate addendum (6d6ac903) predate any GSE184257 run. Evidence is on unmerged branches, so it is work-tree with sha256 at the branch tips; re-hash after merge. OWNER OPEN: the owner-only holdout registry (EVID-06, GSE336913, Set 3) was not checked against the `PFR-20` accessions by the agent. Digests: `pre_freeze_runs.inventory_sha256` be667b3d to 55d4528b; `frozen_inputs.contract_sha256` 1bb4d467 to 4d26b43f. Nothing else moves. Not signed.

## Addendum 2026-12-02 (3): PFR-19 evidence moves to location repo (DEV-049, DRAFT)

Repro PR 25 merged to main on 2026-12-02 (`7e4341fc`, squash; it carried the `lane-r2-veto-strand` commits). DEV-049 moves the six `PFR-19` evidence entries from work-tree to location repo, with sha256 re-hashed from the files on main (veto prereg, gate addendum, the two KSHV notes, `kshv_summary_5b419d4.tsv`, `scripts/kshv_veto_training_gate.py`). Five hashes equal the DEV-048 values. `kshv_gse190558.md` changes from `4f755fee` (veto-branch tip) to `543aa8d3` (the PR 25 version now on main). The held-out scripts that arrived with the veto branch are files only; none was submitted or run, and no GSE184257, EVID-06, GSE336913 or Set 3 data was touched. `PFR-20` is unchanged. Digests: `pre_freeze_runs.inventory_sha256` 55d4528b to 281768b6; `frozen_inputs.contract_sha256` 4d26b43f to 4bd4fe21. Nothing else moves. Not signed.

## Addendum 2026-12-02 (4): PFR-21 and PFR-22 exposure rows, PFR-20 evidence moves to location repo (DEV-050, DRAFT)

DEV-050 adds `pre_freeze_runs` rows `PFR-21` (outcome-generating, 2026-11-02 to 2026-11-04: round 2026-11-02 standard arms `combined_off`, `combined_artefact` and `twostep` on package `de55424` with cat42d, the 2026-11-03 splice realignment, the DSR-02 backfill 25953813, and TARGET-VERDICT-01 `viralscan evidence --splice` on package `13ea776`, jobs 25957773 to 25957775, GSM5725696 on a 20,000-molecule subset) and `PFR-22` (2026-11-27: PARAM-CONSENSUS-01 alevin-fry sweep 26153219, multimap sweep 26153220 (void) and the smoke simulation, jobs 26153284, 26153287, 26153670). `PFR-21` names the protocol datasets `ebv_srr12682296`, `hhv6b_srr20710641`, `hsv1_srr8315713`, `kshv_gse190558` and `kshv_ebv_gse154900` (all context-only, none pending) and lists HPV16 GSE189670, HNSCC GSE164690 and tonsil ERR13027027 under `other_datasets`. `PFR-22` names `ebv_srr12682296` and lists GSE351695 GSM10139029 under `other_datasets`. The single `PFR-20` evidence entry (`scripts/fetch_10x_library.sh`) moves from work-tree to location repo after repro PR 50 merged; its hash is unchanged. The `PFR-17` evidence entry `scripts/functional_check_b1.sh` is re-hashed to the main version (`c682f1e3` to `2b18604c`; PR 50 edited the script after DEV-046), because the merge of main made it fail verification. Evidence for the new rows is tracked on main, with sha256 from those files. OWNER OPEN: seed 20261104 of TARGET-VERDICT-01 needs the owner's confirmation, and the owner-only holdout registry (EVID-06, GSE336913, Set 3) was not checked against GSE351695. No scored, pending or protected dataset was read and no job was run. Digests: `pre_freeze_runs.inventory_sha256` 281768b6 to c78d0ebb; `frozen_inputs.contract_sha256` 4bd4fe21 to a6c7bb91. Nothing else moves. Not signed.

## Addendum 2026-12-03 (5): PFR-23 exposure row (DEV-051, DRAFT)

DEV-051 adds one `pre_freeze_runs` row, `PFR-23` (outcome-generating, 2026-12-02 to 2026-12-03): the G5-EXPLORE-ALLOC-02 allocation-method comparison (explore / development, nothing feeds a G5 choice). Eight multimap arms re-ran on the existing planted HSV-1 SRR8315713 and KSHV GSM5725695 to GSM5725698 libraries and their unplanted twins (DSR round 2c, package `6b6ede32`, cat42d), pooled with the G5-EXPLORE-ALLOC-01 EBV result that `PFR-18` already inventories. `PFR-23` names the protocol datasets `hsv1_srr8315713` and `kshv_gse190558` (both context-only, none pending; roles checked 2026-12-03); no EBV run was made, so `ebv_srr12682296` is not listed. Evidence is the note `analysis/round_2026-12-03_g5explore_allocation02.md` and its 80-row `explore_ledger.tsv`, both tracked on main (repro PR 56), with sha256 from those files. The draft text in `PFR_ROW_DRAFT.md` cited `PFR-16` for the EBV result and left `protocol_datasets` empty; both are corrected here (`PFR-16` is the Set 3 check-chemistry row). No earlier evidence entry needed a re-hash after merging main. No scored, pending or protected dataset was read, no job was run, no execution flag or `analysis_role` changed. Digests: `pre_freeze_runs.inventory_sha256` c78d0ebb to 541134ab; `frozen_inputs.contract_sha256` a6c7bb91 to af8b77a6. Nothing else moves. Not signed.

## Merge order

The schema constants changed (twice: `DEV-037`, then `DEV-040`), so the packaged copy `src/viralscan/schemas/v3/validation_protocol.schema.json` in the package repo
must become a byte copy of `schemas/v3/validation_protocol.schema.json` here, and `docs/workflow_comparison.md` there must be
regenerated (`python scripts/gen_workflow_comparison.py` with `VIRALSCAN_PKG` pointing at the package checkout). Then move
`provenance/PACKAGE_BASE_SHA`. Until then `test_packaged_schema_matches_the_canonical_schema`,
`test_both_schema_copies_are_identical_and_match_the_pin` and `test_page_is_current` fail by design.
`scripts/check_g3_diff.py` does not apply to this amendment: its allowlist is for the signing commit, which this is not.
