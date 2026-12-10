"""Diagnostic: our exposure quintiles against the Canaries paper's Online Appendix Tables A.2 to A.6
(top 50 occupations by ADP employment in each Eloundou GPT-4 beta quintile, October 2022).

This compares two different assignments (Canaries: ADP occupations in SOC 2010, quintiles over their own set of
occupations; ours: six-digit SOC 2018 codes of the Eloundou package). Agreement is a diagnostic, never a match.

Usage: python3 -I 02_canaries_check.py --can CANARIES_TEXT --occ occ_level.csv --hand HAND_MAP.csv
                                       --quintiles Q1.csv [Q2.csv ...] --out OUTDIR
  --hand: two-column file (canaries_name, soc6, note) for names that no automatic rule matches. Optional.
Writes OUTDIR/canaries_names.csv (parsed names, match rule, soc6), OUTDIR/canaries_crosstab.csv (one block per
quintile file) and OUTDIR/canaries_diagonal.txt (share on the diagonal per quintile file).
"""
import argparse
import os
import re
import unicodedata

import pandas as pd


def key(s):
    s = unicodedata.normalize("NFKC", str(s)).lower()
    return re.sub(r"[^a-z0-9]", "", s)


def parse_tables(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    heads = [i for i, l in enumerate(lines) if re.match(r"Table A\.[2-6]: Top 50 occupations", l)]
    end = [i for i, l in enumerate(lines) if l.startswith("Table A.7:")]
    if len(heads) != 5 or not end:
        raise SystemExit(f"expected five table headings, found {len(heads)}")
    rows = []
    bounds = heads + [end[0]]
    for qi in range(5):
        block = lines[bounds[qi] + 1: bounds[qi + 1]]
        expect, cur = 1, None
        for l in block:
            l = l.strip()
            if l in ("Rank Occupation", "Rank", "Occupation"):
                continue  # the column headings, repeated at the second column of a page
            m = re.match(r"^(\d+)\s*(.*)$", l)
            if expect == 51 and (l.startswith("=== PAGE") or (m and not m.group(2))):
                break  # rank 50 ends at the next page number or page break
            if not l or l.startswith("=== PAGE"):
                continue
            if m and int(m.group(1)) == expect:
                if cur:
                    rows.append(cur)
                cur = {"can_quintile": qi + 1, "rank": expect, "name": m.group(2)}
                expect += 1
                continue
            if m and not m.group(2):
                continue  # a page number
            if cur is None:
                continue
            cur["name"] = (cur["name"] + " " + l).strip()
        if cur:
            rows.append(cur)
            cur = None
    df = pd.DataFrame(rows)
    df["name"] = df["name"].map(lambda s: unicodedata.normalize("NFKC", s))
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--can", required=True)
    ap.add_argument("--occ", required=True)
    ap.add_argument("--hand")
    ap.add_argument("--quintiles", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    can = parse_tables(a.can)
    occ = pd.read_csv(a.occ, dtype={"O*NET-SOC Code": str})
    occ["soc6"] = occ["O*NET-SOC Code"].str[:7]
    title_to_soc = {}
    for _, r in occ.iterrows():
        title_to_soc.setdefault(key(r["Title"]), set()).add(r["soc6"])

    hand = {}
    if a.hand and os.path.exists(a.hand):
        h = pd.read_csv(a.hand, dtype=str)
        hand = {key(n): s for n, s in zip(h["canaries_name"], h["soc6"])}

    rule, soc = [], []
    for n in can["name"]:
        k = key(n)
        short = key(n.split(" (incl.")[0])
        if k in title_to_soc and len(title_to_soc[k]) == 1:
            rule.append("exact"); soc.append(next(iter(title_to_soc[k])))
        elif short != k and short in title_to_soc and len(title_to_soc[short]) == 1:
            rule.append("before_incl"); soc.append(next(iter(title_to_soc[short])))
        elif k in hand:
            rule.append("hand" if isinstance(hand[k], str) and hand[k] else "hand_none")
            soc.append(hand[k] if isinstance(hand[k], str) and hand[k] else None)
        else:
            rule.append("unmatched"); soc.append(None)
    can["rule"], can["soc6"] = rule, soc
    os.makedirs(a.out, exist_ok=True)
    can.to_csv(os.path.join(a.out, "canaries_names.csv"), index=False)

    out_tab, out_txt = [], []
    out_txt.append(f"Names parsed: {len(can)} (per Canaries quintile: "
                   f"{can.groupby('can_quintile').size().tolist()})")
    out_txt.append(f"Match rules: {can['rule'].value_counts().to_dict()}")
    out_txt.append(f"Names matched to a six-digit code: {int(can['soc6'].notna().sum())}")
    for qf in a.quintiles:
        q = pd.read_csv(qf, dtype={"soc6": str})
        tag = os.path.basename(qf).replace("quintiles_", "").replace(".csv", "")
        m = can.merge(q[["soc6", "quintile"]], on="soc6", how="left")
        mm = m[m["quintile"].notna()].copy()
        mm["quintile"] = mm["quintile"].astype(int)
        ct = pd.crosstab(mm["can_quintile"], mm["quintile"]).reindex(index=range(1, 6), columns=range(1, 6),
                                                                      fill_value=0)
        ct.index.name = "canaries_quintile"
        t = ct.reset_index()
        t.insert(0, "setting", tag)
        out_tab.append(t)
        diag = sum(ct.loc[i, i] for i in range(1, 6))
        within1 = int((abs(mm["can_quintile"] - mm["quintile"]) <= 1).sum())
        out_txt.append(f"{tag}: names in our cut {len(mm)}; same quintile {diag} ({diag / len(mm):.3f});"
                       f" within one quintile {within1} ({within1 / len(mm):.3f})")
    pd.concat(out_tab).to_csv(os.path.join(a.out, "canaries_crosstab.csv"), index=False)
    with open(os.path.join(a.out, "canaries_diagonal.txt"), "w") as f:
        f.write("DIAGNOSTIC ONLY: Canaries Tables A.2 to A.6 (ADP occupations, SOC 2010, their own quintiles) against"
                " our quintiles. Not a match.\n" + "\n".join(out_txt) + "\n")
    print("\n".join(out_txt))


if __name__ == "__main__":
    main()
