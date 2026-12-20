"""
Step 1 - Ramadan dates, 1985 to 2026 (Umm al-Qura calendar).

Writes data/ramadan_dates.csv with one row per Ramadan:
  hijri_year, start (1 Ramadan), last_day (29 or 30 Ramadan), eid (1 Shawwal)

Needs:  pip3 install hijridate
Note: actual start can differ by +/- 1 day by country (moon sighting).
      Compare a few rows with your old dates.py before moving on.
"""
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
from hijridate import Hijri

FIRST_HIJRI_YEAR = 1405   # Ramadan 1405 = May 1985
LAST_HIJRI_YEAR = 1447    # Ramadan 1447 = Feb-Mar 2026 (last complete one)


def to_date(g):
    return date(g.year, g.month, g.day)


rows = []
for hy in range(FIRST_HIJRI_YEAR, LAST_HIJRI_YEAR + 1):
    start = to_date(Hijri(hy, 9, 1).to_gregorian())
    eid = to_date(Hijri(hy, 10, 1).to_gregorian())
    rows.append({
        "hijri_year": hy,
        "start": start,
        "last_day": eid - timedelta(days=1),
        "eid": eid,
        "length_days": (eid - start).days,
    })

Path("data").mkdir(exist_ok=True)
df = pd.DataFrame(rows)
df.to_csv("data/ramadan_dates.csv", index=False)

print(f"Saved {len(df)} Ramadans to data/ramadan_dates.csv")
print(df.tail(8).to_string(index=False))
