"""Mechanical swing detection — the ±10% top/bottom rule.

A swing **top** is confirmed on the first day the close falls 10% below the
running peak since the last bottom; the top is stamped at the running peak.
A swing **bottom** is confirmed on the first day the close rebounds 10% above
the running trough since the last top; the bottom is stamped at the trough.

This is a descriptive map of history: every stamp happens **after** the fact
(confirmation lag is measured and reported, never hidden). It is not a timing tool.
"""

from __future__ import annotations

import pandas as pd

DROP = 0.10
REBOUND = 0.10


def detect_swings(df: pd.DataFrame) -> list[dict]:
    """Detect alternating top/bottom episodes on a close series.

    ``df`` needs ``date`` and ``close`` columns. Returns a list of episodes:
    ``{top_date, top_price, bottom_date, bottom_price, depth_pct, duration_days,
    confirm_lag_days}`` where confirm_lag_days counts trading days from the
    bottom stamp to its confirmation day.
    """
    dates = df["date"].tolist()
    closes = df["close"].astype(float).tolist()
    episodes: list[dict] = []

    at_peak = True
    peak_i, peak_p = 0, closes[0]
    trough_i, trough_p = 0, closes[0]
    top_i = 0
    bottom_confirm_i = None

    for i, p in enumerate(closes):
        if at_peak:
            if p > peak_p:
                peak_i, peak_p = i, p
            if p <= peak_p * (1 - DROP):
                top_i = peak_i            # top stamped at the running peak
                at_peak = False
                trough_i, trough_p = i, p
        else:
            if p < trough_p:
                trough_i, trough_p = i, p
            if p >= trough_p * (1 + REBOUND):
                depth = trough_p / peak_p - 1.0
                episodes.append(
                    {
                        "top_date": dates[top_i],
                        "top_price": peak_p,
                        "bottom_date": dates[trough_i],
                        "bottom_price": trough_p,
                        "depth_pct": round(depth * 100, 2),
                        "duration_days": trough_i - top_i,
                        # trading days from the trough to the rebound-confirmation day
                        "confirm_lag_days": i - trough_i,
                        "confirmed_date": dates[i],
                    }
                )
                at_peak = True
                peak_i, peak_p = i, p
    return episodes
