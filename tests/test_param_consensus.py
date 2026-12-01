"""PARAM-CONSENSUS-01 tests: joiner and consensus EM on tiny synthetic inputs."""

import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "param_consensus"))

import common  # noqa: E402
import consensus_model as cm  # noqa: E402
import join_molecules as jm  # noqa: E402
import score_arms as sa  # noqa: E402
import sim_spike_10x as sim  # noqa: E402

GV = {"E1_g": "EBV-1", "E2_g": "EBV-2", "O_g": "HPV"}
GROUP = ["EBV-1", "EBV-2"]


def test_label_candidates():
    f = lambda s: jm.label_candidates(s, GV, GROUP)  # noqa: E731
    assert f("E1_g") == "EBV-1"
    assert f("E1_g;E2_g") == "AMB"
    assert f("E1_g;ENSG1") == "BND"
    assert f("ENSG1,ENSG2") == "host"
    assert f("O_g") == "OTHER"
    assert f("") == "NS"


def _fam(rows, weight=False):
    frame = pd.DataFrame(rows, columns=["cb", "umi", "cands"] + (["w"] if weight else []))
    return jm.family_table(frame, "cb", "umi", "cands", GV, GROUP, weight="w" if weight else None)


def test_join_exact_ns_and_missing_f3():
    f1 = _fam([("A", "AAAA", "E1_g"), ("A", "CCCC", "E2_g"), ("B", "GGGG", "ENSG1")])
    f2 = (
        _fam([("A", "AAAA", "E1_g"), ("A", "TTTT", "E1_g;E2_g")], weight=True)
        if False
        else _fam([("A", "AAAA", "E1_g", 3), ("A", "TTTT", "E1_g;E2_g", 1)], weight=True)
    )
    f3 = pd.DataFrame(dict(cb=["A"], ub=["AAAA"], label=["EBV-1"]))
    wide, acc = jm.join_families(f1, f2, f3, GV)
    assert len(wide) == 4 and wide.route.value_counts().to_dict() == {
        "exact": 1,
        "f1_only": 2,
        "f2_only": 1,
    }
    row = wide[(wide.cb == "A") & (wide.umi == "AAAA")].iloc[0]
    assert (row.f1, row.f2, row.f3, row.n_umis_f2) == ("EBV-1", "EBV-1", "EBV-1", 3)
    only1 = wide[wide.umi == "CCCC"].iloc[0]
    assert only1.f2 == common.NS and only1.f3 == ""  # F2 not seen is NS; F3 not selected is missing
    assert acc.n_molecules.sum() == 4


def test_join_rejects_duplicate_keys():
    with pytest.raises(ValueError):
        _fam([("A", "AAAA", "E1_g"), ("A", "AAAA", "E2_g")])


def test_hamming1_is_flagged_and_needs_overlap():
    f1 = _fam([("A", "AAAA", "E1_g"), ("A", "GGGG", "E1_g")])
    f2 = _fam([("A", "AAAT", "E1_g;E2_g", 2), ("A", "GGGC", "O_g", 1)], weight=True)
    wide, _ = jm.join_families(f1, f2, None, GV, use_hamming1=True)
    assert (wide.route == "hamming1").sum() == 1  # the GGGG/GGGC pair has no shared virus
    assert wide[wide.route == "hamming1"].umi.iloc[0] == "AAAA"
    assert len(wide) == 3


def test_attach_truth():
    wide = pd.DataFrame(dict(cb=["A", "B"], umi=["AAAA", "CCCC"]))
    truth = pd.DataFrame(dict(cb=["A"], umi=["AAAA"], source_virus=["EBV-2"]))
    out = jm.attach_truth(wide, truth)
    assert out.truth.tolist() == ["EBV-2", "host"]


def _synthetic(n=6000, seed=1, shared=0.9):
    """Truth z in {EBV-1, EBV-2, host}; F1 errs on EBV siblings, F2 copies F1's error with prob `shared`, F3 independent."""
    rng = np.random.default_rng(seed)
    classes = ["EBV-1", "EBV-2", "host"]
    z = rng.choice(classes, n, p=[0.15, 0.05, 0.8])
    f1 = z.copy()
    err = (z != "host") & (rng.random(n) < 0.25)
    f1[err] = np.where(z[err] == "EBV-1", "EBV-2", "EBV-1")
    f2 = z.copy()
    copy = rng.random(n) < shared
    own_err = (z != "host") & (rng.random(n) < 0.25)
    f2[own_err] = np.where(z[own_err] == "EBV-1", "EBV-2", "EBV-1")
    f2[copy] = f1[copy]
    f3 = z.copy()
    bad3 = (z != "host") & (rng.random(n) < 0.10)
    f3[bad3] = np.where(z[bad3] == "EBV-1", "EBV-2", "EBV-1")
    f3[z == "host"] = ""  # F3 exists only for kb-viral molecules
    return classes, pd.DataFrame(dict(f1=f1, f2=f2, f3=f3, truth=z))


def _logloss(post, truth):
    p = post.to_numpy()[np.arange(len(post)), [post.columns.get_loc(t) for t in truth]]
    return -np.log(np.clip(p, 1e-12, 1)).mean()


def test_supervised_recovers_rows_and_pi():
    classes, wide = _synthetic()
    m = cm.LatentClass(classes, [("f1",), ("f2",), ("f3",)]).fit_supervised(wide)
    assert m.pi == pytest.approx([0.15, 0.05, 0.8], abs=0.02)
    j = m.vocab["f1"].index("EBV-2")
    assert m.theta["f1"][0, j] == pytest.approx(0.25, abs=0.03)  # P(f1=EBV-2 | EBV-1)


def test_thin_rows_are_not_fitted():
    classes, wide = _synthetic(n=400)
    m = cm.LatentClass(classes, [("f1",)], min_row_count=10_000).fit_supervised(wide)
    assert np.allclose(m.theta["f1"], 1 / m.theta["f1"].shape[1])  # flat rows


def test_tempered_joint_block_beats_independent_under_shared_errors():
    classes, train = _synthetic(seed=1)
    _, test = _synthetic(seed=2)
    m0 = cm.LatentClass(classes, [("f1",), ("f2",), ("f3",)]).fit_supervised(train)
    m1 = cm.LatentClass(classes, [("f1", "f2"), ("f3",)]).fit_supervised(train).fit_temper(train)
    ll0 = _logloss(m0.posterior(test), test.truth)
    ll1 = _logloss(m1.posterior(test), test.truth)
    assert ll1 < ll0  # independent model double counts the shared k-mer errors
    viral = test.truth != "host"
    conf0 = m0.posterior(test).max(axis=1)[viral].mean()
    acc0 = (m0.posterior(test).idxmax(axis=1) == test.truth)[viral].mean()
    assert conf0 > acc0  # M0 is overconfident on viral molecules


def test_em_runs_requires_seed_and_reports_starts():
    classes, wide = _synthetic()
    m = cm.LatentClass(classes, [("f1",), ("f2",), ("f3",)])
    with pytest.raises(ValueError):
        m.fit_em(wide)
    diag = m.fit_em(wide, n_starts=5, seed=7)
    assert len(diag["loglik"]) == 5 and 0 < diag["share_at_best"] <= 1
    assert m.pi.sum() == pytest.approx(1)
    assert m.posterior(wide).sum(axis=1).round(6).eq(1).all()


def test_fit_pi_moves_prevalence_with_rows_fixed():
    classes, train = _synthetic(seed=1)
    m = cm.LatentClass(classes, [("f1", "f2"), ("f3",)]).fit_supervised(train)
    rng = np.random.default_rng(3)
    target = train[(train.truth != "host") | (rng.random(len(train)) < 0.25)].reset_index(drop=True)
    before = m.pi.copy()
    m.fit_pi(target)
    assert m.pi[2] < before[2]


def test_soft_vote_rows_sum_to_one():
    wide = pd.DataFrame(
        dict(f1=["EBV-1", "AMB", "NS"], f2=["EBV-2", "host", "NS"], f3=["", "EBV-1", ""])
    )
    v = cm.soft_vote(wide, GROUP)
    assert v.sum(axis=1).round(9).eq(1).all()
    assert v.iloc[0].tolist() == pytest.approx([0.5, 0.5, 0.0])


def test_cell_summary_tail_and_seed():
    wide = pd.DataFrame(dict(cb=["A", "A", "B"]))
    post = pd.DataFrame(dict(v=[0.5, 0.5, 0.0]))
    with pytest.raises(ValueError):
        cm.cell_summary(wide, post, "v")
    out = cm.cell_summary(wide, post, "v", seed=1).set_index("cb")
    assert out.loc["A", "expected"] == 1.0 and out.loc["A", "p_ge_1"] == pytest.approx(0.75)
    assert out.loc["B", "p_ge_1"] == 0.0


def test_protected_and_finished_run_guards(tmp_path):
    with pytest.raises(ValueError):
        common.refuse_protected("/data/GSE336913/x")
    with pytest.raises(ValueError):
        common.fresh_dir("/x/round_2026-11-26_cmp_simpleaf/new")
    common.refuse_protected(
        "/data/round_2026-11-27_param_grid/rev02/x"
    )  # V02 must not match inside a word
    d = common.fresh_dir(tmp_path / "ok")
    (d / "f").write_text("x")
    with pytest.raises(FileExistsError):
        common.fresh_dir(d)


def test_simulator_primitives():
    rng = np.random.default_rng(0)
    assert sim.revcomp("AACG") == "CGTT"
    assert sim.mutate("ACGT" * 1000, 0.0, rng) == "ACGT" * 1000
    m = sim.mutate("ACGT" * 5000, 0.05, rng)
    assert 0.04 < np.mean([a != b for a, b in zip(m, "ACGT" * 5000)]) < 0.06
    loads = sim.draw_loads(rng, 500, dict(median=20, sigma=1.0, min=1, max=100))
    assert loads.min() >= 1 and loads.max() <= 100 and loads.dtype.kind == "i"
    read, exp, got = sim.add_phred_errors("A" * 100, "+" * 100, rng)  # Q10: 10 % errors
    assert exp == pytest.approx(10.0) and 0 <= got <= 30 and len(read) == 100


def test_recall_precision_min_form_keeps_swaps_visible():
    est = pd.Series({"c1": 3, "c2": 0})  # cell c1: 3 called EBV-2 although truth is EBV-1
    true = pd.Series({"c1": 0, "c2": 3})
    r = sa.recall_precision(est, true)
    assert r == dict(recall=0.0, precision=0.0)
    assert sa.recall_precision(pd.Series({"c": 5}), pd.Series({"c": 4})) == dict(
        recall=1.0, precision=0.8
    )


def test_wrong_sibling_share_and_bleed_matrix():
    calls = pd.DataFrame(
        dict(
            truth=["EBV-1", "EBV-1", "EBV-2", "host"],
            pred=["EBV-1", "EBV-2", "EBV-2", "EBV-1"],
            weight=[1, 1, 2, 1],
        )
    )
    assert sa.wrong_sibling_share(calls, GROUP) == pytest.approx(
        1 / 5
    )  # host-called-virus is not sibling bleed
    mat = sa.bleed_matrix(calls, GROUP).set_index(["truth", "pred"]).n
    assert mat[("EBV-1", "EBV-2")] == 1 and mat[("host", "EBV-1")] == 1


def test_poisson_ci_and_fp_rate():
    lo, hi = sa.poisson_ci(0)
    assert lo == 0 and hi == pytest.approx(3.689, abs=0.01)
    lo, hi = sa.poisson_ci(19)
    assert lo < 19 < hi
    assert sa.fp_per_10k(19, 5000)["per_10k"] == pytest.approx(38.0)


def test_auroc_and_ap():
    assert sa.auroc([0.9, 0.8, 0.2, 0.1], [1, 1, 0, 0]) == 1.0
    assert sa.auroc([0.5, 0.5], [1, 0]) == 0.5
    assert sa.average_precision([0.9, 0.8, 0.2, 0.1], [1, 0, 1, 0]) == pytest.approx(
        (1 + 2 / 3) / 2
    )


def test_pareto_and_frequency():
    t = pd.DataFrame(dict(arm=["a", "b", "c"], bleed=[0.1, 0.2, 0.05], recall=[0.9, 0.9, 0.5]))
    assert sa.non_dominated(t, ["bleed"], ["recall"]).tolist() == [
        True,
        False,
        True,
    ]  # b is beaten by a
    freq = sa.non_dominated_frequency([t, t], ["bleed"], ["recall"])
    assert freq.to_dict() == {"a": 1.0, "b": 0.0, "c": 1.0}


def test_paired_share_diff_detects_a_real_difference():
    rng = np.random.default_rng(0)
    n = 400
    base = dict(library="L", cb=[f"c{i}" for i in range(n)], umi="u", truth="EBV-1", weight=1.0)
    a = pd.DataFrame(dict(base, pred=np.where(rng.random(n) < 0.3, "EBV-2", "EBV-1")))
    b = pd.DataFrame(dict(base, pred=np.where(rng.random(n) < 0.02, "EBV-2", "EBV-1")))
    res = sa.paired_share_diff(a, b, GROUP, 300, seed=1)
    assert res["diff"] > 0.15 and not res["tie"]
    same = sa.paired_share_diff(b, b, GROUP, 100, seed=1)
    assert same["tie"] and same["diff"] == 0


def test_consensus_fit_eval_end_to_end(tmp_path):
    import consensus_fit as cf

    tables = {}
    for name, seed in (("tr", 1), ("va", 2), ("te", 3)):
        classes, t = _synthetic(n=3000, seed=seed)
        tables[name] = t.assign(
            cb=[f"c{i % 60}" for i in range(len(t))],
            umi=[str(i) for i in range(len(t))],
            n_umis_f2=1,
        )
    splits = dict(train=["tr"], validation=["va"], test=["te"])
    out = tmp_path / "o"
    out.mkdir()
    calls, metrics, bins, ablation, diag = cf.evaluate(tables, splits, GROUP, seed=5, out=out)
    assert {"single_f1", "C0_soft_vote", "M0_dawid_skene", "M1_f1+f2+f3"} <= set(calls.arm)
    assert set(ablation.subset) == set(cf.ABLATIONS)
    assert metrics.log_loss.notna().all() and (out / "m1.pkl").exists()
    # adding the independent family cannot make the held-out log-loss worse than k-mer families alone
    ll = metrics.set_index("arm").log_loss
    assert ll["M1_f1+f2+f3"] < ll["M1_f1+f2"]


def test_figures_render(tmp_path):
    import figs_param_consensus as fg

    tables = dict(
        pareto=pd.DataFrame(
            dict(arm=["a", "b"], bleed=[0.1, 0.2], recall=[0.9, 0.8], fp_per_10k=[1.0, 2.0])
        ),
        bleed=pd.DataFrame(
            dict(arm=["a", "a", "b"], library=["L1", "L2", "L1"], share=[0.1, 0.2, 0.3])
        ),
        mock_fp=pd.DataFrame(
            dict(
                arm=["a", "a"],
                virus=["v", "v"],
                kind=["molecules", "cells"],
                per_10k=[4.0, 2.0],
                lo=[2.0, 1.0],
                hi=[6.0, 4.0],
            )
        ),
        reliability=pd.DataFrame(
            dict(arm=["a", "a"], confidence=[0.5, 0.9], accuracy=[0.4, 0.8], n=[5, 5])
        ),
        ablation=pd.DataFrame(
            dict(subset=["f1", "f1+f2"], log_loss=[0.3, 0.2], wrong_sibling_share=[0.1, 0.05])
        ),
        resolution=pd.DataFrame(
            dict(
                library=["L"] * 4,
                resolution=["cr-like", "parsimony"] * 2,
                small_thresh=[0, 0, 100, 100],
                share=[0.1, 0.05, 0.1, 0.06],
            )
        ),
        runtime=pd.DataFrame(dict(arm=["a", "b"], elapsed_s=[600, 1200], maxrss_gb=[10, 20])),
        recall_load=pd.DataFrame(
            dict(arm=["a"] * 2, load=[1, 10], recall=[0.5, 0.9], lo=[0.4, 0.8], hi=[0.6, 1.0])
        ),
    )
    for name, frame in tables.items():
        fg.FIGS[name](frame, tmp_path)
    assert len(list(tmp_path.glob("fig_*.png"))) == len(tables)


# Slurm drivers: a failing interpreter or a missing PIN must fail the job, not look COMPLETED.
DRIVERS = Path(__file__).resolve().parents[1] / "scripts" / "param_consensus"


def _run_sweep(tmp_path, fake_py_body, pin):
    fake = tmp_path / "fakepy"
    fake.write_text(f"#!/usr/bin/env bash\n{fake_py_body}\n")
    fake.chmod(0o755)
    env = {"PATH": "/usr/bin:/bin", "PY": str(fake), "HOME": str(tmp_path)}
    if pin:
        env["PIN"] = str(tmp_path)
    return subprocess.run(
        ["bash", str(DRIVERS / "vs_multimap_sweep.sh"), str(tmp_path / "run"), str(tmp_path / "out"), "equal"],
        env=env,
        capture_output=True,
        text=True,
    )


def test_vs_sweep_exits_nonzero_when_the_interpreter_fails(tmp_path):
    r = _run_sweep(tmp_path, "exit 1", pin=True)
    assert r.returncode != 0
    assert "FAILED equal" in (tmp_path / "out" / "failed.txt").read_text()


def test_vs_sweep_exits_zero_when_every_method_passes(tmp_path):
    r = _run_sweep(tmp_path, "exit 0", pin=True)
    assert r.returncode == 0, r.stderr


def test_vs_sweep_fails_fast_without_pin(tmp_path):
    r = _run_sweep(tmp_path, "exit 0", pin=False)
    assert r.returncode != 0
    assert "PIN" in r.stderr
    assert not (tmp_path / "out").exists()


def test_no_driver_uses_bare_python():
    for sh in DRIVERS.glob("*.sh"):
        for line in sh.read_text().splitlines():
            code = line.split("#", 1)[0]
            assert not re.search(r"(^|[\s\"'=(])python3?\s", code), (sh.name, line)
