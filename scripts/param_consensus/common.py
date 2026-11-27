"""PARAM-CONSENSUS-01 shared helpers (explore / development only).

Purpose: protected-data guard, finished-run-dir guard, table I/O and the label vocabulary
         shared by the simulator, joiner, consensus model and scorer.
Run:     imported by the other scripts in this folder; not run directly.
Inputs:  none
Outputs: none
"""

import gzip
import re
from pathlib import Path

import pandas as pd

LABEL = "explore / development"  # stamped on every table and figure; nothing here picks a default

# Protected accessions (house rules 2026-11-27). A path or id containing one is refused.
PROTECTED = [
    "GSE182227",
    "GSE166766",
    "GSE268542",
    "GSE120926",
    "GSE184257",
    "GSE139324",  # EVID-06 set and its reserve
    "GSE336913",  # influenza V03
    "pbmc_10x_healthy_v3",  # H01
    "ANDET-08",
    "SENS-CAL-01",
    "SENS-07",
    "CAL-08",
    "holdout",  # H02/H03 and protocol partitions
    "V02",
    "V04",  # Track B until LOCK-02
]
FINISHED_RUN_ROOTS = [
    "round_2026-11-26_b1_functional_r2",
    "round_2026-11-26_cmp_simpleaf",
    "round_2026-11-26_new_datasets",
    "round_2026-11-27_bc1_chemfix",
]
GRID_ROOT = "round_2026-11-27_param_grid"

# Observation labels shared by every family. "AMB" = candidate set holds >1 group virus.
HOST, AMB, NS = "host", "AMB", "NS"


def refuse_protected(*paths_or_ids):
    """Raise if any path or id names protected data."""
    for item in paths_or_ids:
        text = str(item)
        hit = [
            p
            for p in PROTECTED
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(p)}(?![A-Za-z0-9])", text, flags=re.I)
        ]
        if hit:
            raise ValueError(f"protected data refused: {text!r} matches {hit}")


def refuse_finished_run(out_path):
    """Raise if an output path sits inside a finished run root."""
    text = str(out_path)
    hit = [r for r in FINISHED_RUN_ROOTS if r in text]
    if hit:
        raise ValueError(f"never write into a finished run dir: {text!r} is under {hit}")


def fresh_dir(path):
    """Create a new output dir; refuse a finished-run root and an existing non-empty dir."""
    path = Path(path)
    refuse_finished_run(path)
    if path.exists() and any(path.iterdir()):
        raise FileExistsError(f"run dir exists and is not empty: {path}")
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_table(path):
    """Read tsv, tsv.gz or parquet into a data frame (parquet needs pyarrow)."""
    path = Path(path)
    if path.suffix == ".parquet":
        return pd.read_parquet(path)
    return pd.read_csv(path, sep="\t", dtype=str, keep_default_na=False)


def write_table(frame, path):
    """Write tsv.gz or parquet by extension."""
    path = Path(path)
    if path.suffix == ".parquet":
        frame.to_parquet(path, index=False)
    else:
        frame.to_csv(path, sep="\t", index=False, compression="infer")


def read_fasta(path, headers=None):
    """Return {first token of header: sequence} from a fasta or fasta.gz.

    Pass a dict as ``headers`` to also collect {first token: full header line}.
    """
    opener = gzip.open if str(path).endswith(".gz") else open
    seqs, name = {}, None
    with opener(path, "rt") as handle:
        for line in handle:
            line = line.rstrip()
            if line.startswith(">"):
                name = line[1:].split()[0]
                seqs[name] = []
                if headers is not None:
                    headers[name] = line[1:]
            elif name is not None:
                seqs[name].append(line)
    return {key: "".join(parts).upper() for key, parts in seqs.items()}
