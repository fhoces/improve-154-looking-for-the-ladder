# Improvement of "Looking for the Ladder: Is AI Impacting Entry-Level Jobs?" (Iscenko and Curto Millet)

Economic Innovation Group, January 14, 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 9 December 2026. It holds code, notes and a test on made-up postings, and no data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published no code or data, and where we looked | (nothing of the authors' to copy) |
| `improved/` | Python code for the chain to Chart 1 (job postings by AI exposure quintile, indexed to April 2022), every unstated choice a switch, and a test | the census project |

## How to get the data

- **Exposure scores** (public): the Eloundou et al. (2024) package, https://github.com/openai/GPTs-are-GPTs (the task
  file `data/full_labelset.tsv` gives the equal-weight score the essay names).
- **Occupation employment** (public, only for two switches): BLS OEWS May 2022, https://www.bls.gov/oes/tables.htm.
- **Job postings** by occupation and month: Lightcast, sold by subscription (https://lightcast.io/). Not obtained.

Hashes of the copies used are in `improved/inputs/SOURCES.txt`; put the public files in `improved/inputs/`.

## Running

Python 3 with pandas and openpyxl. From `improved/`:

    python3 -I code/01_quintiles.py --zip inputs/GPTs-are-GPTs-main.zip --occ inputs/occ_level.csv --out out
    bash test/run_test.sh      # made-up postings, execution test only

With postings: `code/03_postings_index.py`, as described in `improved/README.md`.
