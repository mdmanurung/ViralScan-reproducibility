"""PARAM-CONSENSUS-01: fit, apply and evaluate the consensus models (explore / development).

Purpose: train M1 (tempered, joint k-mer block) on simulation truth, evaluate it against the soft vote C0, the plain
         Dawid-Skene baseline M0 and every single family, with family ablations (f1, f1+f2, f1+f3, all), and apply it
         to a real library by transfer (rows from simulation, pi refit on the library; real-data EM only as a
         diagnostic). Splits by library, seed and virus family are fixed in splits.json BEFORE any fit; no tuning on
         the test list. Calibration is computed on molecules with at least one viral candidate, with a cell-level
         cluster bootstrap. P(infected) tails are model-based and too narrow (labels in a cell are not independent):
         they are written with that caveat and no threshold. Nothing here selects a package default.
Run:     python consensus_fit.py eval  --tables sim1.tsv.gz sim2.tsv.gz ... --splits splits.json --group EBV-1 EBV-2 --seed S --out DIR
         python consensus_fit.py apply --model DIR/m1.pkl --table real_family_table.tsv.gz --virus EBV-2 --seed S --out DIR
Inputs:  family tables from join_molecules.py --truth (columns cb, umi, f1, f2, f3, n_umis_f2, truth, library added by name)
         splits.json  {"train": [names], "validation": [names], "test": [names]}; names are the table file stems
Outputs: DIR/m1.pkl                       fitted M1 (pickle; rows, pi, weights, vocab)
         DIR/arm_calls.tsv.gz             arm, library, cb, umi, pred, truth, weight for score_arms.py
         DIR/consensus_metrics.tsv        arm, log-loss, Brier, ECE with 95 % cell-bootstrap interval, viral subset
         DIR/calibration_bins.tsv         arm, bin, confidence, accuracy, n (viral-candidate molecules)
         DIR/ablation.tsv                 family subset, log-loss, wrong-sibling share
         DIR/cell_posterior.tsv           (apply) cb, expected molecules, 90 % interval, P(N >= 1, 2, 3); model-based
"""

import argparse
import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd

from common import HOST, LABEL, fresh_dir, read_table
import consensus_model as cm
import score_arms as sa

ABLATIONS = {
    "f1": [("f1",)],
    "f1+f2": [("f1", "f2")],
    "f1+f3": [("f1",), ("f3",)],
    "f1+f2+f3": [("f1", "f2"), ("f3",)],
}
N_BINS = 10  # equal-mass reliability bins
N_BOOT = 200  # cell-level cluster bootstrap draws for calibration intervals


def has_viral_candidate(wide):
    """Molecules where at least one family shows a viral or ambiguous candidate."""
    non_viral = {HOST, "NS", ""}
    return ~(wide.f1.isin(non_viral) & wide.f2.isin(non_viral) & wide.f3.isin(non_viral))


def single_family_calls(wide, fam):
    """Prediction of one family: its virus label, else host (AMB/BND count as not called)."""
    lab = wide[fam]
    return np.where(lab.isin(["AMB", "BND", "OTHER", "NS", ""]), HOST, lab)


def calibration(post, truth, cells, seed):
    """Log-loss, Brier, ECE with cell-cluster bootstrap, plus reliability bins."""
    p = post.to_numpy()
    idx = np.array([post.columns.get_loc(t) for t in truth])
    conf, pred = p.max(axis=1), p.argmax(axis=1)
    hit = (pred == idx).astype(float)
    ll = -np.log(np.clip(p[np.arange(len(p)), idx], 1e-12, 1))
    onehot = np.zeros_like(p)
    onehot[np.arange(len(p)), idx] = 1
    brier = ((p - onehot) ** 2).sum(axis=1)
    bins = pd.qcut(pd.Series(conf).rank(method="first"), N_BINS, labels=False, duplicates="drop")
    table = (
        pd.DataFrame(dict(conf=conf, hit=hit, bin=bins))
        .groupby("bin")
        .agg(confidence=("conf", "mean"), accuracy=("hit", "mean"), n=("hit", "size"))
        .reset_index()
    )

    def ece(sel):
        b = bins[sel]
        g = (
            pd.DataFrame(dict(c=conf[sel], h=hit[sel], b=b.to_numpy()))
            .groupby("b")
            .agg(c=("c", "mean"), h=("h", "mean"), n=("h", "size"))
        )
        return float((g.n * (g.c - g.h).abs()).sum() / g.n.sum())

    rng = np.random.default_rng(seed)
    by_cell = pd.Series(np.arange(len(cells))).groupby(np.asarray(cells)).apply(np.array)
    boots = []
    for _ in range(N_BOOT):
        pick = np.concatenate(by_cell.iloc[rng.integers(0, len(by_cell), len(by_cell))].to_list())
        sel = np.zeros(len(p), dtype=bool)
        sel[pick] = True
        boots.append(
            (ll[pick].mean(), brier[pick].mean(), ece(pick) if len(pick) > N_BINS else np.nan)
        )
    lo, hi = np.nanquantile(boots, [0.025, 0.975], axis=0)
    summary = dict(
        log_loss=ll.mean(),
        brier=brier.mean(),
        ece=ece(np.arange(len(p))),
        log_loss_lo=lo[0],
        log_loss_hi=hi[0],
        brier_lo=lo[1],
        brier_hi=hi[1],
        ece_lo=lo[2],
        ece_hi=hi[2],
    )
    return summary, table


def load_tables(paths):
    return {
        Path(p).name.split(".")[0]: read_table(p).assign(
            n_umis_f2=lambda d: d.n_umis_f2.astype(int)
        )
        for p in paths
    }


def fit_m1(tables, splits, classes, blocks, alpha=cm.ALPHA):
    train = pd.concat([tables[n] for n in splits["train"]], ignore_index=True)
    valid = pd.concat([tables[n] for n in splits["validation"]], ignore_index=True)
    return cm.LatentClass(classes, blocks, alpha=alpha).fit_supervised(train).fit_temper(valid)


def evaluate(tables, splits, group, seed, out):
    classes = list(group) + [HOST]
    test = pd.concat(
        [t.assign(library=n) for n, t in tables.items() if n in splits["test"]], ignore_index=True
    )
    arms, calls, metrics, bins, ablation = {}, [], [], [], []
    for fam in ("f1", "f2", "f3"):
        calls.append(("single_" + fam, test, single_family_calls(test, fam)))
    vote = cm.soft_vote(test, group)
    calls.append(("C0_soft_vote", test, vote.idxmax(axis=1).to_numpy()))
    ds = cm.LatentClass(classes, [("f1",), ("f2",), ("f3",)])
    diag = ds.fit_em(
        test, n_starts=50, seed=seed
    )  # M0 baseline: unsupervised on the test library, as a plain DS would be
    arms["M0_dawid_skene"] = ds.posterior(test)
    arms["C0_soft_vote"] = vote
    for name, blocks in ABLATIONS.items():
        m = fit_m1(tables, splits, classes, blocks)
        post = m.posterior(test)
        arms[f"M1_{name}"] = post
        calls.append((f"M1_{name}", test, post.idxmax(axis=1).to_numpy()))
        if name == "f1+f2+f3":
            pickle.dump(m, open(out / "m1.pkl", "wb"))
        ablation.append(
            dict(
                subset=name,
                weights=json.dumps(m.weights),
                row_counts_min=min(v.min() for v in m.row_counts.values()),
                wrong_sibling_share=sa.wrong_sibling_share(
                    pd.DataFrame(dict(truth=test.truth, pred=post.idxmax(axis=1), weight=1.0)),
                    group,
                ),
            )
        )
    calls.append(("M0_dawid_skene", test, arms["M0_dawid_skene"].idxmax(axis=1).to_numpy()))
    viral = has_viral_candidate(test).to_numpy()
    for arm, post in arms.items():
        summary, table = calibration(
            post[viral].reset_index(drop=True),
            test.truth[viral].to_numpy(),
            test.cb[viral].to_numpy(),
            seed,
        )
        metrics.append(dict(arm=arm, subset="viral-candidate molecules", label=LABEL, **summary))
        bins.append(table.assign(arm=arm))
    for row in ablation:
        row["log_loss"] = next(m["log_loss"] for m in metrics if m["arm"] == "M1_" + row["subset"])
    arm_calls = pd.concat(
        [
            pd.DataFrame(
                dict(
                    arm=a, library=d.library, cb=d.cb, umi=d.umi, pred=p, truth=d.truth, weight=1.0
                )
            )
            for a, d, p in calls
        ]
    )
    return arm_calls, pd.DataFrame(metrics), pd.concat(bins), pd.DataFrame(ablation), diag


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    e = sub.add_parser("eval")
    e.add_argument("--tables", nargs="+", required=True)
    e.add_argument("--splits", required=True)
    e.add_argument("--group", nargs="+", required=True)
    e.add_argument("--seed", type=int, required=True)
    e.add_argument("--out", required=True)
    a = sub.add_parser("apply")
    a.add_argument("--model", required=True)
    a.add_argument("--table", required=True)
    a.add_argument("--virus", required=True)
    a.add_argument("--seed", type=int, required=True)
    a.add_argument("--out", required=True)
    args = ap.parse_args()
    out = fresh_dir(args.out)
    if args.mode == "eval":
        splits = json.loads(Path(args.splits).read_text())
        arm_calls, metrics, bins, ablation, diag = evaluate(
            load_tables(args.tables), splits, args.group, args.seed, out
        )
        arm_calls.to_csv(out / "arm_calls.tsv.gz", sep="\t", index=False)
        metrics.to_csv(out / "consensus_metrics.tsv", sep="\t", index=False)
        bins.to_csv(out / "calibration_bins.tsv", sep="\t", index=False)
        ablation.to_csv(out / "ablation.tsv", sep="\t", index=False)
        pd.DataFrame(
            dict(
                start=range(len(diag["loglik"])),
                loglik=diag["loglik"],
                share_at_best=diag["share_at_best"],
            )
        ).to_csv(out / "em_identifiability.tsv", sep="\t", index=False)
    else:
        model = pickle.load(open(args.model, "rb"))
        wide = read_table(args.table).assign(n_umis_f2=lambda d: d.n_umis_f2.astype(int))
        model.fit_pi(wide)  # transfer: rows from simulation, class proportions from this library
        post = model.posterior(wide)
        cm.cell_summary(wide, post, args.virus, seed=args.seed).assign(
            note="model-based; molecule labels in a cell are not independent, so intervals are too narrow; no threshold chosen",
            label=LABEL,
        ).to_csv(out / "cell_posterior.tsv", sep="\t", index=False)


if __name__ == "__main__":
    main()
