#!/bin/bash
# Execution test on MADE-UP postings. No number from this test is a result.
# Usage: bash run_test.sh   (PYTHON and INPUTS may be set; defaults: python3 and ../inputs next to this folder)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
CODE="$HERE/../code"
INPUTS="${INPUTS:-$HERE/../inputs}"
PY="${PYTHON:-python3}"
TMP="$HERE/tmp_run"
rm -rf "$TMP"; mkdir -p "$TMP/q0" "$TMP/q" "$TMP/out1" "$TMP/out2" "$TMP/outj"
trap 'rm -rf "$TMP"' EXIT

# quintiles over all codes, to pick 8 real codes per quintile for the made-up file
"$PY" -I "$CODE/01_quintiles.py" --zip "$INPUTS/GPTs-are-GPTs-main.zip" --occ "$INPUTS/occ_level.csv" --out "$TMP/q0" > /dev/null
"$PY" -I "$HERE/make_madeup.py" "$TMP/q0"/quintiles_rating-equal_subcode-mean_frame-all_cut-count_ties-qcut.csv "$TMP/postings_madeup.csv"
# FRAME=postings: quintiles cut over the codes present in the made-up file
"$PY" -I "$CODE/01_quintiles.py" --zip "$INPUTS/GPTs-are-GPTs-main.zip" --occ "$INPUTS/occ_level.csv" \
  --postings "$TMP/postings_madeup.csv" --out "$TMP/q" > "$TMP/q.log"
QF="$TMP/q/quintiles_rating-equal_subcode-mean_frame-postings_cut-count_ties-qcut.csv"
"$PY" -I "$CODE/03_postings_index.py" --postings "$TMP/postings_madeup.csv" --quintiles "$QF" --out "$TMP/out1" > "$TMP/run1.log"
"$PY" -I "$CODE/03_postings_index.py" --postings "$TMP/postings_madeup.csv" --quintiles "$QF" --out "$TMP/out2" > /dev/null
EXPERIENCE=Junior "$PY" -I "$CODE/03_postings_index.py" --postings "$TMP/postings_madeup.csv" --quintiles "$QF" --out "$TMP/outj" > "$TMP/runj.log"

"$PY" -I - "$TMP" "$HERE/RESULT.txt" <<'PYEOF'
import filecmp, sys
import pandas as pd
tmp, res = sys.argv[1], sys.argv[2]
p = pd.read_csv(f"{tmp}/postings_madeup.csv", comment="#", dtype=str, keep_default_na=False)
p["postings"] = p["postings"].astype(int)
ix = pd.read_csv(f"{tmp}/out1/index.csv")
dr = pd.read_csv(f"{tmp}/out1/dropped.csv", dtype=str, keep_default_na=False)
dr["postings"] = dr["postings"].astype(int)
out = ["MADE-UP FILES, EXECUTION TEST ONLY. No number from this test is a result.", ""]
out.append(f"Made-up file: {len(p)} lines, {p['month'].nunique()} months, {p['soc'].nunique()} code strings "
           "(40 real codes, half written without the hyphen, plus 2 unknown codes and 1 blank).")
out.append("Quintile cut over the codes in the file (FRAME=postings): " + open(f"{tmp}/q.log").read().splitlines()[0])
b = ix[ix["month"] == "2022-04"]
c1 = len(b) == 5 and (b["index"] == 1.0).all()
out.append(f"Check 1, index exactly 1 in 2022-04 for every quintile: {'PASS' if c1 else 'FAIL'} ({b['index'].tolist()})")
tot = p.groupby("month")["postings"].sum()
kept = ix.groupby("month")["postings"].sum()
drop = dr.groupby("month")["postings"].sum().reindex(tot.index, fill_value=0)
gap = (kept.reindex(tot.index) + drop - tot).abs().max()
c2 = gap == 0
out.append(f"Check 2, kept plus dropped equals the file total in every month ({len(tot)} months): "
           f"{'PASS' if c2 else 'FAIL'} (largest gap {gap})")
want = {("2022-04", "99-9999", "code has no exposure score"), ("2023-01", "99-9998", "code has no exposure score"),
        ("2022-04", "", "no occupation code")}
got = set(zip(dr["month"], dr["soc"], dr["reason"]))
c3 = want <= got and len(dr) == 3
out.append(f"Check 3, the three bad lines are in dropped.csv and nothing else: {'PASS' if c3 else 'FAIL'} ({sorted(got)})")
c4 = filecmp.cmp(f"{tmp}/out1/index.csv", f"{tmp}/out2/index.csv", shallow=False)
out.append(f"Check 4, a second run gives a byte-identical index.csv: {'PASS' if c4 else 'FAIL'}")
out.append("Also run (not a check): EXPERIENCE=Junior: " + open(f"{tmp}/runj.log").read().strip())
n = sum([c1, c2, c3, c4])
out += ["", f"{n} of 4 checks passed."]
open(res, "w").write("\n".join(out) + "\n")
print("\n".join(out))
sys.exit(0 if n == 4 else 1)
PYEOF
