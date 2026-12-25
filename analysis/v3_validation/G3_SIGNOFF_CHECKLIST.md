# G3 sign-off checklist (draft, updated 2026-12-25 through DEV-054)

Nothing here is signed, frozen or merged. An agent prepared this file. The user signs G3.
`freeze.holdout_execution_allowed` stays `false` and no agent sets it.

## Read this first

Two gates sit before the signature, and neither is done.

1. External review. `PLAN.md` ("G3 signing procedure", step 1) needs a clean round on the reviewed commit `R`: agent PASS and no open Major from Biomni. Round 16 agent review returned PASS with conditions at `e1e71109` (fixed by `DEV-046`). An independent read-only adversarial audit of `main` `9be04243` (not Biomni) flagged findings F1 to F11; `DEV-054` resolves the technical pre-`R` findings (F1, F2, F3 full hash, F5, F6, F8, F9). The Biomni round on commit `R` is still owed (or requires explicit owner waiver).
2. The open owner-only items under "Decisions for you" below.

If both are settled, signing is one commit (see "The signature").

## What to read

Read in this order. About 40 minutes.

1. `analysis/v3_validation/g3_amendment_2026-11-04.md`. One table per revision: Changes, Values approved, DEV-038, DEV-039/040, the 2026-11-26 addendum (DEV-042), the 2026-12-01 addenda (DEV-044 to DEV-051), Merge order.
2. `analysis/v3_validation/deviations.yaml`, records DEV-034 to DEV-054. Read `description`, `reason`, `outcome_triggered_justification`, `field_corrections` and `user_decision_needed` in each.
3. `analysis/v3_validation/protocol.yaml` at the changed paths: `supported_scope.primary_allocation`, `harmonization.count_layers`, `defaults_selection.multimap_allocation`, `references[curated_human_virus]`, `datasets[evid06_gse184257].source`, `execution_readiness.training_blockers[production_reference]`, `execution_readiness.training_blockers[independent_review_round_2]`, `principal_risks[-1]`, `frozen_inputs.recorded_deviations`, `pre_freeze_runs` (`PFR-17` to `PFR-23`).
4. `analysis/round_2026-11-09_infected_min2/infected_threshold_counts.png`.

## What each record changes

| Record | PR | Change |
|---|---|---|
| DEV-034 | #35 | Comparators CMP-01..05; rows W10a/W10b dropped (98 to 86); translated search out of scope; COVID x213/x216 private; anellovirus stays claim-gating |
| DEV-035 | #35 | Historical: cat42d chosen as production reference; G4 = byte-identical rebuild plus D-list; REF-08/09 report at G5; 3.1 deferrals (amended by DEV-053/DEV-054) |
| DEV-036 | #35 | Factor levels and `seeds.generation` marked decided or `proposed_pending_user_signoff` (20260727005) |
| DEV-037 | #35 | EVID-06 external-evaluation set (five datasets plus reserve), no workflow rows |
| DEV-038 | #35 | Revision after review round 13 (`sci05_review_round13.yaml`) |
| DEV-039 | #35 | Set 3 chemistry check recorded as a pre-freeze deviation (PFR-16) |
| DEV-040 | #35 | Decisions of 2026-11-04: VIRTUS dropped (86 to 74 rows), GSE184257 gate waits for G3 and the EVID-06 freeze, "other virus" rule, strand fallback kept |
| DEV-041 | #35 | EVID06-OV-1 closed; unopened Set 3 chem outputs deleted |
| DEV-042 | #41/#62 | `em-cell-af` joins the `multimap_allocation` grid (five levels) |
| DEV-043 | #41/#62 | Corrects DEV-042 scoring endpoints and an unsourced EBV-2 figure (by `field_corrections`) |
| DEV-044 | #42/#62 | Primary allocation becomes `host-conservative-em-cell-af`; evidence-X labels follow; grid gets a sixth level |
| DEV-045 | #45/#62 | Records 2026-11-09 decision: a detected infected cell needs at least 2 viral molecules (wording corrected by DEV-046 and DEV-054) |
| DEV-046 | #45/#62 | Round 16 fixes: grid note text, G5-winner replacement sentence, `PFR-17` exposure row, two DEV-045 corrections by `field_corrections` |
| DEV-047 | #45/#62 | `PFR-18` exposure row: G5-EXPLORE-ALLOC-01, CMP-STAR2P-01 backend factorial, fetch-sra real-data checks (context-only) |
| DEV-048 | #45/#62 | `PFR-19` (KSHV round) and `PFR-20` (FUNC-NEW-01) exposure rows; OWNER OPEN holdout-registry check |
| DEV-049 | #45/#62 | `PFR-19` evidence entries moved to location `repo` (after PR 25 merged) |
| DEV-050 | #45/#62 | `PFR-21` (round 2026-11-02, splice realignment, DSR-02 backfill, TARGET-VERDICT-01) and `PFR-22` (PARAM-CONSENSUS-01) exposure rows; `PFR-20` move to `repo`; `PFR-17` `scripts/functional_check_b1.sh` re-hashed `c682f1e3` to `2b18604c` |
| DEV-051 | #45/#62 | `PFR-23` (G5-EXPLORE-ALLOC-02 allocation arms on planted HSV-1 and KSHV libraries) |
| DEV-052 | #62 | Moves `provenance/PACKAGE_BASE_SHA` from `3728a96` to `fe732c5f` and re-hashes 7 package rows |
| DEV-053 | #62 | Draft amending DEV-035: `viral_ref_cat42d` is lost; proposes `viral_ref_bench01` and functional index equivalence (job 26376124) |
| DEV-054 | pre-`R` | Pre-`R` G3 audit fixes: reconciles `curated_human_virus` / `full_human_genome_dlist` to `viral_ref_bench01` (F1), full 64-hex `panel.idx` hashes (F3), `evid06_gse184257.source` (`NC_009333.1`, 586 GTF lines) and `principal_risks[-1]` (F5), append-only `pre_freeze_runs.inventory` in `check_g3_diff.py` (F6), round 16/Biomni text (F8), `DEV-045` wording correction (F9), notes F10/F11, updates this checklist (F2) |

## Digests at DEV-054 tip

Computed with `scripts/validate_v3_protocol.py` against `provenance/PACKAGE_BASE_SHA = fe732c5ffc25ed36948626e6cd5c7c460aed8736`.

| Digest | Value |
|---|---|
| `harmonization.contract_sha256` | `5f5597e3df5436da7fc794d19fd4ce9c8e83719123f06ee6239f410288173e4e` |
| `harmonization.dependent_fields_sha256` | `ab6f98dfb42f6c811d1cb0d4ec500304daac0efef4ed09c067ececaf1c4f72e3` |
| `calibration.contract_sha256` | `983de63c04d0523b8c280d73d3337bf968af916ca38ca4a4a4c82fec370573f8` |
| `frozen_inputs.schema_sha256` | `9f33e6904a29bb42da816b8ac1e2f8f63cda92b72faa8dc6f7a96a4fbfc1e4c9` |
| `frozen_inputs.contract_sha256` | `7ebea4bf57b78a930dbb231c9195815b3beacdac6096ddfd99b621c61ee4df02` |
| `pre_freeze_runs.inventory_sha256` | `541134ab0f12947795cbf2f1017eef449824a3dbc8fe5951e5db5aeabb43537e` |
| `workflow_matrix.contract_sha256` | `66b2d0c5a0128db9e222c5208ed9100ba6a954bb047420ffa215dbd6ec5ef26c` |

`frozen_inputs.contract_sha256` progression since DEV-051: `af8b77a6` (DEV-051) -> `136cad08` (DEV-052) -> `7ea1fe6c` (DEV-053) -> `7ebea4bf` (DEV-054). The schema, harmonization, calibration, inventory, and workflow_matrix digests are unchanged.

## Package pin status

- `provenance/PACKAGE_BASE_SHA` is `fe732c5ffc25ed36948626e6cd5c7c460aed8736`.
- `ViralScan` `main` is `3cce8222d0114ab6681d199d850361660cfaeb7e` (40 commits ahead of `fe732c5f`).
- `src/viralscan/schemas/v3/validation_protocol.schema.json` is byte-identical between `fe732c5f`, `3cce8222`, and this repo's `schemas/v3/validation_protocol.schema.json` (raw sha256 `7332788c5115eb6195bf666944f06f38492c5cbe44c1b3a3331248d8b2e7835d`, canonical `9f33e6904a29bb42da816b8ac1e2f8f63cda92b72faa8dc6f7a96a4fbfc1e4c9`).
- Re-pinning `PACKAGE_BASE_SHA` to `3cce8222` is not required for schema parity, though if done later it needs a new DEV record re-hashing moved files (e.g., `defaults.py` moved to `_internal/defaults.py`).

## Reference status (`DEV-053` / `DEV-054`)

- `viral_ref_cat42d` is lost from disk; `viral_ref_bench01` (`benchmark_ref_2026-12-21/viral_ref_bench01`) is proposed as the G4 production reference.
- GRCh38 D-list source: `viralscan_e2e_2026-12-16/refs/grch38/genome.fa` (`1e74081a49ceb9739cc14c812fbb8b3db978eb80ba8e5350beb80d8ad8dfef3b`, recorded in `viral_ref_bench01/env.txt`).
- Rebuilt `panel.idx` under `kb_python` bundled kallisto `0.52.0` differs in raw bytes (`f2ed67900d52568ca84235a01fc830f05611a6c311dcd85dc9ac0ce752dea21d` vs `00664dd29afc8f5042e7fa0457f5ca335f66cb9043752ba81e5ec025bc7c3022`) while all 7 input/text files are byte-identical, `kallisto inspect` matches, and 120k-read `abundance.tsv` is byte-identical (max diff `0.0`).
- Open verification items: 643-transcript delta (`6,818` in `bench01` vs `6,175` in `cat42d`) and BUS output equality on real 10x reads.
- `curated_combined_index` stays `digest_status: pending` / `sha256: null` until G3/G4 sign-off.
- `NC_009333.1` (KSHV / HHV-8) is confirmed present in `viral_ref_bench01/viral_panel.gtf` (586 lines).

## The signature (owner-only)

The user signs by making the signing commit; agents never do.

1. Branch off `origin/main` after the `DEV-054` PR merges. That commit is `R`.
2. Edit only paths allowed by `scripts/check_g3_diff.py` (which now enforces append-only on both `frozen_inputs.recorded_deviations` and `pre_freeze_runs.inventory`).
3. Write `analysis/v3_validation/freeze_sidecar.yaml` with `protocol_file_sha256` over the committed protocol bytes, reviewer identities and findings, `R`, the holdout salt SHA-256, the explore-ledger sha256, and the sign-off sentence and date in the user's words. Name it in `freeze.freeze_manifest`.
4. Run and record: `python scripts/check_g3_diff.py R HEAD`, `python scripts/check_ledger_append_only.py --revision R`, `cmp` of both schema copies, `validate_v3_protocol.py` (draft valid, `--phase training` fails closed), inventory and registry validators, and pytest.
5. Leave top-level `status: draft`, `training_execution_allowed: false`, `holdout_execution_allowed: false`, and `thresholds_sha256` / `training_results_sha256` null.

## Decisions for you (owner-only)

- Complete the owed Biomni external review round on commit `R` (`mycelium-extra:plan-review`), or explicitly record a waiver.
- Check the private owner-only holdout registry (EVID-06, GSE336913, Set 3) against `GSE351695`, `GSE230239`, and `GSE154900` (`PFR-20`, `PFR-22`). None appear in `protocol.yaml` `datasets`, only in `pre_freeze_runs.inventory`.
- Confirm seed `20261104` (`TARGET-VERDICT-01`, `PFR-21`).
- Supply the secret holdout salt SHA-256 for `freeze_sidecar.yaml`.
- Review and sign `DEV-044` to `DEV-054` (including `viral_ref_bench01` replacing lost `cat42d`, functional index equivalence, and the unverified 643-transcript delta / real-10x BUS check).
- Confirm open design items stay deferred (`sibling-weighted`, EBV-1/EBV-2 in `sibling_virus_pairs`, abundance-ratio factor, objective weights; HPV-11, ANELLO-13, CAT-08 in 3.1).

## After the signature

G3 freezes the six sections, factors and sidecar only. `freeze.holdout_execution_allowed` stays `false` until the frozen G5 run, which needs the G4 reference freeze, the REL-03, REF-09, VAL-09 and `data_hashes` blockers closed, and the later ledgered top-level status flip (two-step freeze, UC-I4).
