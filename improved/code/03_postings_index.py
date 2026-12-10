"""Chart 1 of Iscenko and Curto Millet (2026): monthly job postings by AI exposure quintile, each quintile's
series divided by its April 2022 value.

Never run on the authors' data (Lightcast Job Posting Analytics, commercial). Run only on a made-up test file.

Usage:
  python3 -I 03_postings_index.py --postings POSTINGS.csv --quintiles QUINTILES.csv --out OUTDIR
         [--experience Junior|Intermediate|Senior] [--xwalk XWALK.csv] [--base 2022-04]
         [--start 2020-01] [--end 2025-03]
Environment variables EXPERIENCE, XWALK, BASE, START, END set the defaults.

POSTINGS.csv: long CSV, lines starting with # are skipped. Columns: month (YYYY-MM), soc (six-digit SOC code,
  with or without the hyphen; a longer O*NET code is cut to six digits), postings (count of new postings in the
  month), optional experience (Junior, Intermediate, Senior). One line per month, code (and bucket).
QUINTILES.csv: output of 01_quintiles.py (columns soc6, quintile). With FRAME=postings, run 01_quintiles.py with
  --postings on the same file first, so the quintiles are cut over the codes present in the postings.
XWALK.csv: optional two-column crosswalk (first column from, second column to); codes absent from it are kept
  unchanged; a code may map to one code only.

Writes OUTDIR/index.csv (month, quintile, postings, index), OUTDIR/dropped.csv (month, reason, soc, postings) and
OUTDIR/chart1.png (START to END).
"""
import argparse
import os
import re
import sys

import pandas as pd


def env(name, default):
    return os.environ.get(name, default)


def norm_soc(s):
    if not isinstance(s, str):
        return None
    d = re.sub(r"[^0-9]", "", s.strip())
    if len(d) < 6:
        return None
    return d[:2] + "-" + d[2:6]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--postings", required=True)
    ap.add_argument("--quintiles", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--experience", default=env("EXPERIENCE", "") or None,
                    choices=[None, "Junior", "Intermediate", "Senior"])
    ap.add_argument("--xwalk", default=env("XWALK", "") or None)
    ap.add_argument("--base", default=env("BASE", "2022-04"))
    ap.add_argument("--start", default=env("START", "2020-01"))
    ap.add_argument("--end", default=env("END", "2025-03"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)

    p = pd.read_csv(a.postings, comment="#", dtype=str, keep_default_na=False)
    for c in ("month", "soc", "postings"):
        if c not in p.columns:
            sys.exit(f"postings file lacks column {c}")
    p["postings"] = pd.to_numeric(p["postings"], errors="raise")
    if not p["month"].str.fullmatch(r"\d{4}-\d{2}").all():
        sys.exit("month must be YYYY-MM")
    if a.experience:
        if "experience" not in p.columns:
            sys.exit("--experience needs an experience column")
        p = p[p["experience"] == a.experience].copy()
    p["soc6"] = p["soc"].map(norm_soc)
    if a.xwalk:
        x = pd.read_csv(a.xwalk, dtype=str)
        x = pd.DataFrame({"from": x.iloc[:, 0].map(norm_soc), "to": x.iloc[:, 1].map(norm_soc)}).dropna()
        if x["from"].duplicated().any():
            sys.exit("crosswalk maps a code to more than one code")
        p["soc6"] = p["soc6"].map(dict(zip(x["from"], x["to"]))).fillna(p["soc6"])
    q = pd.read_csv(a.quintiles, dtype={"soc6": str})[["soc6", "quintile"]]
    p = p.merge(q, on="soc6", how="left")
    p["reason"] = None
    p.loc[p["soc6"].isna(), "reason"] = "no occupation code"
    p.loc[p["soc6"].notna() & p["quintile"].isna(), "reason"] = "code has no exposure score"

    dropped = (p[p["reason"].notna()].groupby(["month", "reason", "soc"], dropna=False)["postings"].sum()
               .reset_index().sort_values(["month", "reason", "soc"]))
    dropped.to_csv(os.path.join(a.out, "dropped.csv"), index=False)

    kept = p[p["reason"].isna()].copy()
    kept["quintile"] = kept["quintile"].astype(int)
    months = sorted(p["month"].unique())
    grid = pd.MultiIndex.from_product([months, range(1, 6)], names=["month", "quintile"])
    s = kept.groupby(["month", "quintile"])["postings"].sum().reindex(grid, fill_value=0).reset_index()
    base = s[s["month"] == a.base].set_index("quintile")["postings"]
    if len(base) != 5 or (base <= 0).any():
        sys.exit(f"base month {a.base} missing or zero for some quintile")
    s["index"] = s["postings"] / s["quintile"].map(base)
    s.to_csv(os.path.join(a.out, "index.csv"), index=False, float_format="%.10g")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    w = s[(s["month"] >= a.start) & (s["month"] <= a.end)].copy()
    w["date"] = pd.to_datetime(w["month"] + "-01")
    fig, ax = plt.subplots(figsize=(9, 5.5))
    cmap = plt.get_cmap("Blues")
    labels = {1: "Quintile 1\n(lowest exposure)", 5: "Quintile 5\n(highest exposure)"}
    for k in range(1, 6):
        d = w[w["quintile"] == k]
        ax.plot(d["date"], d["index"], color=cmap(0.3 + 0.175 * (k - 1)), label=labels.get(k, f"Quintile {k}"))
    for m, txt in [(a.base, f"{a.base} base month"), ("2022-11", "ChatGPT release (Nov 2022)")]:
        ax.axvline(pd.Timestamp(m + "-01"), color="grey", linestyle="--", linewidth=1)
        ax.text(pd.Timestamp(m + "-01"), 0.02, txt, rotation=90, fontsize=8, color="dimgrey",
                transform=ax.get_xaxis_transform(), ha="right", va="bottom")
    ax.set_xlabel("Month")
    base_lbl = pd.Timestamp(a.base + "-01").strftime("%b %Y")
    ax.set_ylabel(f"Number of Jobs, Indexed at {base_lbl} = 1")
    ax.set_title("Job postings by AI exposure quintile")
    ax.grid(True)
    ax.legend(title="AI Exposure Quintile", loc="upper right", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "chart1.png"), dpi=120, metadata={"Software": None})
    plt.close(fig)
    print(f"lines {len(p)}, kept {len(kept)}, dropped lines {int(p['reason'].notna().sum())},"
          f" months {len(months)}, base {a.base}")


if __name__ == "__main__":
    main()
