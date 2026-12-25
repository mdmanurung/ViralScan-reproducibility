# Benchmark inputs, 2026-12-21 (list only)

Pinned public inputs for the ViralScan head-to-head benchmark. This folder holds
accessions, URLs and checksums only. The data sit on shared storage at
`/exports/archive/hg-funcgenom-research/mdmanurung/benchmark_data_2026-12-21`
(`MANIFEST.tsv` there has the same checksums plus the read count of each run's first file).

Files here:

- `inputs.tsv`: one row per downloaded or reused file (accession, file, bytes, sha256, md5, source URL, date, reads of first file).
- `ena_filereport_<GSE>_<PRJNA>.tsv`: full ENA run lists for the three GEO series, with ENA md5. Pins the other runs of each series without downloading them.

## Inputs

| Input | Role | Source | Status |
|---|---|---|---|
| 10x `pbmc_10k_v3` (VAL-04) | PBMC negative | `https://cf.10xgenomics.com/samples/cell-exp/3.0.0/pbmc_10k_v3/` (`pbmc_10k_v3_fastqs.tar`, 51,657,605,120 bytes; metrics, web summary, filtered matrix h5) | downloaded |
| `SRR8315713` HSV-1, Wyler 2019 | HSV-1 positive | ENA `ftp.sra.ebi.ac.uk/vol1/fastq/SRR831/003/SRR8315713/` | downloaded, ENA md5 checked |
| `SRR12682296` EBV, GSE158275 (SoRelle 2021) | EBV positive | ENA, run list in `ena_filereport_GSE158275_PRJNA664714.tsv` | reused by symlink from `viralscan_e2e_2026-12-16/inputs/ebv`, ENA md5 checked |
| `SRR20710641` HHV-6B, GSE210063 (Lareau 2023) | HHV-6B positive | ENA, run list in `ena_filereport_GSE210063_PRJNA863599.tsv` | reused by symlink from `viralscan_e2e_2026-12-16/inputs/hhv6b`, ENA md5 checked |
| `SRR12287751` to `SRR12287754`, GSE154900 | KSHV (BC-1) | ENA, run list in `ena_filereport_GSE154900_PRJNA647855.tsv` | downloaded, ENA md5 checked |

Published 10x metrics for `pbmc_10k_v3` (`pbmc_10k_v3_metrics_summary.csv`): 11,769 estimated cells,
638,901,019 reads, 54,286 mean reads per cell, 95.1% of reads in cells.

## Not downloaded

The other runs of GSE210063 (17 runs, about 0.45 TB) and GSE158275 (2 runs) are pinned in the
ENA run lists but not on disk. The benchmark plan uses only `SRR20710641` and `SRR12682296` from them.
`SRR20710651` has 0 reads in ENA.

## Notes

The 10x tar URL serves a multipart object, so its ETag is not an md5. The sha256 in `inputs.tsv` is of the file as downloaded.

Two ENA files failed their md5 check on the first download (`SRR8315713_1`, `SRR12287754_2`; right size, bad content).
Both were fetched again and match the ENA md5. The rows in `inputs.tsv` are from the good copies.
Total: 139.2 GB downloaded, 20.5 GB reused by symlink.
