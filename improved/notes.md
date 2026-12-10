# Row 154, Looking for the Ladder: implementer's notes

PAPER = the saved text of the EIG PDF (database/text/154/1.txt in the project). CAN = the Canaries paper,
August 2026 revision (database/text/30/4.txt). DASH = the saved Canaries dashboard page (database/text/30/2.txt).
Line numbers refer to those files.

## Gate (action 1)
- 2026-12-09: gate run by the coordinating agent (WIKI section "Improvement log (2026-12-09, gate)"): the paper's
  EIG page holds the PDF only; the American Worker Project page answered 404; GitHub by authors' and research
  assistant's names and by title, Zenodo and Harvard Dataverse: nothing. Result: no package, no later version.
  The build goes ahead on the code-only route.

## The chain of Chart 1 (action 3), six lines with sources
1. Postings: Lightcast monthly counts of new postings by six-digit SOC, Sept 2019 to Aug 2025, 767 codes,
   about 238 million postings (PAPER lines 298 to 300). Commercial; not available here.
2. Exposure per occupation: Eloundou et al. (2024) package, "GPT-4 beta scores and an equal weight scheme"
   (PAPER lines 305 to 306), "the same basis ... as was used in Brynjolfsson et al. (2025)" (lines 306 to 307).
3. Six-digit codes from the 8-digit O*NET-SOC codes: Canaries "convert the occupations to 6-digit SOC codes"
   (CAN lines 222 to 225); how sub-codes combine is not stated anywhere.
4. Quintiles of occupations by exposure: PAPER names quintiles (line 92, chart legend) but not the cut; DASH line
   163: "When grouping occupations by exposure metrics, we weight all occupations equally, rather than by
   employment counts."
5. Monthly totals by quintile: "aggregate job postings data" (PAPER line 92); summing is our inference.
6. Index: each quintile's series divided by its April 2022 value (Chart 1 axis label "Number of Jobs, Indexed at
   Apr 2022 = 1" and note "Job posting numbers are shown relative to their peak in April 2022", PDF page 2);
   plotted January 2020 to about March 2025 (read on the chart image); no smoothing visible (our reading).

## Switches (action 6 list), each with its source
- RATING: dv_rating_beta (the package's GPT-4 beta, equal task weights). PAPER lines 305 to 306. Alternative:
  human_rating_beta (not stated as used; for sensitivity only).
- SUBCODE: mean over the O*NET-SOC sub-codes of a six-digit code (default) or first (the .00 code, else the
  first sub-code). Not stated (CAN lines 222 to 225 say only "convert ... to 6-digit SOC codes").
- FRAME: postings (the codes present in a postings file) when one is given, all 798 codes otherwise; oes (codes
  with a detailed line in OES May 2022). Not stated.
- CUT: count (equal number of occupations per quintile, default, DASH line 163) or emp (equal OES May 2022
  employment per quintile; codes with no OES line dropped). DASH line 163 for the default; emp not stated.
- TIES: qcut (quantile edges on the score, tied scores kept together, default) or rank (rank first, then equal
  counts). Not stated.
- XWALK: none by default; a two-column crosswalk file (from, to). Not stated (CAN lines 222 to 225 crosswalk
  2018 to 2010 for ADP codes; PAPER says nothing on the vintage of Lightcast codes).
- EXPERIENCE: all buckets by default; one of Junior, Intermediate, Senior for Chart 2. PAPER lines 301 to 303.
- BASE: 2022-04. Chart 1 axis label and note.
- START, END: 2020-01 and 2025-03 for the plot. Read on the chart image (the title says Jan 2022 to Mar 2025;
  the plot starts January 2020). Data run 2019-09 to 2025-08 (PAPER line 299).
- Dropping: postings with no code or no score dropped and counted per month. Not stated (WIKI line 56).

## Rating check (action 4), 2026-12-09: STOP 2 reached
- out/rating_check.txt: 923 codes compared. The plain (equal-weight) mean of the GPT-4 task beta differs from
  dv_rating_beta of occ_level.csv at 690 codes, largest gap 0.107; human beta against human_rating_beta: 698 codes,
  largest gap 0.100.
- Diagnostic (same script): occ_level.csv equals the core-weighted mean (Core tasks 2, Supplemental or blank 1,
  the notebook's "coreweight", cell 8) at all 923 codes, for both columns, gap at most 2.2e-16.
- So occ_level.csv is not the "equal weight scheme" the paper names (PAPER lines 305 to 306). In the notebook,
  equal_weight = 1 / number of tasks of the code in full_onet_data.tsv (19,265 lines, the same tasks), so the
  equal-weight score is the plain mean that our script computes.
- Per the plan: stop, report, do not pick another column or weighting. Waiting for the coordinating agent.
- Answer of the coordinating agent (2026-12-09): default = equal-weight GPT-4 beta from full_labelset.tsv (plain
  mean over tasks, what the package's code computes for "equal_weight"); switch "file" = dv_rating_beta (core-
  weighted). Example kept on record: 11-1011.00, plain mean 14/31 = 0.4516 against the file's 23/50 = 0.46.
  Recorded in CHOICES.md.

## Quintiles (action 5), 2026-12-09
- 798 six-digit codes at the defaults. TIES=qcut keeps equal scores together, so counts are 160, 172, 147, 171,
  148 (50 codes score exactly 0.5, 16 exactly 0.25, which sit on quintile edges). TIES=rank gives 160, 159, 160,
  159, 160. Scores rise from quintile 1 to 5 with no overlap (qcut) or overlap only at tied scores (rank).
- 771 of the 798 codes have a detailed line in OES May 2022; CUT=emp drops the other 27.

## Canaries diagnostic (action 7), 2026-12-09. A diagnostic, not a match.
- 250 names parsed from Tables A.2 to A.6 (50 per quintile). Matched to a six-digit code: 174 exact title, 15 by
  the name before "(incl.", 50 by hand (code/canaries_hand_map.csv, SOC 2010 to 2018 retitles), 11 left unmatched
  as ambiguous (a SOC 2010 title split over several 2018 codes; listed in the hand map with the candidates).
  239 matched; 234 of them are in our quintile file (5 hand-mapped codes, such as 39-9099 and 51-9199, have no
  O*NET score).
- Share in the same quintile (within one quintile):
  RATING equal, CUT count: 207 of 234, 0.885 (0.996)
  RATING equal, CUT emp:   176 of 228, 0.772 (0.991)
  RATING file,  CUT count: 217 of 234, 0.927 (0.996)
  RATING file,  CUT emp:   177 of 228, 0.776 (0.991)
- Above the two-thirds threshold at both cuts, so Stop 3 is not reached. The equal-count cut agrees better than
  the employment cut, as DASH line 163 leads one to expect. The released core-weighted file agrees slightly better
  than the equal-weight score (0.927 against 0.885): a hint, not proof, that the Canaries authors used occ_level.csv
  as released. The default stays RATING=equal (the paper's words; coordinating agent's answer).
