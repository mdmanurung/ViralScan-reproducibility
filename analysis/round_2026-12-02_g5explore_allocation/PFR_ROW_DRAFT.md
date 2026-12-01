# Draft PFR row for protocol.yaml pre_freeze_runs.inventory (NOT applied)

The protocol is under the G3 amendment chain (#35/#41/#42); protocol.yaml and deviations.yaml are not edited here.
Add this row (next id after PFR-15) in the G3 amendment, then recompute `inventory_sha256`. Re-hash the note when the amendment
lands, because the note may change before merge.

```yaml
    - id: PFR-16
      kind: outcome-generating
      period: "2026-12-01 to 2026-12-02"
      protocol_datasets: [ebv_srr12682296]
      other_datasets: []
      summary: >-
        G5-EXPLORE-ALLOC-01 allocation-method comparison (explore / development, nothing feeds a G5 choice). Eight
        multimap arms (six methods, two of them also with --multimap-af-resolution parsimony) re-ran on the existing
        planted EBV SRR12682296 run and its unplanted twin from DSR round 2c (package 6b6ede32, reference cat42d).
        Reported wrong-sibling share and planted-molecule recovery per arm, level and genome. Explore-ledger rows: 16.
        Run directories: data/runs/round_2026-12-02_g5explore_allocation.
      evidence:
        - location: repo
          path: analysis/round_2026-12-02_g5explore_allocation.md
          sha256: b2fd5e41f5228336ce742b2f97ff4901a370797f00d6e3fff5b834543d8e2716
```

Open for the G3 checklist: the scored_dataset_rule allows outcome-generating runs before freeze only on context-only datasets.
PFR-01 to PFR-04 already list ebv_srr12682296; confirm its analysis_role covers this run.
