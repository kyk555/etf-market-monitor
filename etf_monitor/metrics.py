"""Descriptive metrics for an ETF price series.

Everything here is a *description of what already happened* — position, distance,
percentile — deliberately not a prediction or a trading signal. See the README
disclaimer.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def _pct_rank(series: pd.Series, window: int) -> float:
    """Percentile (0-100) of the last value within its trailing window."""
    tail = series.dropna().tail(window)
    if len(tail) < 2:
        return float("nan")
    return float((tail < tail.iloc[-1]).mean() * 100)


def compute(df: pd.DataFrame, percentile_window_years: int = 10) -> dict:
    """Compute the full metric set for one OHLCV dataframe.

    Returns a flat dict of scalars plus the enriched frame under ``"frame"``.
    """
    close = df["close"].astype(float)
    frame = df.copy()
    frame["ma20"] = close.rolling(20).mean()
    frame["ma60"] = close.rolling(60).mean()
    rolling_high = close.rolling(TRADING_DAYS).max()
    frame["drawdown"] = close / rolling_high - 1.0

    last = float(close.iloc[-1])
    ann_vol = float(close.pct_change().std() * np.sqrt(TRADING_DAYS) * 100)

    metrics = {
        "symbol": str(df["symbol"].iloc[0]) if "symbol" in df.columns else "",
        "as_of": str(df["date"].iloc[-1]),
        "last_close": last,
        # where today's price sits inside its own 10y history (0-100)
        "price_percentile": round(_pct_rank(close, percentile_window_years * TRADING_DAYS), 1),
        # trend position: price vs its own moving averages
        "above_ma20": bool(last > frame["ma20"].iloc[-1]),
        "above_ma60": bool(last > frame["ma60"].iloc[-1]),
        "ma20": round(float(frame["ma20"].iloc[-1]), 2),
        "ma60": round(float(frame["ma60"].iloc[-1]), 2),
        # distance from the 52-week high (negative = below it)
        "drawdown_52w_pct": round(float(frame["drawdown"].iloc[-1] * 100), 2),
        # trailing realized volatility, annualized, in %
        "ann_vol_pct": round(ann_vol, 1),
        # trailing returns in %
        "ret_21d_pct": round(float((close.iloc[-1] / close.iloc[-22] - 1) * 100), 2) if len(close) > 22 else float("nan"),
        "ret_63d_pct": round(float((close.iloc[-1] / close.iloc[-64] - 1) * 100), 2) if len(close) > 64 else float("nan"),
        "ret_252d_pct": round(float((close.iloc[-1] / close.iloc[-253] - 1) * 100), 2) if len(close) > 253 else float("nan"),
        "rows": int(len(df)),
        "frame": frame,
    }
    return metrics
