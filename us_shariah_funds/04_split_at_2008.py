"""
Step 4 - Same test as step 3, split at 2007/2008 like the original Ramadan paper
(the end of Bialkowski, Etebari and Wisniewski's sample).

Only for series with Ramadans on both sides of the split: AMANX, AMAGX, SPY.
Same placebo method as step 3 (same-length windows within +/-177 days, same year).

Output: results/split_2008.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

TICKERS = ["AMANX", "AMAGX", "SPY"]
SPLIT_YEAR = 2008          # Ramadans starting in 2008 or later go to the "after" period
N_DRAWS = 10_000
HALF_RANGE_DAYS = 177
MIN_PLACEBO_WINDOWS = 60
SEED = 2026

prices = pd.read_csv("data/prices.csv", index_col=0, parse_dates=True)
ram = pd.read_csv("data/ramadan_dates.csv", parse_dates=["start", "last_day"])
Path("results").mkdir(exist_ok=True)
rng = np.random.default_rng(SEED)


def per_year(series):
    s = series.dropna()
    idx = s.index
    logp = np.log(s.to_numpy())
    out = []
    for _, r in ram.iterrows():
        i_in = idx.searchsorted(r.start) - 1
        i_out = idx.searchsorted(r.last_day, side="right") - 1
        if i_in < 0 or idx[-1] < r.last_day or i_out <= i_in:
            continue
        n = i_out - i_in
        lo = idx.searchsorted(r.start - pd.Timedelta(days=HALF_RANGE_DAYS))
        hi = idx.searchsorted(r.last_day + pd.Timedelta(days=HALF_RANGE_DAYS), side="right") - 1
        starts = np.arange(lo, hi - n + 1)
        starts = starts[(starts + n <= i_in) | (starts >= i_out)]
        if len(starts) < MIN_PLACEBO_WINDOWS:
            continue
        cand = np.exp(logp[starts + n] - logp[starts]) - 1
        ram_ret = np.exp(logp[i_out] - logp[i_in]) - 1
        out.append((r.start.year, ram_ret, cand.mean(), cand - cand.mean()))
    return out


rows = []
for t in TICKERS:
    years = per_year(prices[t])
    for label, keep in [("before 2008", lambda y: y < SPLIT_YEAR),
                        ("2008 and after", lambda y: y >= SPLIT_YEAR)]:
        sub = [y for y in years if keep(y[0])]
        ex = np.array([r - pm for _, r, pm, _ in sub])
        draws = np.vstack([rng.choice(c, N_DRAWS) for *_, c in sub])
        null = draws.mean(axis=0)
        rows.append({
            "ticker": t,
            "period": label,
            "ramadans": len(sub),
            "first_year": min(y for y, *_ in sub),
            "last_year": max(y for y, *_ in sub),
            "avg_ramadan_ret_%": 100 * np.mean([r for _, r, _, _ in sub]),
            "avg_placebo_ret_%": 100 * np.mean([pm for _, _, pm, _ in sub]),
            "avg_excess_%": 100 * ex.mean(),
            "share_positive_excess": (ex > 0).mean(),
            "p_value_one_sided": (1 + np.sum(null >= ex.mean())) / (N_DRAWS + 1),
        })

df = pd.DataFrame(rows)
df.to_csv("results/split_2008.csv", index=False)
print(df.round(3).to_string(index=False))
