# Reconciliation handoff, 2026-11-08

Worktree: `.claude/worktrees/reconcile-2026-11-08`; branch `codex/reconcile-2026-11-08`, based on target-verdict PR #38 (a0a39dc). This supersedes old pending-job status, not the locked G3/G4 decisions.

- Eight target-evidence jobs complete; tables collected in `analysis/round_2026-11-04/`. Confidence adjudication remains pending; the collector majority cut 0.5 is provisional.
- Five strand-evidence jobs complete; all not_assessed / too_few_host_blocks.
- COVMAP-01-RUN closed after inspecting three raw-layer EBV PNG panels and checking their three PDFs. Broader REVIEW-C and package gates stay open.
- Nine full-depth KSHV OOM calls submitted as array 25978767_0-8: 256G, highmem, 8 CPUs, 24 hours, concurrency 1. Fresh root `data/runs/round_2026-11-08_oom_retry`; unchanged package de5542436b3331b87270f331a707b43aae2f0630 and frozen DSR-02 wrapper snapshots. Failed attempts retained.
- G4 rebuild failed; HOST-05 has four non-OOM failures. Causes and evidence hashes are in the reconciliation report. No held-out run or scientific gate was advanced.

Checkpoint 2026-11-08T18:30:39.861097+00:00: 25978767_0 RUNNING; tasks 1-8 remain pending. Task 0 extracted 26,978,706 target reads; raw competitive BAM and UMI-deduplicated FASTA exist. Final evidence summaries are not yet complete. See resume_checkpoint.json for scheduler state, live-use availability and file metadata.

Read `analysis/round_2026-11-08/reconciliation.md` and `oom_retry_receipt.json`. Check `sacct -j 25978767` before collecting retries; require completion plus expected summary files. Do not relaunch completed tasks or reuse failed output trees. No remote push or merge was performed.

Live telemetry recovered: use `sstat --allsteps -j 25978767`, or actual task-0 JobIDRaw `25978768`. `analysis/round_2026-11-08/live_usage_checkpoint.json` preserves two samples. Final retry summaries are still pending.

Automatic collection submitted as 25978902 (afterany:25978767, 1 CPU, 2G, 20 minutes). It reads summary files only, writes data/runs/round_2026-11-08_oom_retry/collection/, preserves every failed/missing row, and makes no scientific adjudication. Check collection/receipt.json after it finishes; native retry outputs and failed attempts remain unchanged.
