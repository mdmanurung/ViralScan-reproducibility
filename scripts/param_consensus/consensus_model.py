"""PARAM-CONSENSUS-01: probabilistic consensus of molecule calls across methods (explore / development).

Purpose: latent-class models over the per-molecule family table from join_molecules.py.
         C0  soft_vote           average of one-hot labels per family; no parameters.
         M0  plain Dawid-Skene   blocks (f1) (f2) (f3), weights 1, unsupervised EM. Baseline only.
         M1  dependence-aware    blocks (f1,f2) (f3): the two k-mer families share errors, so they form ONE block
                                 with a joint label; each block gets a tempering weight w in (0, 1]; confusion rows
                                 are fit by maximum likelihood on simulation truth and transferred (pi refit on the
                                 target library). Real-data EM is a diagnostic only, with 50 starts and the share of
                                 starts at the best optimum reported (identifiability is a result, not an assumption).
         Rows with fewer than MIN_ROW_COUNT training molecules are not fitted (flat row, listed in row_counts).
         F3 is conditional on kb selection: it is missing (empty label) for molecules kb did not select.
         Null to test (pre-registered): the consensus does not beat the best single arm.
Run:     imported by consensus_fit.py and the tests.
Inputs:  family table with columns f1, f2, f3 (labels; f3 empty = missing) and, for supervised fits, a truth column
Outputs: posteriors (data frame, one column per class), cell summaries; no files.
"""

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.special import logsumexp

UNSEEN = "<unseen>"
MIN_ROW_COUNT = (
    30  # fewer training molecules than this: row not fitted. Impactful; the user confirms.
)
ALPHA = 1.0  # Dirichlet smoothing on rows. Impactful; flat is the proposal, with a sensitivity sweep on simulation.


def soft_vote(wide, group, host="host"):
    """C0: mean of per-family weight vectors over classes (group viruses + host). AMB/BND spread, NS/missing skipped."""
    classes = list(group) + [host]
    votes = np.zeros((len(wide), len(classes)))
    seen = np.zeros(len(wide))
    for fam in ("f1", "f2", "f3"):
        lab = wide[fam].to_numpy()
        for i, c in enumerate(classes):
            votes[lab == c, i] += 1
        spread = np.isin(lab, ["AMB", "BND"])
        votes[spread] += 1 / len(classes)
        votes[lab == "OTHER", -1] += 1
        seen += np.isin(lab, classes + ["AMB", "BND", "OTHER"])
    out = votes / np.maximum(seen, 1)[:, None]
    out[seen == 0] = 1 / len(classes)
    return pd.DataFrame(out, index=wide.index, columns=classes)


def block_labels(wide, blocks):
    """One label column per block; a block is missing ('') when any member family is missing."""
    cols = {}
    for block in blocks:
        parts = [wide[f].astype(str) for f in block]
        label = parts[0].str.cat(parts[1:], sep="|") if len(parts) > 1 else parts[0].copy()
        missing = np.zeros(len(wide), dtype=bool)
        for p in parts:
            missing |= (p == "").to_numpy()
        label[missing] = ""
        cols["|".join(block)] = label
    return pd.DataFrame(cols, index=wide.index)


class LatentClass:
    """Latent-class model with block confusion rows, tempering weights and Dirichlet smoothing."""

    def __init__(self, classes, blocks, weights=None, alpha=ALPHA, min_row_count=MIN_ROW_COUNT):
        self.classes, self.blocks = list(classes), [tuple(b) for b in blocks]
        self.names = ["|".join(b) for b in self.blocks]
        self.weights = dict(
            zip(self.names, weights if weights is not None else [1.0] * len(self.blocks))
        )
        self.alpha, self.min_row_count = alpha, min_row_count
        self.pi = np.ones(len(self.classes)) / len(self.classes)
        self.vocab, self.theta, self.row_counts = {}, {}, {}

    # -- pattern table: unique block-label combinations with counts -----------------------
    def _patterns(self, wide, extra=None):
        lab = block_labels(wide, self.blocks)
        if extra is not None:
            lab["_truth"] = extra.to_numpy()
        keys = list(lab.columns)
        pat = lab.groupby(keys, sort=False).size().rename("n").reset_index()
        return lab, pat

    def _set_vocab(self, lab):
        for name in self.names:
            self.vocab[name] = sorted(set(lab[name]) - {""}) + [UNSEEN]

    def _index(self, name, labels):
        look = {v: i for i, v in enumerate(self.vocab[name])}
        return np.array([look.get(v, len(look) - 1) if v != "" else -1 for v in labels])

    def _loglik(self, pat):
        """n_patterns x n_classes tempered log-likelihood."""
        out = np.zeros((len(pat), len(self.classes)))
        for name in self.names:
            idx = self._index(name, pat[name])
            ok = idx >= 0
            out[ok] += self.weights[name] * np.log(self.theta[name][:, idx[ok]].T)
        return out

    # -- fitting -----------------------------------------------------------------------
    def _mstep(self, pat, resp):
        for name in self.names:
            idx = self._index(name, pat[name])
            counts = np.full((len(self.classes), len(self.vocab[name])), self.alpha)
            ok = idx >= 0
            for c in range(len(self.classes)):
                np.add.at(counts[c], idx[ok], pat.n.to_numpy()[ok] * resp[ok, c])
            self.row_counts[name] = (counts - self.alpha).sum(axis=1)
            flat = np.ones_like(counts)
            fit = counts / counts.sum(axis=1, keepdims=True)
            thin = self.row_counts[name] < self.min_row_count
            self.theta[name] = np.where(thin[:, None], flat / flat.sum(axis=1, keepdims=True), fit)

    def fit_supervised(self, wide, truth_col="truth"):
        """Maximum likelihood rows and pi from molecules with known truth (simulation)."""
        lab, pat = self._patterns(wide, wide[truth_col])
        self._set_vocab(lab)
        resp = np.zeros((len(pat), len(self.classes)))
        for i, c in enumerate(self.classes):
            resp[(pat._truth == c).to_numpy(), i] = 1
        self._mstep(pat, resp)
        counts = (
            np.array([(pat._truth == c).mul(pat.n).sum() for c in self.classes], dtype=float)
            + self.alpha
        )
        self.pi = counts / counts.sum()
        return self

    def _posterior_patterns(self, pat):
        joint = self._loglik(pat) + np.log(self.pi)
        norm = logsumexp(joint, axis=1)
        return np.exp(joint - norm[:, None]), norm

    def fit_pi(self, wide, n_iter=200, tol=1e-9):
        """Refit class proportions on a target library with the rows held fixed (the transfer step)."""
        lab, pat = self._patterns(wide)
        for _ in range(n_iter):
            resp, _ = self._posterior_patterns(pat)
            new = (resp * pat.n.to_numpy()[:, None]).sum(axis=0) + self.alpha
            new /= new.sum()
            done = np.abs(new - self.pi).max() < tol
            self.pi = new
            if done:
                break
        return self

    def fit_em(self, wide, n_starts=50, seed=None, anchor="f3", n_iter=300, tol=1e-9):
        """Unsupervised EM. Start 0 is anchored on the anchor block's labels; other starts are random.

        Returns diagnostics: log-likelihood per start and the share of starts within 1e-6 of the best.
        The seed has no default: the user supplies it.
        """
        if seed is None:
            raise ValueError("seed is required (every seed is the user's choice)")
        rng = np.random.default_rng(seed)
        lab, pat = self._patterns(wide)
        self._set_vocab(lab)
        n_arr = pat.n.to_numpy()
        runs = []
        for s in range(n_starts):
            if s == 0 and anchor in self.names:
                resp = np.full((len(pat), len(self.classes)), 0.1 / len(self.classes))
                for i, c in enumerate(self.classes):
                    resp[(pat[anchor] == c).to_numpy(), i] += 0.9
            else:
                resp = rng.dirichlet(np.ones(len(self.classes)), len(pat))
            for _ in range(n_iter):
                self._mstep(pat, resp)
                self.pi = (resp * n_arr[:, None]).sum(axis=0) + self.alpha
                self.pi /= self.pi.sum()
                new, norm = self._posterior_patterns(pat)
                done = np.abs(new - resp).max() < tol
                resp = new
                if done:
                    break
            runs.append(
                (
                    float((n_arr * norm).sum()),
                    self.pi.copy(),
                    {k: v.copy() for k, v in self.theta.items()},
                )
            )
        best = max(runs, key=lambda r: r[0])
        self.pi, self.theta = best[1], best[2]
        lls = np.array([r[0] for r in runs])
        return dict(
            loglik=lls,
            share_at_best=float(np.mean(lls >= best[0] - 1e-6 * abs(best[0]))),
            best=best[0],
        )

    def fit_temper(self, wide, truth_col="truth"):
        """Fit the block weights by minimising log-loss on a validation set (simulation library not used for rows)."""
        lab, pat = self._patterns(wide, wide[truth_col])
        truth_idx = np.array([self.classes.index(t) for t in pat._truth])

        def loss(w):
            self.weights = dict(zip(self.names, np.clip(w, 0.05, 1.0)))
            post, _ = self._posterior_patterns(pat)
            return (
                -(
                    pat.n.to_numpy()
                    * np.log(np.clip(post[np.arange(len(pat)), truth_idx], 1e-12, 1))
                ).sum()
                / pat.n.sum()
            )

        res = minimize(
            loss,
            x0=np.ones(len(self.names)),
            method="L-BFGS-B",
            bounds=[(0.05, 1.0)] * len(self.names),
        )
        self.weights = dict(zip(self.names, res.x))
        return self

    def posterior(self, wide):
        """Per-molecule posterior over classes, aligned to wide."""
        lab, pat = self._patterns(wide)
        post, _ = self._posterior_patterns(pat)
        table = pat[self.names].copy()
        table[self.classes] = post
        out = (
            lab[self.names]
            .reset_index(drop=True)
            .merge(table, on=self.names, how="left", validate="m:1")
        )
        return pd.DataFrame(out[self.classes].to_numpy(), index=wide.index, columns=self.classes)


def poisson_binomial_tail(p, k_values=(1, 2, 3)):
    """P(N >= k) for N = sum of independent Bernoulli(p). Model-based: molecule labels are NOT independent in a
    real cell (shared ambient RNA, cell prior), so these tails are too narrow; report them as such."""
    dist = np.zeros(len(p) + 1)
    dist[0] = 1.0
    for pi in p:
        dist[1:] = dist[1:] * (1 - pi) + dist[:-1] * pi
        dist[0] *= 1 - pi
    return {k: float(dist[k:].sum()) for k in k_values}


def cell_summary(wide, post, virus, n_draws=200, seed=None):
    """Per cell expected molecules of one virus, tails P(N >= k) and a 90 % sampling interval. No threshold chosen."""
    if seed is None:
        raise ValueError("seed is required")
    rng = np.random.default_rng(seed)
    rows = []
    for cb, idx in wide.groupby("cb").groups.items():
        p = post.loc[idx, virus].to_numpy()
        draws = (rng.random((n_draws, len(p))) < p).sum(axis=1)
        rows.append(
            dict(
                cb=cb,
                expected=p.sum(),
                lo90=np.quantile(draws, 0.05),
                hi90=np.quantile(draws, 0.95),
                **{f"p_ge_{k}": v for k, v in poisson_binomial_tail(p).items()},
            )
        )
    return pd.DataFrame(rows)
