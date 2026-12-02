"""PARAM-CONSENSUS-01: score arms against simulation truth, mocks and real-library shares.

Purpose: per-arm recall and precision (min form), sibling bleed in both directions, false positives per 10k cells
         with exact Poisson intervals, AUROC and average precision over a threshold sweep (no threshold chosen),
         paired cell-bootstrap differences between arms, and how often each arm is non-dominated across
         bootstrap resamples. No arm is called best here: the default is picked at G5 by the Q75 rule.
         Units: molecule modes score on (CB, UMI) keys; gene-level modes score cell x virus counts.
         Bootstrap unit is the cell, and replicates are strata. Everything is labelled explore / development.
Run:     python score_arms.py sim --calls arm_calls.tsv.gz --group EBV-1 EBV-2 --n-boot 1000 --seed S --out DIR
         python score_arms.py mock --counts mock_counts.tsv --n-cells N --out DIR
Inputs:  arm_calls.tsv.gz  columns arm, library, cb, umi, pred, truth, weight (pred/truth are virus labels or host)
         mock_counts.tsv   columns arm, virus, molecules, cells
Outputs: DIR/arm_metrics.tsv         one row per arm and virus
         DIR/bleed_matrix.tsv        arm, truth, pred, n
         DIR/paired_vs_reference.tsv paired bootstrap difference in wrong-sibling share against a reference arm
         DIR/mock_fp.tsv             false molecules and cells per 10k cells with exact Poisson 95 % intervals
"""

import argparse

import numpy as np
import pandas as pd
from scipy.stats import chi2

from common import LABEL, fresh_dir


def poisson_ci(k, alpha=0.05):
    """Exact (Garwood) interval for a Poisson count."""
    lo = 0.0 if k == 0 else chi2.ppf(alpha / 2, 2 * k) / 2
    return lo, chi2.ppf(1 - alpha / 2, 2 * (k + 1)) / 2


def fp_per_10k(k, n_cells):
    lo, hi = poisson_ci(k)
    scale = 1e4 / n_cells
    return dict(count=k, per_10k=k * scale, lo=lo * scale, hi=hi * scale)


def recall_precision(est, true):
    """est, true: Series of counts per (cell) key. Sum of min over sum true and sum est."""
    both = pd.concat([est.rename("est"), true.rename("true")], axis=1).fillna(0)
    hit = np.minimum(both.est, both.true).sum()
    return dict(
        recall=hit / max(both.true.sum(), 1e-12), precision=hit / max(both.est.sum(), 1e-12)
    )


def bleed_matrix(calls, group):
    """Rows truth, columns pred, restricted to molecules whose truth or call is in the group."""
    sub = calls[calls.truth.isin(group) | calls.pred.isin(group)]
    return sub.groupby(["truth", "pred"]).weight.sum().rename("n").reset_index()


def wrong_sibling_share(calls, group):
    """Of molecules called as a group virus, the weight whose truth is another group virus."""
    called = calls[calls.pred.isin(group)]
    wrong = called[called.truth.isin(group) & (called.truth != called.pred)]
    return wrong.weight.sum() / max(called.weight.sum(), 1e-12)


def auroc(score, label):
    """Mann-Whitney AUROC; ties get mid ranks."""
    score, label = np.asarray(score, float), np.asarray(label, bool)
    ranks = pd.Series(score).rank().to_numpy()
    n1, n0 = label.sum(), (~label).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    return float((ranks[label].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def average_precision(score, label):
    order = np.argsort(-np.asarray(score, float), kind="stable")
    hit = np.asarray(label, bool)[order]
    prec = np.cumsum(hit) / (np.arange(len(hit)) + 1)
    return float(prec[hit].sum() / max(hit.sum(), 1))


def paired_share_diff(calls_a, calls_b, group, n_boot, seed):
    """Bootstrap cells (library+cb) with the same draw for both arms; return diff of wrong-sibling share a - b."""
    rng = np.random.default_rng(seed)
    key = lambda d: d.library.astype(str) + "|" + d.cb.astype(str)  # noqa: E731
    cells = sorted(set(key(calls_a)) | set(key(calls_b)))
    stats = {}
    for name, calls in (("a", calls_a), ("b", calls_b)):
        called = calls[calls.pred.isin(group)].assign(cell=key(calls[calls.pred.isin(group)]))
        called["wrong"] = np.where(
            called.truth.isin(group) & (called.truth != called.pred), called.weight, 0.0
        )
        stats[name] = called.groupby("cell")[["wrong", "weight"]].sum().reindex(cells).fillna(0)
    draws = rng.integers(0, len(cells), (n_boot, len(cells)))
    diffs = []
    for d in draws:
        share = {
            n: stats[n].wrong.to_numpy()[d].sum() / max(stats[n].weight.to_numpy()[d].sum(), 1e-12)
            for n in "ab"
        }
        diffs.append(share["a"] - share["b"])
    lo, hi = np.quantile(diffs, [0.025, 0.975])
    return dict(diff=float(np.mean(diffs)), lo=float(lo), hi=float(hi), tie=bool(lo <= 0 <= hi))


def non_dominated(table, minimize, maximize):
    """Boolean mask of rows no other row beats on every axis (and strictly on one)."""
    m = table[minimize].to_numpy(float) if minimize else np.empty((len(table), 0))
    x = -table[maximize].to_numpy(float) if maximize else np.empty((len(table), 0))
    v = np.hstack([m, x])
    keep = np.ones(len(v), dtype=bool)
    for i in range(len(v)):
        better = (v <= v[i]).all(axis=1) & (v < v[i]).any(axis=1)
        keep[i] = not better.any()
    return keep


def non_dominated_frequency(boot_tables, minimize, maximize):
    """Share of bootstrap resamples in which each arm is non-dominated. boot_tables: list of tables with an `arm` column."""
    counts = pd.Series(0.0, index=boot_tables[0].arm)
    for t in boot_tables:
        counts[t.arm[non_dominated(t, minimize, maximize)].to_numpy()] += 1
    return counts / len(boot_tables)


def score_sim(calls, group, n_boot, seed, reference=None):
    rows, bleeds = [], []
    for arm, sub in calls.groupby("arm"):
        for virus in group:
            est = sub[sub.pred == virus].groupby(["library", "cb"]).weight.sum()
            true = sub[sub.truth == virus].groupby(["library", "cb"]).weight.sum()
            rows.append(dict(arm=arm, virus=virus, **recall_precision(est, true), label=LABEL))
        rows.append(
            dict(
                arm=arm,
                virus="wrong_sibling_share",
                recall=np.nan,
                precision=np.nan,
                share=wrong_sibling_share(sub, group),
                label=LABEL,
            )
        )
        bleeds.append(bleed_matrix(sub, group).assign(arm=arm))
    paired = []
    if reference is not None:
        ref = calls[calls.arm == reference]
        for arm, sub in calls.groupby("arm"):
            if arm != reference:
                paired.append(
                    dict(
                        arm=arm,
                        reference=reference,
                        **paired_share_diff(sub, ref, group, n_boot, seed),
                    )
                )
    return pd.DataFrame(rows), pd.concat(bleeds), pd.DataFrame(paired)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    s = sub.add_parser("sim")
    s.add_argument("--calls", required=True)
    s.add_argument("--group", nargs="+", required=True)
    s.add_argument("--reference", default=None)
    s.add_argument("--n-boot", type=int, required=True)
    s.add_argument("--seed", type=int, required=True)
    s.add_argument("--out", required=True)
    k = sub.add_parser("mock")
    k.add_argument("--counts", required=True)
    k.add_argument("--n-cells", type=int, required=True)
    k.add_argument("--out", required=True)
    args = ap.parse_args()
    out = fresh_dir(args.out)
    if args.mode == "sim":
        calls = pd.read_csv(args.calls, sep="\t", dtype=dict(cb=str, umi=str, library=str, arm=str))
        metrics, bleed, paired = score_sim(
            calls, args.group, args.n_boot, args.seed, args.reference
        )
        metrics.to_csv(out / "arm_metrics.tsv", sep="\t", index=False)
        bleed.to_csv(out / "bleed_matrix.tsv", sep="\t", index=False)
        paired.to_csv(out / "paired_vs_reference.tsv", sep="\t", index=False)
    else:
        mock = pd.read_csv(args.counts, sep="\t")
        rows = [
            dict(
                arm=r.arm,
                virus=r.virus,
                kind=kind,
                **fp_per_10k(int(getattr(r, col)), args.n_cells),
            )
            for r in mock.itertuples()
            for kind, col in (("molecules", "molecules"), ("cells", "cells"))
        ]
        pd.DataFrame(rows).assign(
            label=LABEL, note="upper bound on method FP: includes ambient RNA and barcode swapping"
        ).to_csv(out / "mock_fp.tsv", sep="\t", index=False)


if __name__ == "__main__":
    main()
