"""Consistency checks on the FBS column and the dataset that need no random-number generator
(except check 2, which only replays NumPy's seed-42 stream). Run: python checks.py"""
import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as sw
from scipy import stats

d = pd.read_csv("pone.0333581.s005.csv")
ctl, mas = d[d.Group == "Control"], d[d.Group == "MASLD"]

# --- 1. FBS: Table 1 mean and SD, and the 13 cells that differ from the rounded recipe --------
print("1. FBS summaries (Table 1 prints MASLD 112.61 +- 17.42, Control 92.04 +- 7.84)")
rs = np.random.RandomState(42)
rs.standard_normal(301)
gen = {}
for g, n, m, s in (("MASLD", 100, 112.61, 17.42), ("Control", 99, 92.04, 7.84)):
    z = rs.standard_normal(n)
    gen[g] = m + s * (z - z.mean()) / z.std(ddof=1)
    pub = d[d.Group == g].FBS.values
    r = np.rint(gen[g])
    print(f"   {g:8s} sheet {pub.mean():.4f} +- {pub.std(ddof=1):.4f} | recipe unrounded "
          f"{gen[g].mean():.4f} +- {gen[g].std(ddof=1):.4f} | recipe rounded {r.mean():.4f} +- {r.std(ddof=1):.4f}")
    diff = pub - r
    idx = np.where(diff != 0)[0]
    ser = d[d.Group == g].Serial.values
    print(f"            cells that differ from the rounded recipe: {len(idx)}; "
          f"published - rounded: " + ", ".join(f"S{ser[i]}:{int(diff[i]):+d}" for i in idx))
    print(f"            sum of those differences: {int(diff.sum()):+d}")

# --- 2. the stream is one continuous seed-42 stream -------------------------------------------
print("2. Stream bookkeeping")
one = np.random.RandomState(42).standard_normal(500)
rs = np.random.RandomState(42)
parts = np.r_[rs.standard_normal(301), rs.standard_normal(100), rs.standard_normal(99)]
print(f"   301 + 100 + 99 successive calls equal one 500-draw call: {np.array_equal(one, parts)}")
for g, lo, hi in (("MASLD", 301, 401), ("Control", 401, 500)):
    z = one[lo:hi]
    y = d[d.Group == g].FBS.values
    print(f"   {g}: correlation of FBS with draws {lo}-{hi - 1}: {np.corrcoef(y, z)[0, 1]:.4f}")
    plain = {"MASLD": (112.61, 17.42), "Control": (92.04, 7.84)}[g]
    print(f"            plain normal({plain[0]}, {plain[1]}) without standardising reproduces "
          f"{int((np.rint(plain[0] + plain[1] * z) == y).sum())} of {len(y)}")

# --- 3. other columns: any window of the seed-42 stream? --------------------------------------
print("3. Sliding-window correlation of every other numeric column with seed-42 draws 0-5999")
N = 6000
sn = np.random.RandomState(42).standard_normal(N)
su = np.random.RandomState(42).random_sample(N)
best = {}
for c in d.columns[2:18]:
    if c == "FBS":
        continue
    for gname, sub in (("Control", ctl), ("MASLD", mas)):
        y = sub[c].values.astype(float); n = len(y)
        for sname, s in (("normal", sn), ("uniform", su)):
            W = sw(s, n); Wc = W - W.mean(1, keepdims=True); yc = y - y.mean()
            r = np.abs(Wc @ yc) / np.sqrt((Wc ** 2).sum(1) * (yc ** 2).sum())
            best[(c, gname, sname)] = r.max()
mx = max(best, key=best.get)
print(f"   largest |r| over 15 columns x 2 groups x 2 stream types: {best[mx]:.3f} ({mx[0]}, {mx[1]}, {mx[2]})")
print("   (a column built from a window of the stream would give |r| near 1; FBS gives 0.997 and 1.000)")

# --- 4. Table 1 recomputed from the sheet -----------------------------------------------------
print("4. Table 1 mean +- SD recomputed from the sheet (published in brackets)")
T1 = {  # column: (MASLD mean, sd, Control mean, sd) as printed in Table 1
    "BMI": (33.69, 4.57, 23.2, 2.24), "L-FABP": (8.02, 3.70, 3.88, 1.41), "ALT": (40.96, 10.07, 29.89, 5.26),
    "AST": (40.92, 6.95, 32.21, 6.26), "Albumin": (3.63, 0.37, 3.86, 0.21), "Chol": (187.87, 17.21, 160.61, 18.14),
    "GGT": (48.50, 16.93, 33.25, 7.35), "AFP": (11.10, 5.24, 5.87, 1.72), "HbA1c": (5.04, 0.79, 3.36, 0.85),
    "HDL": (36.34, 8.94, 47.29, 3.54), "LDL": (127.23, 28.89, 98.14, 6.75), "plts": (221.36, 78.59, 233.70, 70.14),
    "FBS": (112.61, 17.42, 92.04, 7.84), "T_bilirubin": (1.06, 0.34, 0.77, 0.18), "TG": (176.47, 30.91, 144.51, 12.86),
    "S_Creat": (0.91, 0.2, 0.94, 0.17)}
worst = 0
for c, (a, b, e, f) in T1.items():
    vals = (mas[c].mean(), mas[c].std(), ctl[c].mean(), ctl[c].std())
    dev = max(abs(v - p) / max(abs(p), 1e-9) for v, p in zip(vals, (a, b, e, f)))
    worst = max(worst, dev)
    print(f"   {c:12s} MASLD {vals[0]:8.2f} +- {vals[1]:6.2f} [{a} +- {b}]   Control {vals[2]:8.2f} +- {vals[3]:6.2f} [{e} +- {f}]")
print(f"   largest relative deviation from the printed value: {worst:.3%}")

# --- 5. Table 2 Pearson column = partial correlation with L-FABP given group ------------------
print("5. Table 2 'Pearson's' coefficient vs partial correlation with L-FABP, adjusting for group")
T2 = {"BMI": .092, "ALT": .437, "AST": .176, "Albumin": -.543, "Chol": -.007, "GGT": -.160, "AFP": -.011,
      "HbA1c": .286, "HDL": .044, "LDL": -.048, "plts": -.234, "FBS": .237, "T_bilirubin": .470, "TG": -.038}
g = (d.Group == "MASLD").astype(float).values
A = np.c_[np.ones(len(d)), g]
res = lambda x: x - A @ np.linalg.lstsq(A, x, rcond=None)[0]
dev = []
for c, p in T2.items():
    x = d[c].values.astype(float)
    pc = np.corrcoef(res(x), res(d["L-FABP"].values.astype(float)))[0, 1]
    dev.append(abs(pc - p))
    print(f"   {c:12s} published {p:+.3f}  partial {pc:+.3f}  pooled {np.corrcoef(x, d['L-FABP'])[0, 1]:+.3f}")
print(f"   largest |published - partial|: {max(dev):.4f}")

# --- 6. reported p-values that do not follow from the sheet -----------------------------------
print("6. Table 1 p-values for the two variables the text calls not significant")
for c, p in (("plts", 0.40), ("S_Creat", 0.9394)):
    t = stats.ttest_ind(mas[c], ctl[c]); w = stats.ttest_ind(mas[c], ctl[c], equal_var=False)
    print(f"   {c}: published {p}; pooled-variance t-test p = {t.pvalue:.4f}; Welch p = {w.pvalue:.4f}")

# --- 7. impossible values -------------------------------------------------------------------
print("7. Negative values in measured quantities")
for c in ("AFP", "plts"):
    neg = d[d[c] < 0]
    print(f"   {c}: " + "; ".join(f"Serial {r.Serial} ({r.Group}) = {r[c]}" for _, r in neg.iterrows()))
