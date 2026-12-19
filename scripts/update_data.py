#!/usr/bin/env python
"""Refresh bundled datasets from public sources, for the weekly CI update.

Each section is independent and fails soft: on error it keeps the previous file
and reports. Sources: yfinance (QQQ, ^NDX, ^IXIC), FRED CSV endpoint (retail
sales / core PCE / industrial production), yfinance fundamentals (MSFT capex,
NVDA revenue).

    python scripts/update_data.py
"""

from __future__ import annotations

import io
import sys
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36"}

results: list[str] = []


def ok(name: str, detail: str) -> None:
    results.append(f"OK   {name}: {detail}")


def fail(name: str, detail: str) -> None:
    results.append(f"FAIL {name}: {detail}")


def save(df: pd.DataFrame, name: str) -> bool:
    path = DATA / name
    new = df.to_csv(index=False)
    old = path.read_text() if path.exists() else ""
    if new.strip() == old.strip():
        return False
    path.write_text(new, encoding="utf-8")
    return True


def yf_daily(symbol: str) -> pd.DataFrame | None:
    try:
        import yfinance as yf

        raw = yf.download(symbol, start="1970-01-01", auto_adjust=False, progress=False)
        if raw is None or raw.empty:
            return None
        raw = raw.reset_index()
        if isinstance(raw.columns, pd.MultiIndex):
            raw.columns = [c[0] for c in raw.columns]
        df = pd.DataFrame(
            {
                "date": pd.to_datetime(raw["Date"]).dt.strftime("%Y-%m-%d"),
                "open": raw["Open"], "high": raw["High"], "low": raw["Low"],
                "close": raw["Close"], "volume": raw["Volume"],
            }
        ).dropna(subset=["close"]).sort_values("date")
        return df
    except Exception as e:  # noqa: BLE001
        fail(symbol, repr(e)[:120])
        return None


def update_prices() -> None:
    mapping = {"QQQ": ("sample_qqq.csv", 1999), "^NDX": ("sample_ndx.csv", 1985), "^IXIC": ("sample_ixic.csv", 1971)}
    for symbol, (fname, from_year) in mapping.items():
        df = yf_daily(symbol)
        if df is None:
            continue
        changed = save(df[df["date"] >= f"{from_year}-01-01"].reset_index(drop=True), fname)
        full_close = df[["date", "close"]]
        if symbol == "^IXIC":
            changed |= save(full_close, "sample_ixic_full.csv")
        if symbol == "^NDX":
            changed |= save(full_close, "sample_ndx_full.csv")
        ok(symbol, f"{len(df)} bars{' (updated)' if changed else ' (unchanged)'}")


def update_macro() -> None:
    """Retail sales (RSXFS), core PCE (PCEPILFE), industrial production (INDPRO) → YoY %."""
    try:
        frames = {}
        for fred_id, label in [("RSXFS", "美国零售销售同比"), ("PCEPILFE", "美国核心PCE同比"), ("INDPRO", "美国工业产出同比")]:
            url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={fred_id}"
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                raw = pd.read_csv(io.StringIO(r.read().decode("utf-8-sig")))
            raw.columns = ["date", "value"]
            raw["date"] = pd.to_datetime(raw["date"])
            raw = raw.set_index("date").sort_index()
            raw["value"] = pd.to_numeric(raw["value"], errors="coerce")
            yoy = raw["value"].pct_change(12) * 100
            frames[label] = yoy.dropna()
        rows = []
        for label, s in frames.items():
            for date, v in s.items():
                rows.append({"date": date.strftime("%Y-%m-%d"), "indicator": label,
                             "value": round(float(v), 2),
                             "source": f"FRED {next(k for k, vv in [('RSXFS', '零售销售'), ('PCEPILFE', '核心PCE'), ('INDPRO', '工业产出')] if label.endswith(vv))} 同比（美国官方统计）"})
        out = pd.DataFrame(rows).sort_values(["date", "indicator"])
        changed = save(out[out["date"] >= "2000-01-01"], "sample_macro_us.csv")
        ok("macro", f"{len(out)} months{' (updated)' if changed else ' (unchanged)'}")
    except Exception as e:  # noqa: BLE001
        fail("macro", repr(e)[:120])


if __name__ == "__main__":
    update_prices()
    update_macro()
    print("\n".join(results))
    # always exit 0 — the weekly job should not fail the repo on a source hiccup
    sys.exit(0)
