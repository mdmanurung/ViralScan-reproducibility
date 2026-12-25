# G3 sign-off checklist (draft, prepared 2026-12-01, updated for DEV-051)

Nothing here is signed, frozen or merged. An agent prepared this file in autonomous mode. The user signs G3.
`freeze.holdout_execution_allowed` stays `false` and no agent sets it.

## Read this first

Two gates sit before the signature, and neither is done.

1. External review. `PLAN.md` ("G3 signing procedure", step 1) needs a clean round on the reviewed commit `R`: agent PASS and no open Major from Biomni. Round 16 agent review returned PASS with conditions at `e1e71109` (findings M1 to M3, m1, m2, m4); `DEV-046` fixes them. The Biomni round is still owed. Sending the packet is the user's grant (`mycelium-extra:plan-review` sends nothing without `send packet <digest>`).
2. The open user questions under "Decisions for you" below.

If both are settled, signing is one commit (see "The signature").

## What to read

Read in this order. About 40 minutes.

1. `analysis/v3_validation/g3_amendment_2026-11-04.md`. One table per revision: Changes, Values approved, DEV-038, DEV-039/040, the 2026-11-26 addendum (DEV-042), the 2026-12-01 addenda (DEV-044, DEV-045, DEV-046, DEV-047, DEV-048, DEV-049, DEV-050, DEV-051), Merge order.
2. `analysis/v3_validation/deviations.yaml`, records DEV-034 to DEV-051. Read `description`, `reason`, `outcome_triggered_justification` and `user_decision_needed` in each.
3. `analysis/v3_validation/protocol.yaml` at the changed paths only: `supported_scope.primary_allocation`, `harmonization.count_layers`, `defaults_selection.multimap_allocation`, `frozen_inputs.recorded_deviations`, the endpoint `count_layer` labels, `pre_freeze_runs` (new rows `PFR-17` to `PFR-23`).
4. `analysis/round_2026-11-09_infected_min2/infected_threshold_counts.png` (opened and inspected 2026-12-01; the bar labels match the `.tsv` and the DEV-045 text).

## What each record changes

| Record | PR | Change |
|---|---|---|
| DEV-034 | #35 | Comparators CMP-01..05; rows W10a/W10b dropped (98 to 86); translated search out of scope; COVID x213/x216 private; anellovirus stays claim-gating |
| DEV-035 | #35 | cat42d is the production reference; G4 = byte-identical rebuild plus D-list; REF-08/09 report at G5; 3.1 deferrals |
| DEV-036 | #35 | Factor levels and `seeds.generation` marked decided or `proposed_pending_user_signoff` (20260727005) |
| DEV-037 | #35 | EVID-06 external-evaluation set (five datasets plus reserve), no workflow rows |
| DEV-038 | #35 | Revision after review round 13 (`sci05_review_round13.yaml`) |
| DEV-039 | #35 | Set 3 chemistry check recorded as a pre-freeze deviation (PFR-16) |
| DEV-040 | #35 | Your decisions of 2026-11-04 applied: VIRTUS dropped (86 to 74 rows), GSE184257 gate waits for G3 and the EVID-06 freeze, "other virus" rule, strand fallback kept |
| DEV-041 | #35 | EVID06-OV-1 closed; unopened Set 3 chem outputs deleted |
| DEV-042 | #41 | `em-cell-af` joins the `multimap_allocation` grid (five levels) |
| DEV-043 | #41 | Corrects DEV-042 scoring endpoints and an unsourced EBV-2 figure (by `field_corrections`) |
| DEV-044 | #42 | Primary allocation becomes `host-conservative-em-cell-af`; evidence-X labels follow; grid gets a sixth level |
| DEV-045 | #45 | Records your 2026-11-09 decision: a detected infected cell needs at least 2 viral molecules |
| DEV-046 | #45 | Round 16 fixes: grid note text, the G5-winner replacement sentence, `PFR-17` exposure row, two DEV-045 corrections by `field_corrections` |
| DEV-047 | #45 | `PFR-18` exposure row: G5-EXPLORE-ALLOC-01, CMP-STAR2P-01 backend factorial, fetch-sra real-data checks (context-only libraries; no other change) |
| DEV-048 | #45 | `PFR-19` (KSHV round 2026-11-02 to 2026-11-04) and `PFR-20` (FUNC-NEW-01 functional runs, 2026-11-26 to 2026-11-27) exposure rows; OWNER OPEN holdout-registry check; no other change |
| DEV-049 | #45 | `PFR-19` evidence entries move from work-tree to location repo after PR 25 merged (`kshv_gse190558.md` hash changes to the PR 25 version); no other change |
| DEV-050 | #45 | `PFR-21` (round 2026-11-02 arms, splice realignment, DSR-02 backfill, TARGET-VERDICT-01; 2026-11-02 to 2026-11-04) and `PFR-22` (PARAM-CONSENSUS-01 sweeps and smoke simulation, 2026-11-27) exposure rows; `PFR-20` evidence entry moves to location repo; OWNER OPEN holdout-registry check of GSE351695 and seed 20261104; no other change |
| DEV-051 | #45 | `PFR-23` (G5-EXPLORE-ALLOC-02 allocation arms on the planted HSV-1 and KSHV libraries, 2026-12-02 to 2026-12-03) exposure row; protocol datasets `hsv1_srr8315713` and `kshv_gse190558`; no other change |

## Digests at the chain tip

Computed with the repo's own functions; `scripts/validate_v3_protocol.py` accepts them.

| Digest | Value |
|---|---|
| `harmonization.contract_sha256` | `5f5597e3df5436da7fc794d19fd4ce9c8e83719123f06ee6239f410288173e4e` |
| `harmonization.dependent_fields_sha256` | `ab6f98dfb42f6c811d1cb0d4ec500304daac0efef4ed09c067ececaf1c4f72e3` |
| `calibration.contract_sha256` | `983de63c04d0523b8c280d73d3337bf968af916ca38ca4a4a4c82fec370573f8` |
| `frozen_inputs.schema_sha256` | `9f33e6904a29bb42da816b8ac1e2f8f63cda92b72faa8dc6f7a96a4fbfc1e4c9` |
| `frozen_inputs.contract_sha256` | `af8b77a6aff9608496d7a12587d89f1594d399ed600b578a3005347e22201e7c` |
| `pre_freeze_runs.inventory_sha256` | `541134ab0f12947795cbf2f1017eef449824a3dbc8fe5951e5db5aeabb43537e` |
| `workflow_matrix.contract_sha256` | `66b2d0c5a0128db9e222c5208ed9100ba6a954bb047420ffa215dbd6ec5ef26c` |

DEV-045 moves only `frozen_inputs.contract_sha256` (a37f6857 to bd578350). DEV-046 moves `pre_freeze_runs.inventory_sha256` (8a5f724f to 42cb8256) and `frozen_inputs.contract_sha256` (bd578350 to e147ce81). DEV-047 moves the same two again (42cb8256 to be667b3d; e147ce81 to 1bb4d467). DEV-048 moves them a third time (be667b3d to 55d4528b; 1bb4d467 to 4d26b43f). DEV-049 moves them a fourth time (55d4528b to 281768b6; 4d26b43f to 4bd4fe21). DEV-050 moves them a fifth time (281768b6 to c78d0ebb; 4bd4fe21 to a6c7bb91). DEV-051 moves them a sixth time (c78d0ebb to 541134ab; a6c7bb91 to af8b77a6). The schema, harmonization, calibration and workflow_matrix digests are the same with or without DEV-045 to DEV-051, so package #275 needs no new schema line.

## Validation output

Run on each branch tip against the pinned package `3728a969` (3.0.0b1), exported to a scratch directory.

- `scripts/validate_v3_protocol.py --phase draft`: `valid` on all four tips.
- `scripts/check_ledger_append_only.py --revision origin/main`: append-only on the tip.
- Protocol, ledger, round 12, round 13, lock, git-sha, evidence-tier and code-honouring tests: 279 pass, 2 fail on each of #35, #42 and the DEV-045 tip. The two failures are `test_packaged_schema_matches_the_canonical_schema` and `test_both_schema_copies_are_identical_and_match_the_pin`. They fail by design until package #195 carries the tip schema.
- With the tip schema copied over the package copy (scratch only): `test_artifact_inventory.py`, `test_claim_registry.py` and those two schema tests, 24 pass.
- Inventory and claim-registry rows for protocol, ledger, schema, validator and tests are re-pinned on every branch (two chore commits each, as before).
- Not run: `test_page_is_current` (needs `docs/workflow_comparison.md` regenerated in the package), ruff, mypy, the full suite.

## Merge order

1. Merge PR #35 (`codex/g3-amend-2026-11-04`) into `main`. Retarget #41 to `main`.
2. Merge PR #41. Retarget #42 to `main`.
3. Merge PR #42. Retarget the DEV-045 PR to `main`.
4. Merge the DEV-045 PR.
5. Package repo: make `src/viralscan/schemas/v3/validation_protocol.schema.json` a byte copy of the repro `schemas/v3/validation_protocol.schema.json` (PR #195), regenerate `docs/workflow_comparison.md`, then merge. Package #275 then adds nothing new to the schema. If you keep #275, it must carry the two digest lines below.
6. Repro: move `provenance/PACKAGE_BASE_SHA` to the package commit from step 5 and re-pin. The pin `3728a969` (3.0.0b1) lacks `host-conservative-em-cell-af`, so `PACKAGE_BASE_SHA` must move to a package `main` commit that has it (package `main` `6b6ede32` or later; package PR #275 carries the matching schema), with or before the signing commit, and the sidecar must record that commit.

Squash-merging a stacked PR rewrites its SHAs. The re-pin commits name content commits, so re-run the re-pin after the last merge if you squash.

Package #275 must pin, in `src/viralscan/schemas/v3/validation_protocol.schema.json`:

- line 663: `"contract_sha256": {"const": "5f5597e3df5436da7fc794d19fd4ce9c8e83719123f06ee6239f410288173e4e"},`
- line 664: `"dependent_fields_sha256": {"const": "ab6f98dfb42f6c811d1cb0d4ec500304daac0efef4ed09c067ececaf1c4f72e3"},`

Today #275 carries `16e464a6...` and `77238132...` on those lines, which match neither main nor the tip. Its three allocation constants (lines 212, 944, 996) already equal the tip. #275 also sits behind package `main`, so rebase it before merging.

## The signature

The user signs by making the signing commit; agents never do. The procedure is `PLAN.md`, "G3 signing procedure" (line 3276 at this tip).

1. Branch off `origin/main` after the merges above. That commit is `R`.
2. Edit only the paths in `scripts/check_g3_diff.py` `ALLOWED_PROTOCOL_PATHS`: factor levels and status, `seeds.generation`, the five section `status`, `frozen_at` and `contract_sha256`, `planned_freeze_sections.*.status`, `freeze.freeze_manifest` and `freeze.frozen_at`, `pre_freeze_runs.inventory`, `frozen_inputs.contract_sha256` and `recorded_deviations`, and the three resolved training blockers.
3. Write `analysis/v3_validation/freeze_sidecar.yaml`: `protocol_file_sha256` over the committed protocol bytes, reviewer identities and findings, `R`, the explore-ledger sha256, and the sign-off sentence and date in the user's words. Name it in `freeze.freeze_manifest`.
4. Run and record in the commit body: `python scripts/check_g3_diff.py R HEAD`; `python scripts/check_ledger_append_only.py --revision R`; `cmp` of the two schema copies; `validate_v3_protocol.py` (draft valid, `--phase training` still fails closed); the inventory and registry validators; ruff, mypy, the full suite.
5. Leave top-level `status: draft`, `training_execution_allowed: false`, `holdout_execution_allowed: false` and `thresholds_sha256`/`training_results_sha256` null.

## Decisions for you

- Confirm `host-conservative-em-cell-af` is a sixth level of the `multimap_allocation` grid. Your 2026-12-01 decision named the default, not the grid.
- Confirm or reverse the M2 decision (DEV-046): the G5 `defaults_selection` winner for `multimap_allocation` replaces `supported_scope.primary_allocation` (and the endpoint `count_layer` labels) through a ledgered amendment before DEF-FREEZE-01. Ties follow the existing tie-breaker unchanged (`conservative_direction` `host-conservative`). I decided it under your 2026-12-01 autonomous-release directive; it keeps the frozen tie rule.
- `PFR-17` (DEV-046) now inventories the seen-library runs of 2026-11-09 to 2026-12-01, outcome-generating, with HPV16 GSE189670 named as unregistered. Keep it or decline it. DEV-042 and DEV-044 keep `outcome_triggered: false` because those libraries are context-only.
- `PFR-18` (DEV-047) inventories the 2026-12-01 to 2026-12-02 development runs (allocation comparison, backend factorial, fetch-sra checks), all on context-only libraries. Keep it or decline it. The two note entries are location `repo` (PR 46 and PR 47 merged; sha256 re-hashed 2026-12-02, unchanged).
- `PFR-19` (DEV-048) inventories the 2026-11-02 to 2026-11-04 KSHV runs (GSE190558 GSM5725695 to GSM5725698, GSE154900 GSM4682311; programmes, `_r2` reruns, veto fit and training gate), both datasets context-only. PR 25 merged to main (`7e4341fc`), so DEV-049 records its six evidence entries as location repo with sha256 re-hashed from main; `kshv_gse190558.md` changed from the veto-tip hash to the PR 25 version. Keep it or decline it.
- `PFR-20` (DEV-048) inventories the FUNC-NEW-01 functional runs of 2026-11-26 to 2026-11-27 on GSE351695, GSE230239 and GSE154900 (GSM4682311/12). GSE351695 and GSE230239 are not protocol datasets (listed under `other_datasets`; no result informs a protocol decision). **OWNER OPEN: the owner-only holdout registry (EVID-06, GSE336913, Set 3) was not checked against these accessions by the agent. You must confirm before signing.** The `scripts/fetch_10x_library.sh` entry is location repo since DEV-050 (repro PR 50 merged; hash unchanged). DEV-050 also re-hashes the `PFR-17` entry `scripts/functional_check_b1.sh` to the main version (`2b18604c`); PR 50 edited it after DEV-046.
- `PFR-21` (DEV-050) inventories the 2026-11-02 to 2026-11-04 development runs on the context-only libraries `ebv_srr12682296`, `hhv6b_srr20710641`, `hsv1_srr8315713`, `kshv_gse190558` and `kshv_ebv_gse154900`: round 2026-11-02 standard arms (package `de55424`, cat42d), the 2026-11-03 splice realignment, the DSR-02 backfill (25953813) and TARGET-VERDICT-01 (`viralscan evidence --splice`, package `13ea776`, jobs 25957773 to 25957775). HPV16 GSE189670, HNSCC GSE164690 and tonsil ERR13027027 are listed under `other_datasets`. **OWNER OPEN: confirm seed 20261104 (TARGET-VERDICT-01).** Keep the row or decline it.
- `PFR-22` (DEV-050) inventories PARAM-CONSENSUS-01 (2026-11-27, explore, no default chosen): the alevin-fry sweep 26153219, the multimap sweep 26153220 (void) on EBV SRR12682296, and the smoke simulation (seed 123; jobs 26153284, 26153287, 26153670) planting held-out EBV genomes into GSE351695 GSM10139029. **OWNER OPEN: the holdout-registry check of GSE351695 (same item as `PFR-20`) was not done by the agent.** Keep the row or decline it.
- `PFR-23` (DEV-051) inventories G5-EXPLORE-ALLOC-02 (2026-12-02 to 2026-12-03, explore, nothing feeds a G5 choice): eight multimap arms on the planted HSV-1 SRR8315713 and KSHV GSM5725695 to GSM5725698 libraries and their twins, pooled with the EBV result in `PFR-18`. It names `hsv1_srr8315713` and `kshv_gse190558` (context-only, none pending). Confirm that these libraries are those context-only datasets under the `scored_dataset_rule`, and keep the row or decline it. The draft text named `PFR-16` for the EBV result; that is `PFR-18`.
- DEV-045: resolve the HPV16 arm provenance against `DSR-03` and the HHV-6B denominator (482 called barcodes in the table, 11 in another count) before quoting those counts.
- Open design items stay open: `sibling-weighted`, EBV-1/EBV-2 in `sibling_virus_pairs`, an abundance-ratio factor, objective weights (plan rows T4, T5, T8).

## Agent decisions (autonomous mode), flagged for your read

1. **DEV-045 belongs in the chain, with no protocol text change.** The protocol does not encode `infected_min_molecules`. D4 and D5 score the probable-tier call `m(c,v) >= M`, with `M` on the grid {1, 2, 3, 5, 10}, and the package tier code (`evidence_tiers.py` in 3728a969) does not read that setting. It feeds only the run-level infected-cell summary (detection, enrichment, UMAP). So the record declares your decision and its provenance and edits no endpoint. It is not an endpoint change, so I did not set `outcome_triggered`. Alternative: edit D4/D5 to name the rule. I did not, because the scored call does not use it.
2. **Number and order.** #41 keeps DEV-042. The infected-cell record is DEV-045 and sits after DEV-044, because the ledger is append-only and DEV-043/044 exist. Its date is 2026-12-01 (record date); the decision date 2026-11-09 is in the text.
3. **Counts are descriptive.** The DEV-045 counts come from finished runs under the allocation each run used. The hybrid primary arm of DEV-044 can change fractional molecule totals, so the counts are no prediction for G5. The record says so.
4. **Re-pin.** I dropped the old chore re-pin commits during the rebase (they conflicted with main's re-pin to 3.0.0b1) and re-pinned the protocol-related rows once per branch with a text-level script. The hashes at #35 equal the original author's.
5. **Round 16 fixes (DEV-046).** M1 to M3, m1, m2 and m4 are fixed in one new record. The M2 sentence is my decision, flagged above. HPV16 GSE189670 is unregistered, so I marked `PFR-17` outcome-generating, as `outcome_generating_run` says for an unregistered dataset whose result informed a decision (DEV-045).

## After the signature

G3 freezes the six sections, factors and sidecar only. The holdout stays off: `freeze.holdout_execution_allowed` stays `false` until the frozen G5 run, which needs the G4 reference freeze, the REL-03, REF-09, VAL-09 and `data_hashes` blockers closed, and the later ledgered top-level status flip (two-step freeze, UC-I4). G5 then scores the six allocation levels on training planted truth, and the holdout runs once (`holdout_evaluations_allowed: 1`).
