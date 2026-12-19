"""Smoke tests for the metrics module (pure pandas, no network)."""

import numpy as np
import pandas as pd

from etf_monitor.metrics import compute


def _synthetic(n: int = 300, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    steps = rng.normal(loc=0.0004, scale=0.01, size=n)
    close = 100 * np.exp(np.cumsum(steps))
    return pd.DataFrame(
        {
            "date": pd.date_range("2024-01-01", periods=n, freq="B").strftime("%Y-%m-%d"),
            "open": close * 0.999,
            "high": close * 1.005,
            "low": close * 0.995,
            "close": close,
            "volume": rng.integers(1e6, 5e6, size=n),
        }
    )


def test_compute_returns_expected_keys():
    m = compute(_synthetic())
    for key in ["last_close", "price_percentile", "above_ma20", "above_ma60", "drawdown_52w_pct", "ann_vol_pct", "frame"]:
        assert key in m


def test_percentile_in_range():
    m = compute(_synthetic())
    assert 0 <= m["price_percentile"] <= 100


def test_drawdown_nonpositive():
    m = compute(_synthetic())
    assert m["drawdown_52w_pct"] <= 0
