"""Regenerate the 'FBS' column of the supplementary dataset (S5 Table) with NumPy only.

Recipe: np.random.seed(42); skip 301 standard-normal draws; then, per group, draw n standard
normals z, standardise them within the group ((z - mean) / sd with ddof=1), scale to the
group's Table 1 mean and SD, and round to an integer.

Writes compare.csv (published, generated, diff) and exits non-zero unless every cell outside
the listed NOT_REPRODUCED set equals round(generated) and every cell in that set differs.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# (group, n, Table 1 mean, Table 1 SD) in stream order: MASLD first, then Control
GROUPS = [("MASLD", 100, 112.61, 17.42), ("Control", 99, 92.04, 7.84)]
SKIP = 301    # standard-normal draws before the first FBS block

# Serial numbers whose published FBS differs from round(generated); see README "Not explained"
NOT_REPRODUCED = {1, 2, 5, 6, 7, 22, 75, 160, 162, 173, 192, 193, 194}

rows = list(csv.DictReader(open(HERE / "pone.0333581.s005.csv", encoding="utf-8")))
rs = np.random.RandomState(42)          # == np.random.seed(42) legacy generator
rs.standard_normal(SKIP)
generated = {}                           # Serial -> unrounded generated value
for group, n, mean, sd in GROUPS:
    z = rs.standard_normal(n)
    g = mean + sd * (z - z.mean()) / z.std(ddof=1)
    serials = [int(r["Serial"]) for r in rows if r["Group"] == group]
    assert len(serials) == n
    generated.update(dict(zip(serials, g)))

out, ok, n_claimed, differ_listed, bad = [], 0, 0, 0, []
for r in rows:
    s = int(r["Serial"])
    pub, gen = int(r["FBS"]), float(generated[s])
    d = pub - gen
    out.append({"Serial": s, "Group": r["Group"], "FBS_published": pub, "FBS_generated": repr(gen),
                "FBS_diff": f"{d:.2e}"})
    match = int(np.rint(gen)) == pub
    if s in NOT_REPRODUCED:
        differ_listed += (not match)
        if match:
            bad.append(s)
    else:
        n_claimed += 1
        ok += match
        if not match:
            bad.append(s)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print(f"cells compared: {len(rows)}; listed as not reproduced: {len(NOT_REPRODUCED)} "
      f"({differ_listed} of them do differ)")
if bad:
    print("unexpected result for Serial:", sorted(bad))
print(f"{ok} of {n_claimed} claimed FBS cells reproduced at the printed precision "
      f"({len(NOT_REPRODUCED)} further cells of the same column listed as not reproduced).")
sys.exit(0 if ok == n_claimed and differ_listed == len(NOT_REPRODUCED) and not bad else 1)
