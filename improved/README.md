# Looking for the Ladder (Iscenko and Curto Millet, EIG, January 2026): code written from the paper

The authors published no code and no data. This folder holds Python code written from the paper's text for its
Chart 1 ("Evolution of Job Postings by AI Exposure Quintile"): monthly job postings of each AI exposure quintile,
each divided by its April 2022 value. Every choice the paper does not state is a switch.

What ran on real data: only the exposure block (score and quintile of each six-digit SOC occupation), on the public
package of Eloundou, Manning, Mishkin and Rock (2024). The postings code has NEVER been run on real postings: the
paper uses Lightcast Job Posting Analytics, which is commercial, and no public file gives monthly postings by
six-digit SOC. It was run only on a made-up file, to show that it executes.

## Scripts (Python 3 with pandas, numpy, matplotlib, openpyxl; run with python3 -I)
- code/00_check_rating.py PACKAGE.zip occ_level.csv OUT.txt: recomputes the occupation scores from the package's
  task file (data/full_labelset.tsv) and compares them with occ_level.csv. Finding: the released dv_rating_beta is
  the core-weighted score (Core tasks weighted 2), not the equal-weight score; see out/rating_check.txt.
- code/01_quintiles.py: equal-weight GPT-4 beta per O*NET-SOC code, six-digit codes, quintiles. Writes
  out/score_equal_weight.csv, out/quintiles_<switches>.csv and out/quintile_summary_<switches>.csv.
  Example: python3 -I code/01_quintiles.py --zip inputs/GPTs-are-GPTs-main.zip --occ inputs/occ_level.csv
  --oes inputs/national_M2022_dl.xlsx --out out
- code/02_canaries_check.py: a diagnostic. Parses the Canaries paper's appendix Tables A.2 to A.6 (top 50
  occupations by ADP employment in each quintile), matches the names to codes (exact title, the name before
  "(incl.", then code/canaries_hand_map.csv) and cross-tabulates against our quintiles. Not a match: another
  paper, other occupations (ADP, SOC 2010), its own quintile cut.
- code/03_postings_index.py: postings by quintile and month, the index at April 2022, the chart. Writes index.csv,
  dropped.csv and chart1.png to the folder given.
- test/run_test.sh: builds a made-up postings file, runs 01 and 03 on it, checks four things, writes
  test/RESULT.txt and deletes the made-up files. Run: PYTHON=python3 bash test/run_test.sh

## Input a holder of the Lightcast data must supply (for 03_postings_index.py)
A CSV with columns month (YYYY-MM), soc (six-digit SOC code, 15-1252 or 151252), postings (count of new postings in
the month) and, for Chart 2, experience (Junior, Intermediate, Senior). One line per month and code (and bucket).
Lines starting with # are skipped. First run 01_quintiles.py with --postings on that file (FRAME=postings), then
03_postings_index.py with --quintiles on the quintile file it writes.

## Switches (default first; source line in the paper's saved text, PAPER, or in the Canaries paper and dashboard)
| Switch | Default | Alternatives | Source |
|---|---|---|---|
| RATING | equal: equal-weight GPT-4 beta, plain mean over tasks from full_labelset.tsv (E0 0, E1 1, E2 and E3 0.5) | file: dv_rating_beta of occ_level.csv (core-weighted, as released) | PAPER lines 305 to 306, "GPT-4 beta scores and an equal weight scheme"; the package notebook's equal_weight |
| SUBCODE | mean over O*NET-SOC sub-codes | first: the .00 code, else the first sub-code | not stated (Canaries "convert the occupations to 6-digit SOC codes", CAN lines 222 to 225) |
| FRAME | auto: the codes in the postings file when one is given, else all 798 codes | all; oes (codes with an OES May 2022 detailed line, 771) | not stated |
| CUT | count: equal number of occupations per quintile | emp: equal OES May 2022 employment per quintile (codes with no OES line dropped) | Canaries dashboard: "we weight all occupations equally, rather than by employment counts" (DASH line 163); not stated in PAPER |
| TIES | qcut: quantile edges on the score, tied scores kept together | rank: order by score then code, equal counts | not stated |
| XWALK | none | a two-column crosswalk file (from, to) | not stated in PAPER (Canaries crosswalks SOC 2018 to 2010, CAN lines 222 to 225) |
| EXPERIENCE | all buckets | Junior, Intermediate or Senior (Chart 2) | PAPER lines 301 to 303 |
| BASE | 2022-04 | any month | Chart 1 axis label "Indexed at Apr 2022 = 1" and note |
| START, END | 2020-01, 2025-03 (plot only; index.csv keeps every month) | any months | read on the Chart 1 image; data run 2019-09 to 2025-08 (PAPER line 299) |
| dropping | postings with no code, or a code with no score, are dropped and counted per month in dropped.csv | none | not stated |

"Equal weight scheme" is read as the weighting of tasks within the score only (the package's own term). The cut
default rests on the dashboard line. See CHOICES.md.

## Results on real public data (exposure block only)
- out/rating_check.txt: 923 codes. The released dv_rating_beta equals the core-weighted mean of the task beta at
  every code (gap at most 2.2e-16) and differs from the equal-weight mean at 690 codes (largest gap 0.107). Example:
  11-1011.00 Chief Executives, 31 tasks, equal weight 14/31 = 0.4516, released 23/50 = 0.46.
- Quintiles at the defaults: 798 six-digit codes; 160, 172, 147, 171 and 148 per quintile (the counts differ
  because 50 codes score exactly 0.5 and 16 exactly 0.25, on quintile edges, and ties stay together).
- Canaries diagnostic (out/canaries_diagonal.txt): 250 names parsed, 239 matched; same quintile 0.885 (RATING equal,
  CUT count), 0.772 (equal, emp), 0.927 (file, count), 0.776 (file, emp).

## Targets for a holder of the data (from the paper; Chart 1 values read by eye on a raster image)
- The postings file must first give the paper's totals: 767 six-digit SOC codes, about 238 million postings, about
  3.3 million a month, September 2019 to August 2025 (PAPER lines 298 to 300).
- Every quintile is 1 in April 2022 by construction.
- Top quintile, read by eye: 1.0 in March and April 2022, about 0.73 in November 2022, about 0.68 in January 2023,
  about 0.49 in November 2023, about 0.59 in March 2025. Proposed match rule (not confirmed): the top quintile peaks
  in March or April 2022, its November 2023 value is within 4 percent of 0.49, and every quintile moves in the same
  direction as on the chart between April 2022 and November 2023.
- Not a target: the Canaries dashboard's ADP employment shares by quintile (6.4, 13.7, 13.9, 27.7, 38.3 percent,
  DASH line 164).
- Not built: the paper's "approximately 38 percent" of quintile 5 workers in three sectors against "less than 2
  percent" in quintile 1 (PAPER lines 141 to 146, 2023 Census data).

## Files
inputs/ (copies with SOURCES.txt and sha256), code/, test/ (run_test.sh, make_madeup.py, RESULT.txt), out/,
notes.md (the implementer's notes), CHOICES.md (the switches and the coordinating agent's answers).
