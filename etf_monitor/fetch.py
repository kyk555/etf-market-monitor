"""Fetch daily OHLCV bars for ETFs from public sources.

Two optional sources (imported lazily so the core package only needs pandas):
- ``yfinance`` for US-listed ETFs (QQQ, SPY, ...)
- ``akshare``  for China-listed ETFs (510300, 512100, ...)

Bars are cached as CSV under ``data/`` so repeated runs are offline-friendly.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

COLUMNS = ["date", "open", "high", "low", "close", "volume"]


def _normalize(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"]).dt.strftime("%Y-%m-%d")
    df = df[COLUMNS].sort_values("date").reset_index(drop=True)
    return df


def _cache_path(symbol: str) -> Path:
    safe = symbol.replace(".", "_").replace("/", "_")
    return DATA_DIR / f"{safe}_daily.csv"


def fetch_yfinance(symbol: str, start: str = "2015-01-01") -> pd.DataFrame:
    """Daily bars for a US-listed ETF via yfinance."""
    import yfinance as yf

    raw = yf.download(symbol, start=start, auto_adjust=False, progress=False)
    if raw.empty:
        raise RuntimeError(f"yfinance returned no data for {symbol}")
    raw = raw.reset_index()
    df = pd.DataFrame(
        {
            "date": raw["Date"],
            "open": raw["Open"],
            "high": raw["High"],
            "low": raw["Low"],
            "close": raw["Close"],
            "volume": raw["Volume"],
        }
    )
    # yfinance may return MultiIndex columns for some versions
    if isinstance(df["close"], pd.DataFrame):
        df.columns = [c if isinstance(c, str) else c[0] for c in df.columns]
        for col in COLUMNS[1:]:
            df[col] = df[col].squeeze()
    return _normalize(df)


def fetch_akshare(symbol: str, start: str = "2015-01-01") -> pd.DataFrame:
    """Daily bars for a China-listed ETF via akshare (eastmoney backend)."""
    import akshare as ak

    raw = ak.fund_etf_hist_em(symbol=symbol, period="daily", adjust="qfq")
    if raw.empty:
        raise RuntimeError(f"akshare returned no data for {symbol}")
    df = pd.DataFrame(
        {
            "date": raw["日期"],
            "open": raw["开盘"],
            "high": raw["最高"],
            "low": raw["最低"],
            "close": raw["收盘"],
            "volume": raw["成交量"],
        }
    )
    df = _normalize(df)
    return df[df["date"] >= start].reset_index(drop=True)


def fetch(symbol: str, source: str = "yfinance", start: str = "2015-01-01", use_cache: bool = True) -> pd.DataFrame:
    """Fetch bars with a local CSV cache; falls back to the source on cache miss."""
    path = _cache_path(symbol)
    if use_cache and path.exists():
        return pd.read_csv(path)
    if source == "yfinance":
        df = fetch_yfinance(symbol, start)
    elif source == "akshare":
        df = fetch_akshare(symbol, start)
    else:
        raise ValueError(f"unknown source: {source}")
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    return df


def load_csv(path: str | Path) -> pd.DataFrame:
    """Load bars from a local CSV (used for the bundled sample data)."""
    df = pd.read_csv(path)
    missing = set(COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing columns: {sorted(missing)}")
    return _normalize(df)
