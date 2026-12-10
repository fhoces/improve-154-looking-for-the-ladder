# Improvement report: Looking for the Ladder: Is AI Impacting Entry-Level Jobs?

| | |
|---|---|
| Study | Looking for the Ladder: Is AI Impacting Entry-Level Jobs? |
| Authors | Zanna Iscenko and Fabien Curto Millet, Economic Innovation Group (American Worker Project) |
| Version used | January 14, 2026 |
| Census score before | 3 of 7: method described in detail; no code or data published |
| Census score after | 4 of 7: code exists, but the postings are commercial, so it cannot be run to the essay's result; mark "our code" |
| Date | 9 December 2026 |
| Done by | Claude Opus 5.5, as the agent that wrote the code and as a second agent that advised it and checked the work, under the census project's improvement protocol |
| Cost | 4.03 dollars at list prices (writing the code and its test 2.70; search for materials, advice and checks 1.33). Writing the improvement plan cost 3.57 more |

## 1. Summary
The authors published no code, and their job postings are commercial. This repository adds Python code, written from
the essay, for the chain to its main output: Chart 1, monthly job postings by AI exposure quintile, indexed to April
2022. The exposure quintiles run on the real public files of Eloundou et al. (2024). The postings step ran only on
made-up data. The score rises from 3 to 4 of 7.

## 2. What the authors published
The essay, with no code or data. Details in `original/README.md`.

## 3. What was improved
- **Exposure score** (`improved/code/00_check_rating.py`, `01_quintiles.py`): the GPT-4 beta score with the equal weight
  scheme the essay names, computed from the package's task file, aggregated to six-digit occupations and cut into
  quintiles. Run on the public files.
- **Postings index** (`03_postings_index.py`): postings by quintile and month, divided by April 2022, with every dropped
  posting counted by reason.
- **A diagnostic** (`02_canaries_check.py`): the essay says it uses the same basis as Brynjolfsson, Chandar and Chen
  (2025). Our quintiles are compared with that paper's printed top occupations per quintile.
- **Every unstated choice as a switch**, with its source line (`improved/CHOICES.md`).

## 4. How it was checked
- A finding about a public file. The occupation file released with Eloundou et al. (`occ_level.csv`, column
  `dv_rating_beta`) is not the equal-weight score: it equals, at all 923 codes, a mean with core tasks counted twice.
  For chief executives it gives 23/50 = 0.46, against 14/31 = 0.45 for the plain mean. The code builds the
  equal-weight score from the task file by default and keeps the released column as a switch.
- On the public files, 798 occupations fall into quintiles of 160, 172, 147, 171 and 148. They are unequal because 50
  occupations score exactly 0.5 and 16 exactly 0.25, both on quintile edges, and tied scores stay together. Rerun by the
  second agent from a fresh copy of this repository: the same scores and quintiles.
- Against the comparison paper's printed lists (234 occupations matched by name): 88.5 percent fall in the same quintile
  and 99.6 percent within one. With the released file's score the share in the same quintile is 92.7 percent. This hints
  that the comparison paper used the released file, but it is not proof, and it is a diagnostic, not a match.
- A test on made-up postings (`improved/test/`), 4 of 4 checks: the index is 1 in April 2022 for every quintile, kept plus
  dropped postings equal the total every month, the bad lines and only those are dropped, and a second run gives the same
  file.

## 5. What it does not do
- It does not reproduce Chart 1: the postings were not available.
- It does not build the essay's 38 percent sector share (an optional part of the plan that would not change the score).

## 6. Choices the essay does not state
All in `improved/CHOICES.md`. The main ones: how O*NET sub-codes are combined into six-digit occupations, which
occupations the quintiles are cut over, whether quintiles hold equal numbers of occupations or of workers, and how tied
scores are split.

## 7. How to get the data
See the top README.

## 8. How to run it
Commands in the top README.

## 9. Files
- `original/`: a README on what the authors published and where we looked.
- `improved/`: the code, the hand map of occupation names for the diagnostic, the test, the code's README, choices,
  notes and sources.
