# Draft PFR row and deviation text for G5-EXPLORE-ALLOC-02 (NOT applied)

protocol.yaml and deviations.yaml are not edited here. Add the row in the next amendment (id PFR-23, deviation DEV-051), then recompute
`inventory_sha256`. Re-hash the note sha256 when the amendment lands, because the note can change before merge.

```yaml
    - id: PFR-23
      kind: outcome-generating
      period: "2026-12-02 to 2026-12-03"
      protocol_datasets: []
      other_datasets:
        - hsv1 sens07 SRR8315713 (DSR round 2c, planted run and unplanted twin)
        - kshv_gse190558 sens07 GSM5725695, GSM5725696, GSM5725697, GSM5725698 (DSR round 2c, planted runs and unplanted twins)
      summary: >-
        G5-EXPLORE-ALLOC-02 allocation-method comparison (explore / development, nothing feeds a G5 choice). Eight multimap arms
        (six methods, two of them also with --multimap-af-resolution parsimony) re-ran on the existing planted HSV-1 and KSHV
        context-only libraries and their unplanted twins (package 6b6ede32, reference cat42d), and were pooled with the
        G5-EXPLORE-ALLOC-01 EBV result (PFR-16). Reported per-library L1 allocation error against planted counts, sibling shares
        and paired differences from host-conservative-em-cell-af with a bootstrap over libraries. Planted exact reads, error rate 0.
        The four KSHV libraries may be one series. Explore-ledger rows: 80. Run directories:
        data/runs/round_2026-12-03_g5explore_allocation02.
      evidence:
        - location: repo
          path: analysis/round_2026-12-03_g5explore_allocation02.md
          sha256: 05714fc8b1f021053b13117e0ee2b0310ce3f0a2b55d13329276475c6c7feb4c
```

Deviation text (DEV-051, draft): adds inventory entry PFR-23 for the exploratory run above. `outcome_triggered: false`.
Justification: the runs touch no protocol dataset (`protocol_datasets` is empty); they are context-only libraries and the result prompted no
protocol decision; one explore, no pass/fail threshold. Open for the G3 checklist: confirm that the HSV-1 and KSHV round 2c libraries are
registered as context-only datasets under the scored_dataset_rule, and give their protocol dataset ids if any (none assumed here).
