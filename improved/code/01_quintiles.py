"""Exposure score and quintile of each six-digit SOC occupation, from the Eloundou et al. (2024) package.

Paper (Iscenko and Curto Millet 2026, Annex): "We calculate AI exposure quintiles using the data and code
provided in the replication package for Eloundou et al. (2024), using GPT-4 beta scores and an equal weight
scheme." Every choice the paper does not state is a switch (see README.md and CHOICES.md).

Usage:
  python3 -I 01_quintiles.py --zip PACKAGE.zip --occ occ_level.csv --out OUTDIR
         [--oes national_M2022_dl.xlsx] [--postings POSTINGS.csv]
         [--rating equal|file] [--subcode mean|first] [--frame auto|all|oes|postings]
         [--cut count|emp] [--ties qcut|rank]
Environment variables of the same names in capitals (RATING, SUBCODE, FRAME, CUT, TIES) set the defaults.

Writes to OUTDIR:
  score_equal_weight.csv    one line per O*NET-SOC code: equal-weight GPT-4 beta from the task file and the
                            released dv_rating_beta (which is the core-weighted score, see out/rating_check.txt)
  quintiles_<tag>.csv       soc6, title, score, n_subcodes, quintile (1 lowest to 5 highest)
  quintile_summary_<tag>.csv  count, min, max, mean score (and OES employment when read) per quintile
The tag lists the switches, e.g. rating-equal_subcode-mean_frame-all_cut-count_ties-qcut.
"""
import argparse
import io
import os
import re
import sys
import zipfile

import numpy as np
import pandas as pd

BETA = {"E0": 0.0, "E1": 1.0, "E2": 0.5, "E3": 0.5}  # notebook cell 6


def env(name, default):
    return os.environ.get(name, default)


def equal_weight_scores(zip_path):
    """Plain mean of the GPT-4 task beta over the tasks of each O*NET-SOC code (the notebook's equal_weight)."""
    with zipfile.ZipFile(zip_path) as z:
        name = [n for n in z.namelist() if n.endswith("data/full_labelset.tsv")][0]
        t = pd.read_csv(io.BytesIO(z.read(name)), sep="\t", dtype={"O*NET-SOC Code": str})
    t["b"] = t["gpt4_exposure"].map(BETA)
    if t["b"].isna().any():
        sys.exit("unknown gpt4_exposure label in the task file")
    g = t.groupby("O*NET-SOC Code")
    return pd.DataFrame({"equal_weight_beta": g["b"].mean(), "n_tasks": g.size()}).reset_index()


def norm_soc(s):
    """Six-digit SOC as NN-NNNN from forms like 151252, 15-1252, 15-1252.00."""
    s = str(s).strip()
    d = re.sub(r"[^0-9]", "", s)
    if len(d) < 6:
        return None
    return d[:2] + "-" + d[2:6]


def read_oes(path):
    o = pd.read_excel(path)
    o = o[o["O_GROUP"] == "detailed"].copy()
    o["emp"] = pd.to_numeric(o["TOT_EMP"], errors="coerce")
    return o[["OCC_CODE", "emp"]].rename(columns={"OCC_CODE": "soc6"})


def postings_codes(path):
    p = pd.read_csv(path, comment="#", dtype=str)
    codes = p["soc"].map(lambda x: norm_soc(x) if isinstance(x, str) else None).dropna()
    return set(codes)


def cut_count(df, ties):
    """Equal number of occupations per quintile."""
    if ties == "qcut":
        # quantile edges on the score; equal scores always fall in the same group
        return pd.qcut(df["score"], 5, labels=False).astype(int) + 1
    # rank: order by score, then code, then five groups of equal count
    r = df.sort_values(["score", "soc6"]).reset_index()
    r["q"] = pd.qcut(np.arange(len(r)), 5, labels=False).astype(int) + 1
    return r.set_index("index")["q"].reindex(df.index)


def cut_emp(df, ties):
    """Equal OES employment per quintile: each unit goes to the quintile holding the midpoint of its employment
    on the cumulative employment scale (units ordered by score). ties=qcut: a unit is a group of equal scores;
    ties=rank: a unit is one occupation, equal scores ordered by code."""
    total = df["emp"].sum()
    if ties == "qcut":
        u = df.groupby("score")["emp"].sum().sort_index()
        mid = (u.cumsum() - u / 2) / total
        q = np.minimum((mid * 5).astype(int) + 1, 5)
        return df["score"].map(q).astype(int)
    r = df.sort_values(["score", "soc6"])
    mid = (r["emp"].cumsum() - r["emp"] / 2) / total
    return np.minimum((mid * 5).astype(int) + 1, 5).astype(int).reindex(df.index)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", required=True)
    ap.add_argument("--occ", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--oes")
    ap.add_argument("--postings")
    ap.add_argument("--rating", default=env("RATING", "equal"), choices=["equal", "file"])
    ap.add_argument("--subcode", default=env("SUBCODE", "mean"), choices=["mean", "first"])
    ap.add_argument("--frame", default=env("FRAME", "auto"), choices=["auto", "all", "oes", "postings"])
    ap.add_argument("--cut", default=env("CUT", "count"), choices=["count", "emp"])
    ap.add_argument("--ties", default=env("TIES", "qcut"), choices=["qcut", "rank"])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    occ = pd.read_csv(a.occ, dtype={"O*NET-SOC Code": str})
    ew = equal_weight_scores(a.zip)
    occ = occ.merge(ew, on="O*NET-SOC Code", how="left", validate="1:1")
    if occ["equal_weight_beta"].isna().any():
        sys.exit("codes of occ_level.csv missing from the task file")
    occ[["O*NET-SOC Code", "Title", "n_tasks", "equal_weight_beta", "dv_rating_beta"]].rename(
        columns={"dv_rating_beta": "file_dv_rating_beta_core_weighted"}).to_csv(
        os.path.join(a.out, "score_equal_weight.csv"), index=False, float_format="%.10g")

    occ["score8"] = occ["equal_weight_beta"] if a.rating == "equal" else occ["dv_rating_beta"]
    occ["soc6"] = occ["O*NET-SOC Code"].str[:7]
    occ["is00"] = occ["O*NET-SOC Code"].str.endswith(".00")
    occ = occ.sort_values(["soc6", "is00", "O*NET-SOC Code"], ascending=[True, False, True])
    g = occ.groupby("soc6", sort=True)
    first = g.head(1).set_index("soc6")
    soc = pd.DataFrame({"title": first["Title"], "n_subcodes": g.size()})
    soc["score"] = g["score8"].mean() if a.subcode == "mean" else first["score8"]
    soc = soc.reset_index()

    frame = a.frame
    if frame == "auto":
        frame = "postings" if a.postings else "all"
    n_all = len(soc)
    oes = read_oes(a.oes) if a.oes else None
    if oes is not None:
        soc = soc.merge(oes, on="soc6", how="left")
    if frame == "oes":
        if oes is None:
            sys.exit("--frame oes needs --oes")
        soc = soc[soc["emp"].notna()]
    elif frame == "postings":
        if not a.postings:
            sys.exit("--frame postings needs --postings")
        soc = soc[soc["soc6"].isin(postings_codes(a.postings))]
    n_frame = len(soc)
    n_noemp = 0
    if a.cut == "emp":
        if oes is None:
            sys.exit("--cut emp needs --oes")
        n_noemp = int(soc["emp"].isna().sum())
        soc = soc[soc["emp"].notna()]
    soc = soc.reset_index(drop=True)
    soc["quintile"] = (cut_count(soc, a.ties) if a.cut == "count" else cut_emp(soc, a.ties)).values

    tag = f"rating-{a.rating}_subcode-{a.subcode}_frame-{frame}_cut-{a.cut}_ties-{a.ties}"
    cols = ["soc6", "title", "score", "n_subcodes", "quintile"] + (["emp"] if oes is not None else [])
    soc[cols].to_csv(os.path.join(a.out, f"quintiles_{tag}.csv"), index=False, float_format="%.10g")
    agg = {"count": ("score", "size"), "min": ("score", "min"), "max": ("score", "max"),
           "mean": ("score", "mean")}
    if oes is not None:
        agg["oes_emp"] = ("emp", "sum")
    summ = soc.groupby("quintile").agg(**agg).reset_index()
    summ.to_csv(os.path.join(a.out, f"quintile_summary_{tag}.csv"), index=False, float_format="%.10g")
    print(f"{tag}: six-digit codes {n_all}, in frame {n_frame}, dropped for no OES line {n_noemp},"
          f" cut {len(soc)}")
    print(summ.to_string(index=False))


if __name__ == "__main__":
    main()
