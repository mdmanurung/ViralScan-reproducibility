# G3 sign-off checklist (draft, updated 2026-12-31 through DEV-057)

Nothing here is signed, frozen or merged. An agent prepared this file. The user signs G3.
`freeze.holdout_execution_allowed` stays `false` and no agent sets it.

## Read this first

Two gates sit before the signature, and neither is done.

1. External review. `PLAN.md` ("G3 signing procedure", step 1) needs a clean round on the reviewed commit `R`: agent PASS and no open Major from Biomni. Round 16 agent review returned PASS with conditions at `e1e71109` (fixed by `DEV-046`). Independent read-only adversarial audits (not Biomni) of `9be04243`, `65eced55`, and `18c26ba2` produced `DEV-054` (PR #63), `DEV-055`, and `DEV-056` (PR #64), resolving all technical pre-`R` findings. The Biomni round on commit `R` is still owed (or requires explicit owner waiver).
2. The open owner-only items under "Decisions for you" below.

If both are settled, signing is one commit (see "The signature").

## What to read

Read in this order. About 40 minutes.

1. `analysis/v3_validation/g3_amendment_2026-11-04.md` (covers through `DEV-051`; `DEV-052` to `DEV-056` are summarized below and in `deviations.yaml`).
2. `analysis/v3_validation/deviations.yaml`, records `DEV-034` to `DEV-056`. Read `description`, `reason`, `outcome_triggered_justification`, `field_corrections` and `user_decision_needed` in each.
3. `analysis/v3_validation/protocol.yaml` at the changed paths: `supported_scope.primary_allocation`, `harmonization.count_layers`, `defaults_selection.multimap_allocation`, `references[curated_human_virus]`, `datasets[evid06_gse184257].source`, `execution_readiness.training_blockers[production_reference]`, `execution_readiness.training_blockers[independent_review_round_2]`, `principal_risks[-2:]`, `frozen_inputs.recorded_deviations`, `pre_freeze_runs` (`PFR-17` to `PFR-23`).
4. `analysis/round_2026-11-09_infected_min2/infected_threshold_counts.png`.

## What each record changes

| Record | PR | Change |
|---|---|---|
| DEV-034 | #35 | Comparators CMP-01..05; rows W10a/W10b dropped (98 to 86); translated search out of scope; COVID x213/x216 private; anellovirus stays claim-gating |
| DEV-035 | #35 | Historical: cat42d chosen as production reference; G4 = byte-identical rebuild plus D-list; REF-08/09 report at G5; 3.1 deferrals (amended by DEV-053 to DEV-055) |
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
| DEV-053 | #62 | Draft amending DEV-035: `viral_ref_cat42d` is lost; proposes `viral_ref_bench01` and functional index equivalence (job 26376124; transcript delta corrected by DEV-055) |
| DEV-054 | #63 | Pre-`R` G3 audit fixes: reconciles `curated_human_virus` / `full_human_genome_dlist` to `viral_ref_bench01` (F1), full 64-hex `panel.idx` hashes (F3), `evid06_gse184257.source` (`NC_009333.1`, 586 GTF lines) and `principal_risks[-1]` (F5), append-only `pre_freeze_runs.inventory` in `check_g3_diff.py` (F6), round 16/Biomni text (F8), `DEV-045` wording correction (F9), notes F10/F11 |
| DEV-055 | #64 | Pre-`R` G3 re-audit fixes: corrects indexed viral transcript delta to `+537` (`6,712` vs `6,175`; `6,818` in `scale_check.json` includes `106` non-indexed GTF rows) (M1), discloses Q77 D-list departure (`-285,290` D-list k-mers; host-only Ensembl GRCh38 vs `combined.fa + GRCh38-2024-A`) and qualifies `principal_risks[-2]` (M2), notes `env.txt` `$PATH` `kallisto 0.51.1` vs `kb_python` bundled `0.52.0` and `42c39200` `code_patch` (m1), clears 6 stale `round-14` strings (m2), updates `PLAN.md` (m3), adds `reason` keys for `DEV-054` `field_corrections`, renames `test_bench01_...`, and hardens `v3_lod_cellrule.py` guards (m4) |
| DEV-056 | #64 | Pre-`R` technical blocker fixes: registers `seeds.generation` in `FROZEN_KEY_CONSUMERS` to prevent G3 signing deadlock (B-01), adds `workflow_rows` to `RESOLVED_BLOCKERS` in `check_g3_diff.py` and reconciles `protocol.yaml` + tests (B-02), clarifies G4 functional equivalence distinguishes verified synthetic 120k-read bulk `abundance.tsv` from required single-cell `kb count` BUS / `counts_unique` / `X` parity (M-01), reconciles `reference/viral_ref_bench01/README.md` with `DEV-053`–`DEV-055` (M-02), and reconciles `holdout_salt_sha256` canonical location in `freeze_sidecar.yaml` with `freeze_sidecar_errors` validation (m-01) |
| DEV-057 | #65 | Moves `provenance/PACKAGE_BASE_SHA` from `fe732c5f` to `ViralScan` `main` `89b23d6f` (post-PR-#369/#370; 14 package rows re-hashed/relocated, repro scripts/tests + `FROZEN_KEY_CONSUMERS` migrated to `viralscan._internal.*`, DOC-10 `unmarked_allowlist.tsv` refreshed), and records Q77-restored candidate G4 reference `viral_ref_q77_26425015` (job `26425015`, clean SHA `a6a5ffba`, `combined.fa + genome.fa` D-list `ae64638e...`, `3,095,695` D-list k-mers, `10/10` gene-program viruses resolved, 7/7 text files byte-identical to `bench01`) plus Track A2 single-cell run-to-run determinism receipt (job `26428287`, exact `X`/`counts_unique`/`viral_summary.tsv` on 2M EBV reads) |

## Digests at DEV-057 tip

Computed with `scripts/validate_v3_protocol.py` against `provenance/PACKAGE_BASE_SHA = 89b23d6fb3e5b66c3b8f47f7e8f36e9bb003e4b2`.

| Digest | Value |
|---|---|
| `harmonization.contract_sha256` | `5f5597e3df5436da7fc794d19fd4ce9c8e83719123f06ee6239f410288173e4e` |
| `harmonization.dependent_fields_sha256` | `ab6f98dfb42f6c811d1cb0d4ec500304daac0efef4ed09c067ececaf1c4f72e3` |
| `calibration.contract_sha256` | `983de63c04d0523b8c280d73d3337bf968af916ca38ca4a4a4c82fec370573f8` |
| `frozen_inputs.schema_sha256` | `9f33e6904a29bb42da816b8ac1e2f8f63cda92b72faa8dc6f7a96a4fbfc1e4c9` |
| `frozen_inputs.contract_sha256` | `83fedbe523cf8e6d20fdc3ef343bc7442191dd17dbf20350cf30fc552bd2f9e6` |
| `pre_freeze_runs.inventory_sha256` | `541134ab0f12947795cbf2f1017eef449824a3dbc8fe5951e5db5aeabb43537e` |
| `workflow_matrix.contract_sha256` | `66b2d0c5a0128db9e222c5208ed9100ba6a954bb047420ffa215dbd6ec5ef26c` |

`frozen_inputs.contract_sha256` progression since DEV-051: `af8b77a6` (DEV-051) -> `136cad08` (DEV-052) -> `7ea1fe6c` (DEV-053) -> `7ebea4bf` (DEV-054) -> `e905eb6e` (DEV-055) -> `8d4b2d18` (DEV-056) -> `83fedbe5` (DEV-057). The schema, harmonization, calibration, inventory, and workflow_matrix digests are unchanged.

## Package pin status

- `provenance/PACKAGE_BASE_SHA` is `89b23d6fb3e5b66c3b8f47f7e8f36e9bb003e4b2` (`ViralScan` `main`, post-PR-#369/#370).
- `src/viralscan/schemas/v3/validation_protocol.schema.json` is byte-identical between `fe732c5f`, `89b23d6f`, and this repo's `schemas/v3/validation_protocol.schema.json` (raw sha256 `7332788c5115eb6195bf666944f06f38492c5cbe44c1b3a3331248d8b2e7835d`, canonical `9f33e6904a29bb42da816b8ac1e2f8f63cda92b72faa8dc6f7a96a4fbfc1e4c9`).

## Reference status (`DEV-053` to `DEV-057`)

- `viral_ref_cat42d` is lost from disk; following the 2026-12-30 owner decision (`PUB-READY-PHASE0-1`) restoring Q77 D-list parity, `viral_ref_q77_26425015` (`pub_ready_2026-12-30/viral_ref_q77_26425015`, SLURM job `26425015`, receipt in `reference/viral_ref_q77_26425015/`) supersedes host-only-D-list `viral_ref_bench01` as the proposed G4 production reference.
- Built from clean committed package SHA `a6a5ffba41a85bd6b723a17d339c82091e62b28b` (no uncommitted patches; merged into `ViralScan` `main` via PR #369).
- **D-list architecture (Q77 parity restored):** `_prepare_genome_dlist` concatenated `combined.fa` (`1822051d...`) + Ensembl GRCh38 primary assembly `genome.fa` (`1e74081a...`, 194 contigs) into `dlist_combined_genome.fa` (`ae64638ea9603ecf7d03784f5ad8cb916b44e6ea3a912d0913eeb604ac0a1741`). `n_dlist_kmers` is **`3,095,695`** (`+286,265` vs `bench01`'s `2,809,430`, matching Q77 `cat42d`'s `3,094,720` plus the `+537` indexed viral transcripts).
- **Text parity & markers:** all 7 input/derived text files (`combined.fa`, `combined.gtf`, `viral.fa`, `viral_panel.gtf`, `panel.t2g`, `cdna.fa`, `host/host_cdna.gtf`) match `viral_ref_bench01` byte-for-byte (`472,481` total targets, `6,712` indexed viral transcripts = `+537` vs `cat42d`'s `6,175`, `85,523,958` k-mers; `10/10` gene-program viruses `100%` resolved). `kb_python` used bundled `kallisto 0.52.0` (`$PATH` had `0.51.1`); `panel.idx` sha256 `32b539a258d9a1b930ccf9dc54cbe6f9a13f30e9c68dd5ebff4df1fd8356a812`.
- **Track A2 single-cell determinism (`26428287`, `reference/viral_ref_q77_26425015/g4_equiv_summary.json`):** two independent `viralscan run` executions (`q77_repA` vs `q77_repB`) on a deterministic 2M-read EBV `SRR12682296` subset against `viral_ref_q77_26425015/panel.idx` produced byte-identical `X`, `counts_unique`, and `viral_summary.tsv`.
- **Open before G4 closes:** independent second `viral_ref_q77` rebuild verifying cross-rebuild single-cell `kb count` BUS / `counts_unique` / `X` equality on a fixed 10x read set, and detection impact of the `+537` indexed viral transcript delta.
- `curated_combined_index` stays `digest_status: pending` / `sha256: null` until G3/G4 sign-off.
- `NC_009333.1` (KSHV / HHV-8) is confirmed present in `viral_panel.gtf` (586 lines, byte-identical in `bench01` and `viral_ref_q77_26425015`).

## The signature (owner-only)

The user signs by making the signing commit; agents never do.

1. Branch off `origin/main` after the `DEV-055`/`DEV-056` PR merges. That commit is `R`.
2. Edit only paths allowed by `scripts/check_g3_diff.py` (which enforces append-only on both `frozen_inputs.recorded_deviations` and `pre_freeze_runs.inventory`).
3. Write `analysis/v3_validation/freeze_sidecar.yaml` with `protocol_file_sha256` over the committed protocol bytes, reviewer identities and findings, `R`, the holdout salt SHA-256, the explore-ledger sha256, and the sign-off sentence and date in the user's words. Name it in `freeze.freeze_manifest`.
4. Run and record: `python scripts/check_g3_diff.py R HEAD`, `python scripts/check_ledger_append_only.py --revision R`, `cmp` of both schema copies, `validate_v3_protocol.py` (draft valid, `--phase training` fails closed), inventory and registry validators, and pytest.
5. Leave top-level `status: draft`, `training_execution_allowed: false`, `holdout_execution_allowed: false`, and `thresholds_sha256` / `training_results_sha256` null.

## Decisions for you (owner-only)

- Complete the owed Biomni external review round on commit `R` (`mycelium-extra:plan-review`), or explicitly record a waiver.
- **Confirm `DEV-057` (`viral_ref_q77_26425015` + `REPRO-REPIN` to `89b23d6f`):** Q77 `combined.fa + genome.fa` parity (`3,095,695` D-list k-mers, clean SHA `a6a5ffba`) is now built and recorded; confirm `viral_ref_q77_26425015` replaces `viral_ref_bench01` (with independent cross-rebuild single-cell BUS / `counts_unique` / `X` parity still required before G4 closes).
- Check the private owner-only holdout registry (EVID-06, GSE336913, Set 3) against `GSE351695`, `GSE230239`, and `GSE154900` (`PFR-20`, `PFR-22`). None appear in `protocol.yaml` `datasets`, only in `pre_freeze_runs.inventory`.
- Confirm seed `20261104` (`TARGET-VERDICT-01`, `PFR-21`).
- Supply the secret holdout salt SHA-256 for `freeze_sidecar.yaml`.
- Review and sign `DEV-044` to `DEV-057` (including `89b23d6f` package re-pin, `viral_ref_q77_26425015` replacing lost `cat42d` and `bench01`, G4 cross-rebuild single-cell `kb count` BUS / `counts_unique` / `X` parity, and the `+537` indexed viral target delta).
- Confirm open design items stay deferred (`sibling-weighted`, EBV-1/EBV-2 in `sibling_virus_pairs`, abundance-ratio factor, objective weights; HPV-11, ANELLO-13, CAT-08 in 3.1).

## After the signature

G3 freezes the six sections, factors and sidecar only. `freeze.holdout_execution_allowed` stays `false` until the frozen G5 run, which needs the G4 reference freeze, the REL-03, REF-09, VAL-09 and `data_hashes` blockers closed, and the later ledgered top-level status flip (two-step freeze, UC-I4).
