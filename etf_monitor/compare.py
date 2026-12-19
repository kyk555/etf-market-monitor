"""Cross-asset comparison — alignment, correlation, growth-of-100.

All descriptive: how assets *moved together*, not what to buy.
"""

from __future__ import annotations

import numpy as np
import pandas as pd


def align_closes(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Inner-join several close series on date; returns date-indexed wide frame."""
    series = {}
    for name, df in frames.items():
        s = df.set_index("date")["close"].astype(float)
        s.index = pd.to_datetime(s.index)
        series[name] = s
    return pd.DataFrame(series).dropna()


def correlation_matrix(wide: pd.DataFrame, window_days: int | None = None) -> pd.DataFrame:
    """Correlation of daily returns, optionally restricted to the last N days."""
    returns = wide.pct_change().dropna()
    if window_days:
        returns = returns.tail(window_days)
    return returns.corr()


def growth_of_100(wide: pd.DataFrame) -> pd.DataFrame:
    """Rebase every series to 100 at the first common date."""
    return wide / wide.iloc[0] * 100


def monthly_returns(close: pd.Series) -> pd.DataFrame:
    """Year x month table of monthly % returns (for the heatmap)."""
    monthly = close.resample("ME").last().pct_change().dropna()
    table = pd.DataFrame(
        {
            "year": monthly.index.year,
            "month": monthly.index.month,
            "ret": monthly.values * 100,
        }
    )
    return table.pivot(index="year", columns="month", values="ret")
