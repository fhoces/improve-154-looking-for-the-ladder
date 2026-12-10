"""Write a MADE-UP postings file for an execution test only. No number from it is a result.
Usage: python3 -I make_madeup.py QUINTILES.csv OUT.csv"""
import sys

import numpy as np
import pandas as pd

q = pd.read_csv(sys.argv[1], dtype={"soc6": str})
codes = []
for k in range(1, 6):
    codes += q[q["quintile"] == k].sort_values("soc6")["soc6"].head(8).tolist()  # 8 real codes per quintile
months = pd.period_range("2019-09", "2025-08", freq="M").strftime("%Y-%m")
rng = np.random.default_rng(20261209)
rows = [(m, c.replace("-", "") if i % 2 else c, b, int(rng.integers(50, 5000)))
        for m in months for i, c in enumerate(codes) for b in ("Junior", "Intermediate", "Senior")]
rows += [("2022-04", "99-9999", "Junior", 123), ("2023-01", "99-9998", "Senior", 77), ("2022-04", "", "Senior", 55)]
with open(sys.argv[2], "w") as f:
    f.write("# MADE UP, FOR EXECUTION ONLY\n")
    pd.DataFrame(rows, columns=["month", "soc", "experience", "postings"]).to_csv(f, index=False)
