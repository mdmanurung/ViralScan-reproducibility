# Comparator environments and input contracts (CMP-04, CMP-05, CMP-06)

Built 2026-12-21 on branch `codex/cmp-envs`. No real data has run through any tool yet.
Every tool was checked with `--help` or a no-argument call only.

## Summary

| Tool | Version pin | Env path | Lock sha256 (explicit conda list) |
|---|---|---|---|
| Venus | `aicb-ZhangLabs/Venus` commit `894e8440aaa9f3fb5ca215a072c80592fa5d2217` (2024-06-10, no release tags, no LICENSE file) | `/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/bench_venus` | `9b46f305165ffc544e13f1db2a10fee0dd5155509b73d7a59b850a36ec54ebf7` |
| Viral-Track | `PierreBSC/Viral-Track` commit `447be6ff0845b89db67f2e2bce2da169fa07ea5f` (2020-08-14, MIT) | `/exports/archive/hg-funcgenom-research/mdmanurung/conda/envs/bench_viraltrack` | `cd61778e90b95e7af5e5444e7462232a22de709bab5195cfdde6329aa6615f22` |
| ViralScan 2.2.0 | `viralscan-2.2.0.dist-info`, `Requires-Python >=3.9` (evonk's build, read-only) | `/exports/archive/hg-funcgenom-research/evonk/conda/envs/test_viralscan` (not copied) | `75451292f3bfb8de3dc7e96d42e10a0c08b27f2078a790d5201e99673c84d600` (conda-meta list, 362 packages) |

All locks are in `locks/`. Venus and Viral-Track have `*.conda_explicit.txt` (urls with md5), `*.conda_list.txt` and `*.pip_freeze.txt`; Viral-Track also has `bench_viraltrack.R_packages.tsv`.
The upstream code is not vendored here. Re-clone at the pinned commit.

## Venus

Source: paper Lee et al., PLoS Comput Biol 18(10):e1010636 (doi 10.1371/journal.pcbi.1010636); code link `https://github.com/aicb-ZhangLabs/Venus` taken from the paper's full text (Europe PMC, PMC9642901).
Env: created with micromamba 2.1.0 from the repo's own `reference_files/venus_spec-file.txt` (linux-64 explicit, 175 URLs, pinned 2021 builds). STAR 2.7.9a, samtools 1.12, trim_galore, cutadapt 3.4, python 3.9.4, pandas 1.3.0.
Not in the env: `mega-virus.fa` (the README links a Google Drive file, unpinned), human FASTA/GTF, the 10x whitelist. Each is a download that needs a checksum before use.

Input contract, as read from the code:

- Paired single-cell input: first file is cDNA, second is CB+UMI. Source: `src/module-detection/module-detection.md` ("Please put cDNA read as 1st arg, CB+UMI read as 2nd arg"); `module-detection.py` lines 27-28.
- CB and UMI are given as start and length, so the geometry is user-set: `--singleCellBarcode` and `--singleUniqueMolIdent` (`module-detection.py` lines 51-55). Test example is CB `1 16`, UMI `17 10`.
- The whitelist is a user file, `--singleWhitelist` (line 57). The README names `3M-february-2018.txt` (10x v3 3-prime whitelist) (`README.md` lines 33-41).
- Step 1 trims both reads with `trim_galore --trim-n --quality 5 --length 20` (`module-detection.py` lines 89-93). It runs on the CB+UMI read too. This is a design feature of the tool, not changed here.
- Step 2 maps to human with STARsolo `CB_UMI_Simple`, `--outReadsUnmapped Fastx` (lines 128-141). `--soloStrand` is not set (STAR default).
- Step 3 maps the unmapped reads to the virus index with `--outFilterMultimapNmax 1` and `CB_samTagOut` with `--soloCBmatchWLtype 1MM` (lines 148-170). Score and match cutoffs are 0.66 (`--sensitivity low`, default) or 0.33 (lines 175-180).
- Output counts SAM lines per virus contig and lists the CB of each line (lines 200-250). It does not collapse UMIs. The UMI is passed to STAR but the count step reads `Aligned.out.sam` lines only.
- `--virusChrRef` is a two-column TSV that maps contig id to species name (`module-detection.py` line 42, example `reference_files/virus_chr-ref.tsv`, 9574 rows). A custom virus reference needs its own TSV in the same format.
- Single-end and paired-end bulk input is also supported. Drop-seq is not mentioned.

Smoke: `module-detection.py --help`, `module-index.py --help`, `module-integration.py --help` all exit 0; `STAR --version` is 2.7.9a. Stderr is in `smoke/`.

## Viral-Track

Source: `https://github.com/PierreBSC/Viral-Track` (default branch `master`, last push 2020-08-14), paper Bost et al., Cell 2020.
Env: built with micromamba from conda-forge and bioconda only (`--override-channels`): r-base 3.6.3, Bioconductor 3.10-era packages (Biostrings 2.54.0, ShortRead 1.44.0, GenomicAlignments 1.22.0, Gviz 1.30.0, GenomicFeatures 1.38.0, Rsubread 2.0.0), doParallel 1.0.16, STAR 2.7.9a, samtools 1.16.1, StringTie 2.2.1, umi_tools 1.1.6. The README asks for Bioconductor 3.10, so R 3.6 was chosen to match. STAR is 2.7.9a, not the unspecified apt `rna-star`; this is a version choice, recorded here. `BiocManager` is not installed (not needed).
Not in the env: the ViruSite-style STAR host+virus index and `Virusite_annotation_file.txt`-format annotation for our panel. These are inputs we build per arm.

Input contract, as read from the code:

- One FASTQ per sample, listed one path per line in a target file. STAR is called with a single `--readFilesIn` (`Viral_Track_scanning.R` lines 229-231). The tool maps the cDNA read only.
- Single-cell barcodes must be moved into the read header before the run, with UMI-tools (`README.md` lines 53-56: "stop at step 3", "easy for droplet based techniques such as DROP-seq and 10X"). The tool has no barcode, UMI or whitelist argument.
- Fixed mapping parameters: `--twopassMode Basic --outFilterMatchNmin 35 --outFilterScoreMinOverLread 0.6 --outFilterMatchNminOverLread 0.6` (`Viral_Track_scanning.R` lines 229-231).
- Calling rule: more than `Minimal_read_mapped` reads (50 in `Parameters.txt`, line 308 of the scanning script) plus the QC filters described in `README.md` line 87 (sequence complexity 1.3, 10 percent of genome mapped).
- Cell demultiplexing is a separate script: `samtools merge`, Rsubread `featureCounts` with `primaryOnly = TRUE, allowMultiOverlap = TRUE`, then `umi_tools count --per-gene --per-cell` (`Viral_Track_cell_demultiplexing.R` lines 101-124). It needs a viral GTF.
- `Single_cell_metadata` is a plate-well file in the example `Parameters.txt`, not a 10x file.

Smoke: the R libraries load; `Rscript Viral_Track_scanning.R` with no arguments exits 1 after printing `Loading of the libraries.... done !` and failing on the missing parameter file, as expected. The repo has no tiny example data.

## ViralScan 2.2.0

Location: `/exports/archive/hg-funcgenom-research/evonk/conda/envs/test_viralscan`, owner `eevonk`, left unmodified. Python 3.12. The PyPI package `viralscan` 2.3.x belongs to someone else and is not used.
Record: `viralscan-2.2.0.dist-info/METADATA` sha256 `e21123b24e0daa02d87f7fcb0664c46ab2880d590d3e284f2db2bb6862362c12`; `RECORD` sha256 `8b03f2ac716a245e13b178c0f3e6fa8d8a68a5729b93177461865855b236ff0b`; hash of the installed `viralscan/` source tree (all non-pyc files, null-separated, sorted) `3473f74ea9570d6e1f287cb806b79fe9bd0d5ceb563652eaf850330a397f3aaf`.
`pip freeze` shows `ViralScan==2.2.0`, kb_python and snakemake as conda-built local files.
The package ships `kb` and `snakemake` and runs `snakemake --use-conda`, which needs a `conda` on PATH. The earlier A6 script (`scripts/backend_factorial/v220_arm.sbatch`) already handles this with a shim.

Input contract:

- Paired FASTQ (`-s1`, `-s2`), kb index (`-i`) and 8-column kb-ref `panel.t2g` (`-t`), viral-only GTF (`-gtf`). Technology is passed to kb: `-x`, default `10xv3` (`menu.py` line 71). Custom whitelist via `-w` (line 72).
- Chemistry coverage is whatever `kb`/kallisto supports; help text says `kb --list`.

Smoke: `viralscan --help` exits 0 (output in `smoke/viralscan_2.2.0_help.out`).

## Applicability by chemistry

Chemistries in the benchmark: 10x v2 5-prime, 10x v3 3-prime, Drop-seq. "Applicable" means the tool can take that read structure and give per-cell viral counts without patching the tool. It does not mean the result is correct; no run has been done.

| Tool | 10x v3 3-prime | 10x v2 5-prime | Drop-seq |
|---|---|---|---|
| Venus | Applicable. CB `1 16`, UMI `17 12` (the example uses `17 10`, a v2 length; the UMI is not used in counts anyway). Whitelist: README `3M-february-2018.txt`. | Unknown. Geometry (CB 16, UMI 10) and the v2 whitelist can be passed. The code never sets `--soloStrand`, and the viral step ignores strand, so it may work. Needs a run on real v2 5-prime data to confirm. | Unknown. CB 12 + UMI 8 and a barcode list can be passed as start and length. Whitelist file for Drop-seq is not defined by the tool (Drop-seq has no fixed whitelist). Not documented by the authors. |
| Viral-Track | Applicable after UMI-tools extraction to header (README lines 53-56). Barcode handling is outside the tool. | Applicable after the same step. Only the cDNA read is mapped, so read structure matters only for the extraction step. Strand in the demultiplexing step is not set by the script: unknown. | Applicable after UMI-tools extraction; README names DROP-seq (line 56). |
| ViralScan 2.2.0 | Applicable (kb `10xv3`, default). | Unknown. kb lists a `10xv2` technology, but 2.2.0 was not read for 5-prime strand handling. Not checked here. | Unknown. Depends on a kb technology string for Drop-seq and on 2.2.0 passing `-w`. Not checked here. |

Open points for the run steps:

- Venus per-cell calls come from SAM-line counts, not UMIs. Per-cell numbers are therefore read counts, not molecules, and cannot be compared one to one with ViralScan UMI counts. Report them as a different unit.
- Venus and Viral-Track both need a host+virus reference of their own format. The frozen panel reference (new, not yet built) feeds Venus through `--virusFASTA` plus a `virus_chr-ref.tsv`, and Viral-Track through a STAR host+virus index plus an annotation file. Panel parity with ViralScan is the user's decision; this note does not set it.
- Venus has no LICENSE file and no release tag. The commit is the only pin.
- Venus `mega-virus.fa` download link is a Google Drive file; hash it when fetched.

## Rerun

```
micromamba create -y -n bench_venus --file <Venus@894e8440>/reference_files/venus_spec-file.txt
micromamba create -y -n bench_viraltrack --file locks/bench_viraltrack.conda_explicit.txt
```
