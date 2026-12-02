"""PARAM-CONSENSUS-01: per-molecule joiner across methods (families F1, F2, F3).

Purpose: put the three evidence families on one (CB, UMI) key, one row per molecule, with one observed label per
         family. Families: F1 kb/BUS candidate gene set (allocation-independent), F2 alevin-fry molecule dump
         (candidate_features), F3 genome alignment (conditional on kb; sibling role only).
         Rules (stats and feasibility reviews):
         - join exact (CB, UMI) first; duplicate keys inside one family are an error (many-to-one asserted);
         - "not seen" is label NS for F1 and F2 and missing for F3 (F3 only exists for molecules kb selected);
         - an F2 row stands for n_umis collapsed UMIs: weight n_umis is kept and scoring happens at one unit;
         - Hamming-1 UMI joins between F1 and F2 (same barcode, overlapping candidate virus sets) are optional,
           flagged route=hamming1 and never silently mixed with exact joins;
         - route accounting is written, so the join fraction is the first result of any run.
Run:     python join_molecules.py --f1 molecule_assignments.tsv.gz --f2 molecules.parquet [--f3 f3_molecules.tsv.gz] \
             --gene-virus gene_virus.tsv --group EBV-1 EBV-2 --out DIR [--truth truth_molecules.tsv.gz] [--hamming1]
Inputs:  F1 molecule_assignments.tsv.gz (barcode, umi, genes), F2 molecules.parquet or .tsv (cell_barcode, rep_umi, n_umis,
         candidate_features), F3 from bam_to_molecules.py, gene_virus.tsv (gene, virus; host genes absent), truth optional
Outputs: DIR/molecule_family_table.tsv.gz   cb, umi, f1, f2, f3, n_umis_f2, route, truth
         DIR/join_accounting.tsv            presence pattern and route counts
"""

import argparse
import re

import pandas as pd

from common import AMB, HOST, NS, fresh_dir, read_table, refuse_protected

BND, OTHER = "BND", "OTHER"  # host and virus in one candidate set; virus outside the group
SPLIT = r"[;,|]"


def label_candidates(candidates, gene_virus, group):
    """Observed label of a candidate gene set for one sibling group."""
    genes = [g for g in re.split(SPLIT, candidates) if g]
    if not genes:
        return NS
    viruses = {gene_virus[g] for g in genes if g in gene_virus}
    in_group = viruses & set(group)
    host = any(g not in gene_virus for g in genes)
    if len(in_group) > 1:
        return AMB
    if len(in_group) == 1:
        return BND if host or (viruses - in_group) else next(iter(in_group))
    return OTHER if viruses else HOST


def family_table(frame, cb, umi, cand, gene_virus, group, weight=None):
    """Reduce one family to cb, umi, label (+ weight); the key must be unique."""
    out = pd.DataFrame(
        dict(cb=frame[cb].astype(str), umi=frame[umi].astype(str), cands=frame[cand].astype(str))
    )
    out["label"] = [label_candidates(c, gene_virus, group) for c in out.cands]
    out["weight"] = frame[weight].astype(int).to_numpy() if weight else 1
    if out.duplicated(["cb", "umi"]).any():
        raise ValueError("duplicate (cb, umi) inside one family: the join must stay many-to-one")
    return out


def hamming1(a, b):
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def hamming1_pairs(a_only, b_only, gene_virus):
    """Pair F1-only with F2-only keys of one barcode: UMIs differ by 1 base and candidate virus sets overlap."""
    pairs = []
    by_cb = b_only.groupby("cb")
    for row in a_only.itertuples():
        if row.cb not in by_cb.groups:
            continue
        va = {gene_virus[g] for g in re.split(SPLIT, row.cands) if g in gene_virus}
        for cand in by_cb.get_group(row.cb).itertuples():
            vb = {gene_virus[g] for g in re.split(SPLIT, cand.cands) if g in gene_virus}
            if hamming1(row.umi, cand.umi) and va & vb:
                pairs.append((row.cb, row.umi, cand.umi))
                break
    return pairs


def join_families(f1, f2, f3=None, gene_virus=None, use_hamming1=False):
    """Return (wide table, accounting). f1, f2, f3 are outputs of family_table (f3 has label only)."""
    wide = (
        f1[["cb", "umi", "label"]]
        .rename(columns={"label": "f1"})
        .merge(
            f2[["cb", "umi", "label", "weight"]].rename(
                columns={"label": "f2", "weight": "n_umis_f2"}
            ),
            on=["cb", "umi"],
            how="outer",
            validate="1:1",
            indicator=True,
        )
    )
    wide["route"] = (
        wide["_merge"]
        .map({"both": "exact", "left_only": "f1_only", "right_only": "f2_only"})
        .astype(str)
    )
    wide = wide.drop(columns="_merge")
    if use_hamming1:
        left = f1.merge(wide.loc[wide.route == "f1_only", ["cb", "umi"]], on=["cb", "umi"])
        right = f2.merge(wide.loc[wide.route == "f2_only", ["cb", "umi"]], on=["cb", "umi"])
        for cb, u1, u2 in hamming1_pairs(left, right, gene_virus):
            i1 = wide.index[(wide.cb == cb) & (wide.umi == u1)][0]
            i2 = wide.index[(wide.cb == cb) & (wide.umi == u2)][0]
            wide.loc[i1, ["f2", "n_umis_f2", "route"]] = [
                wide.at[i2, "f2"],
                wide.at[i2, "n_umis_f2"],
                "hamming1",
            ]
            wide = wide.drop(index=i2)
        wide = wide.reset_index(drop=True)
    wide["f1"] = wide.f1.fillna(NS)
    wide["f2"] = wide.f2.fillna(NS)
    wide["n_umis_f2"] = wide.n_umis_f2.fillna(0).astype(int)
    if f3 is not None:
        f3 = f3.rename(columns={"ub": "umi"})
        if f3.duplicated(["cb", "umi"]).any():
            raise ValueError("duplicate (cb, umi) in F3")
        wide = wide.merge(
            f3[["cb", "umi", "label"]].rename(columns={"label": "f3"}),
            on=["cb", "umi"],
            how="left",
            validate="m:1",
        )
        wide["f3"] = wide.f3.fillna("")  # empty = not selected by kb, treated as missing
    else:
        wide["f3"] = ""
    acc = (
        wide.assign(f1_seen=wide.f1 != NS, f2_seen=wide.f2 != NS, f3_seen=wide.f3 != "")
        .groupby(["f1_seen", "f2_seen", "f3_seen", "route"])
        .size()
        .rename("n_molecules")
        .reset_index()
    )
    return wide, acc


def attach_truth(wide, truth):
    """Add truth by exact observed (CB, UMI): the virus label, or HOST when no truth row exists."""
    t = truth.rename(columns={"source_virus": "truth"})[["cb", "umi", "truth"]]
    if t.duplicated(["cb", "umi"]).any():
        raise ValueError("duplicate (cb, umi) in truth")
    out = wide.merge(t, on=["cb", "umi"], how="left", validate="m:1")
    out["truth"] = out.truth.fillna(HOST)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--f1", required=True)
    ap.add_argument("--f2", required=True)
    ap.add_argument("--f3", default=None)
    ap.add_argument("--gene-virus", required=True)
    ap.add_argument("--group", nargs="+", required=True)
    ap.add_argument("--truth", default=None)
    ap.add_argument("--hamming1", action="store_true")
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    refuse_protected(args.f1, args.f2, args.out)
    out = fresh_dir(args.out)
    gv = dict(pd.read_csv(args.gene_virus, sep="\t", dtype=str).itertuples(index=False))
    f1 = family_table(read_table(args.f1), "barcode", "umi", "genes", gv, args.group)
    f2 = family_table(
        read_table(args.f2),
        "cell_barcode",
        "rep_umi",
        "candidate_features",
        gv,
        args.group,
        weight="n_umis",
    )
    f3 = read_table(args.f3) if args.f3 else None
    wide, acc = join_families(f1, f2, f3, gv, args.hamming1)
    if args.truth:
        wide = attach_truth(wide, read_table(args.truth).rename(columns={"cb": "cb"}))
    wide.to_csv(out / "molecule_family_table.tsv.gz", sep="\t", index=False)
    acc.to_csv(out / "join_accounting.tsv", sep="\t", index=False)


if __name__ == "__main__":
    main()
