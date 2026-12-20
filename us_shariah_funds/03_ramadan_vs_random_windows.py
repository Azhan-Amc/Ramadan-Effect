"""
Step 3 - Is the Ramadan return different from a random window of the same length?

Rule tested (same as the original Ramadan study):
  buy at the close of the last trading day BEFORE 1 Ramadan,
  sell at the close of the last trading day ON OR BEFORE the last day of Ramadan.

For each Ramadan year and each ticker:
  ramadan_ret  = return of that window
  placebo_mean = average return of every window with the SAME number of trading days,
                 starting within ~6 months either side of Ramadan, not overlapping it
                 (same-year comparison, so bull/bear years cancel out)
  excess       = ramadan_ret - placebo_mean

Test statistic = average excess across years.
Null distribution: 10,000 draws; each draw replaces every year's Ramadan window with a
random placebo window from that same year (contiguous days = block resampling, so
autocorrelation and volatility clusters are kept).
p-value (one-sided) = share of draws with average excess >= the real one.

PASS RULE (fixed before seeing results - do not change after running):
  1. PRIMARY (AMANX): average excess > 0 and p < 0.05
  2. Every CONFIRM ticker (HLAL, SPUS): average excess > 0 (sign only, too few years for p)
  3. Reported, not part of the rule: leave-one-year-out worst p for PRIMARY

Outputs: results/per_year_<ticker>.csv, results/summary.csv, results/report.txt
"""
from pathlib import Path

import numpy as np
import pandas as pd

PRIMARY = "AMANX"
CONFIRM = ["HLAL", "SPUS"]
N_DRAWS = 10_000
HALF_RANGE_DAYS = 177      # calendar days either side of Ramadan for placebo windows
MIN_PLACEBO_WINDOWS = 60   # skip a year if fewer candidate windows than this
MIN_YEARS_FOR_P = 5        # below this, p-value is not reported
SEED = 2026

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
ram = pd.read_csv("data/ramadan_dates.csv", parse_dates=["start", "last_day"])
Path("results").mkdir(exist_ok=True)
rng = np.random.default_rng(SEED)


def per_year_table(series):
    """One row per usable Ramadan, plus the placebo returns for each year."""
    s = series.dropna()
    idx = s.index
    logp = np.log(s.to_numpy())
    rows, placebos = [], []

    for _, r in ram.iterrows():
        i_in = idx.searchsorted(r.start) - 1                      # last close before 1 Ramadan
        i_out = idx.searchsorted(r.last_day, side="right") - 1    # last close on/before last day
        if i_in < 0 or idx[-1] < r.last_day or i_out <= i_in:
            continue                                              # series does not cover it
        n = i_out - i_in

        lo = idx.searchsorted(r.start - pd.Timedelta(days=HALF_RANGE_DAYS))
        hi = idx.searchsorted(r.last_day + pd.Timedelta(days=HALF_RANGE_DAYS), side="right") - 1
        starts = np.arange(lo, hi - n + 1)
        starts = starts[(starts + n <= i_in) | (starts >= i_out)]  # no overlap with Ramadan
        if len(starts) < MIN_PLACEBO_WINDOWS:
            continue

        cand = np.exp(logp[starts + n] - logp[starts]) - 1
        ram_ret = np.exp(logp[i_out] - logp[i_in]) - 1
        pm = cand.mean()
        rows.append({
            "hijri_year": r.hijri_year,
            "entry_date": idx[i_in].date(),
            "exit_date": idx[i_out].date(),
            "trading_days": n,
            "ramadan_ret_%": 100 * ram_ret,
            "placebo_mean_%": 100 * pm,
            "excess_%": 100 * (ram_ret - pm),
            "rank_vs_placebo": (cand < ram_ret).mean(),   # 0.5 = middle, 1 = beat all
            "n_placebo_windows": len(cand),
        })
        placebos.append(cand - pm)        # centred placebo excess for that year
    return pd.DataFrame(rows), placebos


def p_value(actual, null):
    return (1 + np.sum(null >= actual)) / (len(null) + 1)


summary, per_ticker_draws = [], {}
for t in prices.columns:
    table, placebos = per_year_table(prices[t])
    if table.empty:
        print(f"{t}: no usable Ramadan years, skipped")
        continue
    table.to_csv(f"results/per_year_{t}.csv", index=False)

    ex = table["excess_%"].to_numpy() / 100
    k = len(ex)
    draws = np.vstack([rng.choice(c, N_DRAWS) for c in placebos])   # years x draws
    null = draws.mean(axis=0)
    p = p_value(ex.mean(), null) if k >= MIN_YEARS_FOR_P else np.nan
    t_stat = ex.mean() / (ex.std(ddof=1) / np.sqrt(k)) if k > 1 else np.nan

    loo_worst_p, loo_year = np.nan, None
    if k > MIN_YEARS_FOR_P:
        for i in range(k):
            keep = np.arange(k) != i
            p_i = p_value(ex[keep].mean(), draws[keep].mean(axis=0))
            if np.isnan(loo_worst_p) or p_i > loo_worst_p:
                loo_worst_p, loo_year = p_i, int(table["hijri_year"].iloc[i])

    summary.append({
        "ticker": t,
        "role": "PRIMARY" if t == PRIMARY else "CONFIRM" if t in CONFIRM
                else "reference" if t == "SPY" else "extra",
        "years": k,
        "first_year_AH": int(table["hijri_year"].min()),
        "avg_ramadan_ret_%": table["ramadan_ret_%"].mean(),
        "avg_placebo_ret_%": table["placebo_mean_%"].mean(),
        "avg_excess_%": table["excess_%"].mean(),
        "median_excess_%": table["excess_%"].median(),
        "hit_rate_beats_median": (table["rank_vs_placebo"] > 0.5).mean(),
        "t_stat": t_stat,
        "p_value_one_sided": p,
        "leave_one_out_worst_p": loo_worst_p,
        "worst_p_when_dropping_AH": loo_year,
    })

summ = pd.DataFrame(summary)
summ.to_csv("results/summary.csv", index=False)

# ---- verdict against the pass rule fixed above ----
lines = []
pd.set_option("display.width", 200)
lines.append("RAMADAN vs RANDOM SAME-LENGTH WINDOWS")
lines.append(f"draws={N_DRAWS}  placebo range=+/-{HALF_RANGE_DAYS} days  seed={SEED}\n")
lines.append(summ.round(3).to_string(index=False))
lines.append("")

prim = summ[summ.ticker == PRIMARY]
if prim.empty:
    lines.append(f"VERDICT: cannot judge - no data for PRIMARY ({PRIMARY}).")
else:
    pr = prim.iloc[0]
    c1 = pr["avg_excess_%"] > 0 and pr["p_value_one_sided"] < 0.05
    lines.append(f"Rule 1  {PRIMARY}: excess {pr['avg_excess_%']:.2f}%  p={pr['p_value_one_sided']:.4f}"
                 f"  -> {'PASS' if c1 else 'FAIL'}")
    c2 = True
    for t in CONFIRM:
        row = summ[summ.ticker == t]
        if row.empty:
            lines.append(f"Rule 2  {t}: no data -> FAIL")
            c2 = False
        else:
            ok = row.iloc[0]["avg_excess_%"] > 0
            c2 &= ok
            lines.append(f"Rule 2  {t}: excess {row.iloc[0]['avg_excess_%']:.2f}% over "
                         f"{int(row.iloc[0]['years'])} years -> {'PASS' if ok else 'FAIL'}")
    lines.append(f"Info    {PRIMARY} leave-one-year-out worst p = {pr['leave_one_out_worst_p']:.4f}"
                 f" (dropping {pr['worst_p_when_dropping_AH']} AH)")
    lines.append("")
    lines.append("VERDICT: " + ("EFFECT CONFIRMED - candidate for deployment" if c1 and c2
                                else "NOT CONFIRMED - do not deploy"))

report = "\n".join(lines)
Path("results/report.txt").write_text(report)
print(report)
