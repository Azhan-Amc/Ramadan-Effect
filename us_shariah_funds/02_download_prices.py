"""
Step 2 - Download adjusted daily closes (dividends included) from Yahoo.

Writes data/prices.csv (one column per ticker) and data/price_coverage.csv.

Needs:  pip3 install yfinance pandas

Tickers:
  AMANX  Amana Income (Saturna)        - PRIMARY series, longest halal history
  AMAGX  Amana Growth (Saturna)        - confirmation, long history
  HLAL   Wahed FTSE USA Shariah ETF    - confirmation (what you could actually buy)
  SPUS   SP Funds S&P 500 Sharia ETF   - confirmation (what you could actually buy)
  SPRE, UMMA, SPWO                     - extra robustness, short histories
  MNZL.NE  Manzil ETF on Cboe Canada   - check the Yahoo symbol; dropped if no data
  SPY    S&P 500 (not halal)           - reference only: is the effect market-wide?
Edit EXTRA if your report has other halal ETFs. Do NOT change PRIMARY later.
"""
from pathlib import Path

import pandas as pd
import yfinance as yf

PRIMARY = ["AMANX"]
CONFIRM = ["HLAL", "SPUS"]
EXTRA = ["AMAGX", "SPRE", "UMMA", "SPWO", "MNZL.NE"]
REFERENCE = ["SPY"]
TICKERS = PRIMARY + CONFIRM + EXTRA + REFERENCE

raw = yf.download(TICKERS, start="1985-01-01", auto_adjust=True,
                  progress=False, group_by="column")
prices = raw["Close"]

empty = [t for t in prices.columns if prices[t].dropna().empty]
if empty:
    print("No data for (dropped):", empty)
    prices = prices.drop(columns=empty)

Path("data").mkdir(exist_ok=True)
prices.to_csv("data/prices.csv")

cov = pd.DataFrame({
    "first_date": prices.apply(lambda s: s.dropna().index.min().date()),
    "last_date": prices.apply(lambda s: s.dropna().index.max().date()),
    "trading_days": prices.notna().sum(),
})
cov.to_csv("data/price_coverage.csv")
print(cov.to_string())
