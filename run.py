#!/usr/bin/env python
"""CLI entry point.

Examples:
    python run.py --demo                          # bundled QQQ sample data -> output/QQQ_panel.html
    python run.py --ticker QQQ --source yfinance  # fetch fresh bars (needs yfinance)
    python run.py --ticker 510300 --source akshare  # China-listed ETF (needs akshare)
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from etf_monitor import backtest as bt_mod
from etf_monitor import fetch as fetch_mod
from etf_monitor import metrics as metrics_mod
from etf_monitor import pages
from etf_monitor import panel as panel_mod


def main() -> int:
    ap = argparse.ArgumentParser(description="ETF Market Monitor — educational pipeline")
    ap.add_argument("--demo", action="store_true", help="run on the bundled QQQ sample CSV")
    ap.add_argument("--ticker", help="ETF symbol, e.g. QQQ / SPY / 510300")
    ap.add_argument("--source", choices=["yfinance", "akshare"], default="yfinance")
    ap.add_argument("--csv", help="path to a local OHLCV CSV (date,open,high,low,close,volume)")
    ap.add_argument("--report", action="store_true", help="also write the honest buy-and-hold report page")
    ap.add_argument("--out", default=str(ROOT / "output"), help="output directory")
    args = ap.parse_args()

    if args.demo or args.csv:
        csv_path = Path(args.csv) if args.csv else ROOT / "data" / "sample_qqq.csv"
        df = fetch_mod.load_csv(csv_path)
        symbol = args.ticker or csv_path.stem.replace("sample_", "").upper()
    elif args.ticker:
        symbol = args.ticker
        df = fetch_mod.fetch(symbol, source=args.source)
    else:
        ap.error("provide --demo, --csv or --ticker")

    m = metrics_mod.compute(df)
    if args.report:
        report = bt_mod.buy_and_hold(df)
        out_report = Path(args.out) / f"{symbol}_report.html"
        out_report.write_text(pages.render_report(symbol, report), encoding="utf-8")
        print(f"report written -> {out_report}")
    out = panel_mod.write_panel(symbol, m, Path(args.out) / f"{symbol}_panel.html")
    print(
        f"{symbol}: close {m['last_close']} | percentile {m['price_percentile']}/100 | "
        f"{'above' if m['above_ma20'] else 'below'} MA20 | drawdown {m['drawdown_52w_pct']:+.1f}%"
    )
    print(f"panel written -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
