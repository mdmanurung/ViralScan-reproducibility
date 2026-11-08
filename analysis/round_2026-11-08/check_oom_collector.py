"""Run the collector's success, OOM, missing-output and malformed-summary check."""
import csv
import runpy
import tempfile
from pathlib import Path

collect = runpy.run_path(str(Path(__file__).with_name("collect_oom_retry.py")))["collect"]
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    rows = [dict(dataset="D", sample="S" + str(i), arm="A", virus="Virus 1") for i in range(4)]
    with (root / "calls.tsv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)
    for i in [0, 3]:
        evidence = root / "outputs" / ("D__S" + str(i) + "__A__Virus_1")
        evidence.mkdir(parents=True)
        (evidence / "molecule_verdict_summary.tsv").write_text("scope\tverdict\tmolecules\ncounted\tvirus_best\t7\ncounted\tunaligned\t2\nall\tvirus_best\t9\n")
        (evidence / "read_verdict_summary.tsv").write_text("verdict\treads\nvirus_best\t12\n")
        (evidence / "interpretation_flags.tsv").write_text("flag\tstatus\nhost_homology\tnot_flagged\n")
    malformed = root / "outputs/D__S3__A__Virus_1/molecule_verdict_summary.tsv"
    malformed.write_text(malformed.read_text() + "counted\tvirus_best\t5\n")
    statuses, counts, hashes = collect(root, {0: "COMPLETED", 1: "OUT_OF_MEMORY", 2: "COMPLETED", 3: "COMPLETED"})
    if [r["collection_status"] for r in statuses] != ["collected", "not_collected", "incomplete", "invalid_summary"]:
        raise RuntimeError("failed, missing or malformed outputs were lost or treated as collected")
    if [r["molecules"] for r in counts] != ["7", "2", "9"] or len(hashes) != 3:
        raise RuntimeError("source counts or evidence hashes changed")
print("PASS: successful, OOM, missing and malformed rows stay distinct; exact source counts retained")
