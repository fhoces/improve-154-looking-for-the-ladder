# Choices for row 154 (Looking for the Ladder), with the coordinating agent's answers

## RATING (answered 2026-12-09, Stop 2)
- Finding: occ_level.csv of the Eloundou et al. (2024) package is not the equal-weight score. Its dv_rating_beta
  (and human_rating_beta) equals, at all 923 O*NET-SOC codes, the core-weighted mean of the task beta (Core tasks
  weighted 2, Supplemental or blank 1, the notebook's "coreweight"); largest gap 2.2e-16. The plain mean over tasks
  differs at 690 codes, largest gap 0.107. Example: 11-1011.00 (Chief Executives) has 31 tasks; the plain mean is
  14/31 = 0.4516, the file gives 23/50 = 0.46 (19 Core tasks weighted 2 plus 12 others: 50). See out/rating_check.txt.
- Default RATING=equal: the equal-weight GPT-4 beta, the plain mean over tasks per O*NET-SOC code built from the
  package's data/full_labelset.tsv (E0 0, E1 1, E2 and E3 0.5). That is what the package's notebook computes with
  weight_field = "equal_weight", the scheme the paper names ("GPT-4 beta scores and an equal weight scheme",
  PAPER lines 305 to 306).
- Switch RATING=file: dv_rating_beta of occ_level.csv (the core-weighted score, as released).
- The Canaries diagnostic (action 7) is reported under both ratings.

## Defaults for the other switches (answered 2026-12-09, action 6)
- "Equal weight scheme" (PAPER lines 305 to 306) is read as the task weighting of the score only. It is the
  package's own term (its equal_weight column in code/gpts_are_gpts_script1.ipynb, cell 18).
- SUBCODE=mean (default): the six-digit score is the plain mean over its O*NET-SOC sub-codes. Switch first: the
  .00 code, or the first sub-code when there is no .00. Not stated in PAPER or CAN (CAN lines 222 to 225 say only
  "we convert the occupations to 6-digit SOC codes").
- FRAME: postings (the codes present in the postings file) when a postings file is given, all 798 codes otherwise
  (default auto). Switch oes: the codes with a detailed line in OES May 2022 (771 of 798). Not stated.
- CUT=count (default): equal number of occupations per quintile. It rests on the Canaries dashboard, the basis the
  authors name: "When grouping occupations by exposure metrics, we weight all occupations equally, rather than by
  employment counts" (DASH line 163). Switch emp: equal OES May 2022 employment per quintile (codes with no OES line
  dropped). Not stated in PAPER.
- TIES=qcut (default): quintile edges on the score (pandas qcut), tied scores stay together and the split depends on
  no ordering of codes. At the defaults the counts are 160, 172, 147, 171, 148: 50 codes score exactly 0.5 and 16
  exactly 0.25, and both values sit on quintile edges, so whole tie groups fall on one side. Switch rank: order by
  score then code, then equal counts (160, 159, 160, 159, 160; tied codes split by code order). Not stated.
- XWALK: none (default); a two-column crosswalk file as a switch. Not stated in PAPER.
- EXPERIENCE: all buckets (default); Junior, Intermediate or Senior for Chart 2 (PAPER lines 301 to 303).
- BASE=2022-04 (Chart 1 axis label and note). START=2020-01, END=2025-03 (read on the Chart 1 image; data run
  2019-09 to 2025-08, PAPER line 299).
- Dropping: postings with no code or no score are dropped and counted per month (not stated; WIKI line 56).
