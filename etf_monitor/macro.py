"""Macro quadrant — momentum-deviation scoring for one economy.

Methodology (educational, mirrors widely used growth/price regime frameworks):
for each indicator take ``momentum = mean(last 3 months) - mean(last 24 months)``
(the indicator's own marginal change), then score it as its trailing 10-year
percentile mapped to ``2 * pct - 1``. Axes:
- growth axis = demand indicators (retail sales, industrial production)
- price axis  = inflation indicators (core PCE)

Quadrants (both axes from momentum scores): growth>0 & price>0 expansion,
growth>0 & price<=0 recovery, growth<=0 & price>0 stagflation-pressure,
growth<=0 & price<=0 contraction. Descriptive only.
"""

from __future__ import annotations

import pandas as pd

GROWTH_KEYS = ("零售销售", "工业产出", "retail", "industrial")
PRICE_KEYS = ("PCE", "CPI", "通胀")


def _score(series: pd.Series, lookback_years: int = 10) -> pd.Series:
    """Rolling percentile of the series mapped to [-1, +1]."""
    s = series.dropna()
    rank = s.rolling(12 * lookback_years, min_periods=36).apply(lambda w: (w < w[-1]).mean(), raw=True)
    return (2 * rank - 1).reindex(series.index)


def compute(df: pd.DataFrame, economy: str | None = None) -> dict:
    """``df`` columns: date, indicator, value (long format, monthly)."""
    if economy:
        df = df[df["indicator"].str.contains(economy)] if "indicator" in df.columns else df
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    wide = df.pivot_table(index="date", columns="indicator", values="value", aggfunc="last").sort_index()
    wide.index = pd.to_datetime(wide.index)

    growth_cols = [c for c in wide.columns if any(k.lower() in c.lower() for k in GROWTH_KEYS)]
    price_cols = [c for c in wide.columns if any(k.lower() in c.lower() for k in PRICE_KEYS)]
    growth = wide[growth_cols].mean(axis=1) if growth_cols else wide.iloc[:, 0]
    price = wide[price_cols].mean(axis=1) if price_cols else wide.iloc[:, -1]

    growth_mom = growth.rolling(3).mean() - growth.rolling(24).mean()
    price_mom = price.rolling(3).mean() - price.rolling(24).mean()
    growth_score = _score(growth_mom)
    price_score = _score(price_mom)

    cur = pd.DataFrame({"growth": growth_score, "price": price_score}).dropna()

    def quad(g, p):
        if g > 0 and p > 0:
            return "expansion"
        if g > 0 and p <= 0:
            return "recovery"
        if g <= 0 and p > 0:
            return "stagflation-pressure"
        return "contraction"

    cur["quadrant"] = [quad(g, p) for g, p in zip(cur["growth"], cur["price"])]
    return {
        "growth_cols": growth_cols,
        "price_cols": price_cols,
        "trajectory": cur,
        "current": cur.iloc[-1],
        "n_months": int(len(cur)),
    }


def quadrant_colors() -> dict:
    return {
        "expansion": "#7ee787",
        "recovery": "#7ea6d9",
        "stagflation-pressure": "#fab219",
        "contraction": "#e57373",
    }
