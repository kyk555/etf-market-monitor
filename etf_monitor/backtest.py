"""Honest-report backtest — fixed buy-and-hold only.

This module exists to demonstrate the *report format* (the same kind of report
sold as an engineering deliverable), not to provide a strategy. The position is
100% buy-and-hold from the first bar: **no timing rules are included by design.**
All outputs are descriptions of what a fixed position would have experienced.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def _max_drawdown(close: pd.Series) -> tuple[float, str]:
    roll_max = close.cummax()
    dd = close / roll_max - 1.0
    idx = int(dd.values.argmin())
    return float(dd.iloc[idx] * 100), str(close.index[idx])


def buy_and_hold(df: pd.DataFrame) -> dict:
    """Compute the honest-report metric set for a fixed buy-and-hold position."""
    close = df.set_index("date")["close"].astype(float)
    close.index = pd.to_datetime(close.index)
    returns = close.pct_change().dropna()

    years = len(close) / TRADING_DAYS
    total_return = float(close.iloc[-1] / close.iloc[0] - 1)
    cagr = float((1 + total_return) ** (1 / years) - 1) if years > 0 else float("nan")
    ann_vol = float(returns.std() * np.sqrt(TRADING_DAYS))
    sharpe = float((returns.mean() * TRADING_DAYS) / (returns.std() * np.sqrt(TRADING_DAYS))) if returns.std() > 0 else float("nan")
    max_dd, max_dd_date = _max_drawdown(close)

    monthly = close.resample("ME").last().pct_change().dropna()
    yearly = close.resample("YE").last().pct_change().dropna()
    monthly_table = pd.DataFrame({"year": monthly.index.year, "month": monthly.index.month, "ret": monthly.values * 100}).pivot(index="year", columns="month", values="ret")

    report = {
        "start": str(close.index[0]),
        "end": str(close.index[-1]),
        "rows": int(len(close)),
        "years": round(years, 1),
        "total_return_pct": round(total_return * 100, 1),
        "cagr_pct": round(cagr * 100, 2),
        "ann_vol_pct": round(ann_vol * 100, 1),
        "sharpe": round(sharpe, 2),
        "max_dd_pct": round(max_dd, 1),
        "max_dd_date": max_dd_date,
        "best_year_pct": round(float(yearly.max() * 100), 1),
        "worst_year_pct": round(float(yearly.min() * 100), 1),
        "positive_months_pct": round(float((monthly > 0).mean() * 100), 1),
        "monthly_returns": monthly_table,
        "yearly_returns": yearly,
    }
    return report


def compute_summary(df: pd.DataFrame) -> dict:
    """Compact summary used by the cross-asset comparison table."""
    r = buy_and_hold(df)
    return {k: r[k] for k in ["start", "end", "years", "total_return_pct", "cagr_pct", "ann_vol_pct", "sharpe", "max_dd_pct"]}
