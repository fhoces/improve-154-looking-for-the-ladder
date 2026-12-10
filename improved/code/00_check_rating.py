"""Check that occ_level.csv of the Eloundou et al. (2024) package holds the equal-weight mean of the
task-level beta scores, for the GPT-4 rating and the human rating.

Usage: python3 -I 00_check_rating.py <package zip> <occ_level.csv> <output txt>

Reads data/full_labelset.tsv from the zip in memory. Maps each task label to beta with
E0 = 0, E1 = 1, E2 = 0.5, E3 = 0.5 (cell 6 of code/gpts_are_gpts_script1.ipynb in the package),
takes the plain mean over tasks of each O*NET-SOC code and compares it, code by code, with
dv_rating_beta (GPT-4) and human_rating_beta (human) of occ_level.csv.
This is our own code on the package's inputs, not a run of the package's notebook.
"""
import io
import sys
import zipfile

import pandas as pd

BETA = {"E0": 0.0, "E1": 1.0, "E2": 0.5, "E3": 0.5}
TOL = 1e-9


def main(zip_path, occ_path, out_path):
    with zipfile.ZipFile(zip_path) as z:
        name = [n for n in z.namelist() if n.endswith("data/full_labelset.tsv")][0]
        tasks = pd.read_csv(io.BytesIO(z.read(name)), sep="\t", dtype={"O*NET-SOC Code": str})
    occ = pd.read_csv(occ_path, dtype={"O*NET-SOC Code": str})
    lines = [f"Task lines read: {len(tasks)}; O*NET-SOC codes in tasks: {tasks['O*NET-SOC Code'].nunique()}",
             f"Codes in occ_level.csv: {len(occ)}", f"Tolerance: {TOL}"]
    for task_col, occ_col in [("gpt4_exposure", "dv_rating_beta"), ("human_exposure_agg", "human_rating_beta")]:
        unknown = sorted(set(tasks[task_col].dropna()) - set(BETA))
        b = tasks[task_col].map(BETA)
        mean = b.groupby(tasks["O*NET-SOC Code"]).mean().rename("ours")
        m = occ[["O*NET-SOC Code", occ_col]].merge(mean, left_on="O*NET-SOC Code", right_index=True, how="outer",
                                                     indicator=True)
        both = m[m["_merge"] == "both"].copy()
        both["gap"] = (both["ours"] - both[occ_col]).abs()
        big = both[both["gap"] > TOL]
        lines += ["", f"{task_col} (task labels) against {occ_col} (occ_level.csv)",
                  f"  labels outside E0-E3: {unknown if unknown else 'none'}; missing labels: {int(b.isna().sum())}",
                  f"  codes compared: {len(both)}; only in occ_level: {int((m['_merge'] == 'left_only').sum())};"
                  f" only in tasks: {int((m['_merge'] == 'right_only').sum())}",
                  f"  largest absolute gap: {both['gap'].max():.3e}",
                  f"  codes with a gap above {TOL}: {len(big)}"]
        for _, r in big.head(50).iterrows():
            lines.append(f"    {r['O*NET-SOC Code']}  ours {r['ours']:.6f}  file {r[occ_col]:.6f}")
    # Diagnostic only (no column or weighting is chosen here): the same comparison with Core tasks weighted 2
    # and Supplemental or blank 1, the notebook's "coreweight" (cell 8).
    w = tasks["Task Type"].map({"Core": 2.0, "Supplemental": 1.0}).fillna(1.0)
    lines += ["", "DIAGNOSTIC: core-weighted mean (Core 2, Supplemental or blank 1) against the same columns"]
    for task_col, occ_col in [("gpt4_exposure", "dv_rating_beta"), ("human_exposure_agg", "human_rating_beta")]:
        b = tasks[task_col].map(BETA)
        code = tasks["O*NET-SOC Code"]
        cw = ((b * w).groupby(code).sum() / w.groupby(code).sum()).rename("core")
        m = occ[["O*NET-SOC Code", occ_col]].merge(cw, left_on="O*NET-SOC Code", right_index=True)
        gap = (m["core"] - m[occ_col]).abs()
        lines.append(f"  {occ_col}: codes compared {len(m)}; largest gap {gap.max():.3e};"
                     f" codes above {TOL}: {int((gap > TOL).sum())}")
    with open(out_path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:4])
