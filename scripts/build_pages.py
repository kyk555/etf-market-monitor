#!/usr/bin/env python
"""Build all demo pages into docs/ (for GitHub Pages) from the bundled samples.

    python scripts/build_pages.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from etf_monitor import backtest as bt_mod
from etf_monitor import compare as cmp_mod
from etf_monitor import extremes as ex_mod
from etf_monitor import fetch as fetch_mod
from etf_monitor import metrics as metrics_mod
from etf_monitor import pages
from etf_monitor import swings as sw_mod

DATA = ROOT / "data"
DOCS = ROOT / "docs"


def build() -> None:
    # 1. single-ticker panel (QQQ, 2015+)
    qqq = fetch_mod.load_csv(DATA / "sample_qqq.csv")
    m = metrics_mod.compute(qqq)
    panel_mod.write_panel("QQQ", m, DOCS / "qqq.html")

    # 2. honest buy-and-hold report (QQQ)
    report = bt_mod.buy_and_hold(qqq)
    (DOCS / "qqq_report.html").write_text(pages.render_report("QQQ", report), encoding="utf-8")

    # 3. family comparison (QQQ vs NDX vs IXIC, 2015+)
    trio = {
        "QQQ": qqq,
        "NDX": fetch_mod.load_csv(DATA / "sample_ndx.csv"),
        "IXIC": fetch_mod.load_csv(DATA / "sample_ixic.csv"),
    }
    (DOCS / "compare.html").write_text(pages.render_compare(trio), encoding="utf-8")

    # 3b. macro quadrant (United States sample — public official statistics)
    macro_raw = pd.read_csv(DATA / "sample_macro_us.csv")
    from etf_monitor import macro as macro_mod

    macro_stats = macro_mod.compute(macro_raw)
    macro_stats["frozen_note"] = "full US series through the latest official release · frozen snapshot — the pipeline refreshes live in production, the public demo ships at this cutoff"
    (DOCS / "macro.html").write_text(
        pages.render_macro("United States", macro_stats, macro_raw),
        encoding="utf-8",
    )

    # 3c. AI value-chain hub (full compiled dataset, frozen snapshot)
    cloud = pd.read_csv(DATA / "ai_chain" / "ai_chain_cloud_cashflow.csv")
    semis = pd.read_csv(DATA / "ai_chain" / "ai_chain_semis_cashflow.csv")
    power = pd.read_csv(DATA / "ai_chain" / "ai_chain_power_cashflow.csv")
    (DOCS / "ai_chain.html").write_text(pages.render_ai_chain(cloud, semis, power), encoding="utf-8")

    # 4. Nasdaq portrait (IXIC 1971+, NDX 1985+, ±10% swing episodes)
    ixic_close = pd.read_csv(DATA / "sample_ixic_full.csv").set_index("date")["close"].astype(float)
    ixic_close.index = pd.to_datetime(ixic_close.index)
    stats = ex_mod.portrait(ixic_close)
    stats["growth_series"] = ixic_close
    # monthly table / positive-month share recompute on NDX (1985+) to match the heatmap label
    ndx_series = pd.read_csv(DATA / "sample_ndx_full.csv").set_index("date")["close"].astype(float)
    ndx_series.index = pd.to_datetime(ndx_series.index)
    stats["monthly_table"] = ex_mod.monthly_returns_table(ndx_series)
    monthly = ndx_series.resample("ME").last().pct_change().dropna()
    stats["positive_months_pct"] = round(float((monthly > 0).mean() * 100), 1)

    ndx_close = pd.read_csv(DATA / "sample_ndx_full.csv")
    episodes = sw_mod.detect_swings(ndx_close)
    note = (
        f"Rule: a top is stamped at the running peak once price has fallen 10% from it; a bottom at the running "
        f"trough once price has rebounded 10% from it. On NDX (1985 → 2026) this yields <b>{len(episodes)} episodes</b>; "
        f"median depth {sorted(e['depth_pct'] for e in episodes)[len(episodes) // 2]:.1f}%, median duration "
        f"{sorted(e['duration_days'] for e in episodes)[len(episodes) // 2]} trading days, median confirmation lag "
        f"{sorted(e['confirm_lag_days'] for e in episodes)[len(episodes) // 2]} trading days. "
        "The rule is mechanical and fully reproducible — the events CSV in /data is its output."
    )
    (DOCS / "index.html").write_text(pages.render_portrait(stats, ndx_close, episodes, note), encoding="utf-8")

    print("built:", ", ".join(sorted(p.name for p in DOCS.glob("*.html"))))


if __name__ == "__main__":
    import pandas as pd  # noqa: F401  (used transitively)

    import etf_monitor.panel as panel_mod  # noqa: E402

    build()
