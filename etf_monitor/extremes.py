"""Extreme-return statistics — a historical portrait of one long price series.

All descriptive: what the past actually did, with honest negative space
(worst years, deepest drawdowns) given the same weight as the best years.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def portrait(close: pd.Series) -> dict:
    """Compute the headline portrait stats for a long close series.

    ``close`` is a date-indexed series spanning decades.
    """
    close = close.dropna()
    years_span = (close.index[-1] - close.index[0]).days / 365.25
    cagr = (close.iloc[-1] / close.iloc[0]) ** (1 / years_span) - 1

    yearly = close.resample("YE").last().pct_change().dropna()
    yearly.index = yearly.index.year
    monthly = close.resample("ME").last().pct_change().dropna()

    roll_max = close.cummax()
    dd = close / roll_max - 1.0
    trough_i = int(dd.values.argmin())
    # recovery: first later date the series regains its prior running maximum
    peak_before = roll_max.iloc[trough_i]
    after = close.iloc[trough_i:]
    recovered = after[after >= peak_before * 0.999]
    recovery_years = ((recovered.index[0] - close.index[trough_i]).days / 365.25) if len(recovered) else None

    daily_moves = close.pct_change().dropna()
    extreme_days = (
        pd.DataFrame({"pct": daily_moves * 100, "abs": daily_moves.abs()})
        .sort_values("abs", ascending=False)
        .head(10)
        .drop(columns="abs")
        .sort_index()
    )

    return {
        "start": str(close.index[0].date()),
        "end": str(close.index[-1].date()),
        "years_span": round(years_span, 1),
        "growth_multiple": round(float(close.iloc[-1] / close.iloc[0]), 1),
        "cagr_pct": round(float(cagr * 100), 2),
        "best_years": [(int(k), round(float(v) * 100, 1)) for k, v in yearly.nlargest(3).items()],
        "worst_years": [(int(k), round(float(v) * 100, 1)) for k, v in yearly.nsmallest(3).items()],
        "max_drawdown_pct": round(float(dd.iloc[trough_i]) * 100, 1),
        "max_drawdown_date": str(close.index[trough_i].date()),
        "recovery_years": round(recovery_years, 1) if recovery_years else None,
        "positive_months_pct": round(float((monthly > 0).mean() * 100), 1),
        "extreme_days": extreme_days,
        "dd_series": dd,
        "yearly_returns": yearly,
        "monthly_table": monthly_returns_table(close),
    }


def monthly_returns_table(close: pd.Series) -> pd.DataFrame:
    """Year x month table of monthly % returns."""
    monthly = close.resample("ME").last().pct_change().dropna()
    frame = pd.DataFrame({"year": monthly.index.year, "month": monthly.index.month, "ret": monthly.values * 100})
    return frame.pivot(index="year", columns="month", values="ret")
