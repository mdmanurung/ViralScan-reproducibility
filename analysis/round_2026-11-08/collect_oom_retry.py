"""Collect small retry summaries after the array ends; preserve failed and missing rows.

Run: python collect_oom_retry.py RETRY_ROOT ARRAY_JOB_ID
Writes RETRY_ROOT/collection once. No thresholds, calls, primary data or retry outputs change.
"""

import csv
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def collect(root, states):
    statuses, molecules, hashes = [], [], []
    for i, call in enumerate(read(root / "calls.tsv")):
        name = "__".join([call["dataset"], call["sample"], call["arm"], re.sub(r"[^A-Za-z0-9]+", "_", call["virus"]).strip("_")])
        evidence = root / "outputs" / name
        status = dict(retry_row=i, dataset=call["dataset"], sample=call["sample"], arm=call["arm"], virus=call["virus"], execution_state=states.get(i, "UNRESOLVED"), collection_status="not_collected", detail="", evidence_dir=str(evidence))
        statuses.append(status)
        if status["execution_state"] != "COMPLETED":
            status["detail"] = "execution did not complete successfully"
            continue
        files = [evidence / name for name in ["molecule_verdict_summary.tsv", "read_verdict_summary.tsv", "interpretation_flags.tsv"]]
        missing = [p.name for p in files if not p.is_file() or not p.stat().st_size]
        if missing:
            status.update(collection_status="incomplete", detail="missing: " + ", ".join(missing))
            continue
        try:
            rows = read(files[0])
            if not rows or not any(r.get("scope") == "counted" for r in rows):
                raise ValueError("missing counted scope")
            keys = set()
            for row in rows:
                key = (row["scope"], row["verdict"])
                if key in keys or not row["molecules"].isdigit():
                    raise ValueError("duplicate key or invalid molecule count")
                keys.add(key)
        except (ValueError, KeyError, csv.Error) as error:
            status.update(collection_status="invalid_summary", detail=str(error))
            continue
        identity = {k: status[k] for k in ["retry_row", "dataset", "sample", "arm", "virus"]}
        molecules.extend(dict(identity, scope=r["scope"], verdict=r["verdict"], molecules=r["molecules"]) for r in rows)
        hashes.extend(dict(retry_row=i, path=str(p), sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in files)
        status["collection_status"] = "collected"
    return statuses, molecules, hashes


def write(path, rows, fields):
    with path.open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    root, job = Path(sys.argv[1]), sys.argv[2]
    if not job.isdigit():
        raise ValueError("array job ID must be numeric")
    accounting = subprocess.check_output(["sacct", "-j", job, "-X", "--format=JobID,State,ExitCode,Elapsed,End", "-P"], text=True, timeout=30)
    states = {}
    for row in csv.DictReader(accounting.splitlines(), delimiter="|"):
        match = re.fullmatch(re.escape(job) + r"_(\d+)", row["JobID"])
        if match:
            states[int(match[1])] = row["State"]
    statuses, molecules, hashes = collect(root, states)
    output = root / "collection"
    output.mkdir(exist_ok=False)
    (output / "scheduler.tsv").write_text(accounting)
    write(output / "status.tsv", statuses, list(statuses[0]))
    write(output / "molecule_counts.tsv", molecules, ["retry_row", "dataset", "sample", "arm", "virus", "scope", "verdict", "molecules"])
    write(output / "evidence_hashes.tsv", hashes, ["retry_row", "path", "sha256"])
    complete = bool(statuses) and all(r["collection_status"] == "collected" for r in statuses)
    receipt = dict(captured_utc=datetime.now(timezone.utc).isoformat(), array_job_id=job, rows=len(statuses), collected=sum(r["collection_status"] == "collected" for r in statuses), complete=complete, adjudication="pending_user_review", collector_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), calls_sha256=hashlib.sha256((root / "calls.tsv").read_bytes()).hexdigest())
    (output / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(json.dumps(receipt))
    return 0 if complete else 1


if __name__ == "__main__":
    sys.exit(main())
