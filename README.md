# Did the Ramadan Effect Survive Its Own Discovery?

**Do stock markets in Muslim-majority countries still earn unusually high returns during Ramadan, now that the effect is published and known?**

## Paper

Chowdhry, Mohammad Azhan (2026). *Did the Ramadan Effect Survive Its Own Discovery? Out-of-Sample Evidence from Turkey, Malaysia, Indonesia and the United States, 1987–2026.* Islamic Investment Research Working Paper No. 2026-02 (revised December 2026). https://doi.org/10.5281/zenodo.24328963

- IIR page: https://islamicinvestmentresearch.com/paper.html?n=2026-02
- Original study tested here: Białkowski, Etebari and Wisniewski (2012), "Fast profits: Investor sentiment and stock returns during Ramadan", *Journal of Banking & Finance*. SSRN: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1470048

## Main finding

The original study found that, in 14 Muslim-majority markets from 1989 to 2007, Ramadan returns were much higher and less volatile than the rest of the year. Its sample ends in 2007, so almost two decades of later data have never been checked.

| Period | Markets | Ramadan windows (avg) | Random windows (avg) | One-sided p-value |
| --- | --- | --- | --- | --- |
| 1989–2007 (original sample) | Turkey, Malaysia, Indonesia, pooled | **5.27%** | 1.69% | 0.025 |
| 2008–2026 (after publication) | Turkey, Malaysia, Indonesia, pooled | **−0.06%** | 0.82% | 0.867 |
| 1994–2026 (control) | United States (SPY) | 0.81% | 0.94% | 0.57 |

- **The effect reproduces in the original period.** Ramadan windows beat random windows of the same length, as the original study reported.
- **It disappeared afterwards.** From 2008 on, Ramadan underperformed its random benchmark in every market tested.
- **The US control shows nothing**, as expected for a market where Ramadan should not matter.
- **Conclusion:** the Ramadan effect is an anomaly that vanished after its sample period. It should not be traded, and it does not justify a seasonal tilt in a Shariah-compliant equity portfolio.

## Update (December 2026): US Shariah-compliant funds

Version 2 of the paper adds a test on the funds a Muslim investor in North America would actually hold (folder `us_shariah_funds/`). Each Ramadan is compared with every window of the same length within about six months of it in the same year (10,000 random draws, seed 2026). The decision rule was fixed before running: Amana Income (AMANX) must show a positive excess with p < 0.05, and HLAL and SPUS must also be positive.

| Series | Ramadans | Ramadan avg | Same-year random avg | Excess | One-sided p-value |
| --- | --- | --- | --- | --- | --- |
| AMANX (Amana Income) | 41 (1987–2026) | 0.40% | 0.82% | −0.42% | 0.78 |
| AMAGX (Amana Growth) | 34 (1994–2026) | 1.11% | 1.02% | +0.09% | 0.46 |
| HLAL | 7 (2020–2026) | −0.76% | 1.77% | −2.53% | 0.91 |
| SPUS | 7 (2020–2026) | −1.33% | 1.86% | −3.19% | 0.94 |
| SPY (conventional, reference) | 35 (1993–2026) | 0.89% | 0.97% | −0.08% | 0.55 |

- **No effect in US Shariah-compliant funds.** The rule fails; with 41 Ramadans, any true effect is below about +0.6% per Ramadan.
- **Same before/after-2008 pattern in the US.** Before 2008, Ramadan beat same-year windows in AMAGX (+3.28 points, p = 0.005) and SPY (+2.25, p = 0.011); from 2008 it trailed them in AMANX, AMAGX and SPY by about two points.
- **Possible seasonal explanation.** 16 of the 20 Ramadans in 1989–2007 fell between November and April, the historically stronger half of the year; only 6 of the 19 in 2008–2026 did. Part of the pattern may be seasonal rather than religious. This is not tested here.

Full results for every series (UMMA, SPRE and SPWO included) are in `us_shariah_funds/results/`.

## Method

- **Rule:** buy the index at the last close before Ramadan begins, sell at the last close of Ramadan (the day before Eid al-Fitr).
- **Ramadan dates:** converted from the Hijri calendar with `hijri-converter` (`dates.py`).
- **Benchmark:** each market's Ramadan returns are compared with 5,000 sets of random windows of the same lengths, drawn from the same market and period. The p-value is the share of random sets whose average return is at least the Ramadan average (one-sided, non-parametric).
- **Pooling:** the three markets are combined with equal weight.
- **Split:** 1989–2007 matches the original study's sample; 2008–2026 is the out-of-sample period.
- **Random seed:** 42, so the random windows are the same on every run.

## Data

Daily closing levels from Yahoo Finance, downloaded with `yfinance`:

| Market | Ticker |
| --- | --- |
| Turkey | `XU100.IS` (BIST 100) |
| Malaysia | `^KLSE` (FTSE Bursa Malaysia KLCI) |
| Indonesia | `^JKSE` (Jakarta Composite) |
| United States (control) | `SPY` |

Prices are downloaded when the scripts run and are not stored in this repository.

## How to run

```
pip install -r requirements.txt
python split.py       # main result: 1989-2007 vs 2008-2026, per market and pooled
python backtest.py    # US control (SPY)
python markets.py     # full-period result for each market
python dates.py       # prints the Ramadan start and end dates used
```

For the US Shariah funds test (run from inside `us_shariah_funds/`):

```
cd us_shariah_funds
python 01_ramadan_dates.py              # Ramadan dates 1985-2026 (hijridate, Umm al-Qura)
python 02_download_prices.py            # adjusted closes for AMANX, AMAGX, HLAL, SPUS, SPRE, UMMA, SPWO, SPY
python 03_ramadan_vs_random_windows.py  # same-year random-window test and the decision rule
python 04_split_at_2008.py              # the same test split at 2007/2008
```

Yahoo Finance revises past data from time to time, so a new download can differ slightly from the figures above.

## Files

| File | What it does |
| --- | --- |
| `dates.py` | Converts each Hijri year's Ramadan to Gregorian start and end dates |
| `split.py` | The main test: each market and the pooled average, split into 1989–2007 and 2008–2026 |
| `backtest.py` | The same test on SPY, as a control |
| `markets.py` | The test over each market's full history. It also tries Saudi Arabia (`^TASI.SR`), which is not part of the paper's sample |
| `us_shariah_funds/01_ramadan_dates.py` | Ramadan dates 1985–2026 for the US funds test |
| `us_shariah_funds/02_download_prices.py` | Downloads adjusted closes for the US Shariah funds and SPY |
| `us_shariah_funds/03_ramadan_vs_random_windows.py` | Same-year random-window test, fixed decision rule, results per fund |
| `us_shariah_funds/04_split_at_2008.py` | Same test split at 2007/2008 for AMANX, AMAGX and SPY |
| `us_shariah_funds/results/` | Output of the December 2026 run |
| `paper/` | PDF of the paper (IIR Working Paper 2026-02, version 2) |
| `requirements.txt` | Package versions used |

## Limitations

- The indices are price indices: dividends are not included, and returns are before trading costs.
- An index cannot be bought directly; a real trade would use an index fund or ETF, with tracking error and costs.
- Ramadan dates follow the calculated Umm al-Qura calendar. In countries that start Ramadan by moon sighting, the actual start can differ by a day.
- The test covers three of the original study's 14 markets, so it checks part of the original sample, not all of it.
- Free Yahoo Finance data for the early 1990s may be less reliable than recent data.

## Use of AI

The author chose the research question, made all methodological decisions and ran the analysis. Code and text were drafted with the assistance of an AI model (Claude, Anthropic) and reviewed by the author.
