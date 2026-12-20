#!/usr/bin/env python
"""Build all demo pages into docs/ (for GitHub Pages) from the bundled samples.

    python scripts/build_pages.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(SCRIPTS))

from etf_monitor import backtest as bt_mod
from etf_monitor import compare as cmp_mod
from etf_monitor import extremes as ex_mod
from etf_monitor import fetch as fetch_mod
from etf_monitor import metrics as metrics_mod
from etf_monitor import pages
from etf_monitor import swings as sw_mod

DATA = ROOT / "data"
DOCS = ROOT / "docs"




# ---------------- cause labels (chronological, E01..E79) ----------------
CAUSES = [
    "1986 rate & oil jitters", "Black Monday 1987", "Black Monday aftershock", "Post-crash drift",
    "1988 rate fears", "Oct-1989 mini-crash (UAL)", "1990 oil shock & recession", "1991 recovery wobble",
    "1992 soft patch", "1993 budget fight", "1994 Fed tightening", "1995 yen shock",
    "1995 rate-hike fear", "1996 growth scare", "1997 valuation scare", "Asian financial crisis",
    "Asian crisis aftershock", "Russia default / LTCM", "LTCM aftermath", "1999 rate-hike rotation",
    "1999 rate-hike rotation", "1999 rate-hike rotation", "1999 rate-hike rotation", "Jan-2000 rate fear",
    "Jan-2000 rate fear", "Dot-com peak crash", "Dot-com unwind leg", "Dot-com unwind leg",
    "Dot-com unwind leg", "Dot-com unwind leg", "Dot-com unwind leg", "Dot-com unwind leg",
    "Dot-com unwind leg", "Dot-com unwind leg", "Dot-com collapse 2001", "Dot-com bounce failure",
    "9/11 & recession", "Accounting scandals 2002", "Accounting scandals 2002", "Accounting scandals 2002",
    "Accounting scandals 2002", "Accounting scandals 2002", "Accounting scandals 2002", "Accounting scandals 2002",
    "2004 rate-hike lead-up", "2004 Fed hikes", "2005 soft patch", "2006 growth scare",
    "Subprime 2007", "GFC leg 1", "Lehman collapse", "GFC leg 3",
    "GFC leg 4", "GFC final leg", "GFC final leg", "Flash crash & Greece",
    "US downgrade 2011", "EU debt 2011", "2012 EU scare", "Fiscal-cliff 2012",
    "China devaluation 2015", "Oil crash 2015-16", "Volmageddon 2018", "Trade-war 2018",
    "2018 Fed & trade war", "Tariff May-2019", "COVID crash", "COVID crash leg 2",
    "Sep-2020 tech unwind", "Feb-2021 rate spike", "Fed pivot 2021-22", "Inflation crash leg 1",
    "Inflation crash leg 2", "2022 year-end washout", "Higher-for-longer 2023", "Yen-carry unwind 2024",
    "Tariff shock 2025", "Late-2025 AI wobble", "2026 summer drawdown",
]


def attach_causes(episodes):
    """Attach a historical cause label to each episode (chronological mapping)."""
    out = []
    for i, ep in enumerate(episodes):
        ep = dict(ep)
        ep["cause"] = CAUSES[i] if i < len(CAUSES) else "unlabeled episode"
        out.append(ep)
    return out


def intrayear_stats(close):
    """Per calendar year: max intrayear drawdown vs full-year return."""
    rows = []
    for year, seg in close.groupby(close.index.year):
        if len(seg) < 30:
            continue
        dd = (seg / seg.cummax() - 1).min() * 100
        ret = (seg.iloc[-1] / seg.iloc[0] - 1) * 100
        rows.append({"year": int(year), "intrayear_dd_pct": round(float(dd), 1),
                     "year_return_pct": round(float(ret), 1)})
    rets = [r["year_return_pct"] for r in rows]
    dds = [r["intrayear_dd_pct"] for r in rows]
    return {
        "rows": rows,
        "avg_intrayear_dd_pct": round(sum(dds) / len(dds), 1),
        "positive_years_pct": round(sum(1 for r in rets if r > 0) / len(rets) * 100, 1),
        "avg_year_return_pct": round(sum(rets) / len(rets), 1),
    }


def rolling_winrate(close):
    """Rolling holding windows: % of windows with a positive return."""
    out = []
    for years, days in [(1, 252), (3, 756), (5, 1260)]:
        rets = []
        for i in range(days, len(close)):
            r = (close.iloc[i] / close.iloc[i - days] - 1) * 100
            rets.append(r)
        if not rets:
            continue
        out.append({"window_years": years, "windows": len(rets),
                    "positive_pct": round(sum(1 for r in rets if r > 0) / len(rets) * 100, 1),
                    "avg_return_pct": round(sum(rets) / len(rets), 1),
                    "worst_return_pct": round(min(rets), 1)})
    return out


def build() -> None:
    # 1. single-ticker panel (QQQ, 2015+)
    qqq = fetch_mod.load_csv(DATA / "sample_qqq.csv")
    m = metrics_mod.compute(qqq)
    panel_mod.write_panel("QQQ", m, DOCS / "qqq.html")

    # 2. honest buy-and-hold report (QQQ)
    report = bt_mod.buy_and_hold(qqq)
    (DOCS / "qqq_report.html").write_text(pages.render_report("QQQ", report, rolling=rolling_winrate(qqq["close"])), encoding="utf-8")

    # 3. family comparison (QQQ vs NDX vs IXIC, 2015+)
    trio = {
        "QQQ": qqq,
        "NDX": fetch_mod.load_csv(DATA / "sample_ndx.csv"),
        "IXIC": fetch_mod.load_csv(DATA / "sample_ixic.csv"),
    }
    (DOCS / "compare.html").write_text(pages.render_compare(trio), encoding="utf-8")

    # 3b/3c: macro quadrant + AI value-chain now come from the production dashboards
    # via scripts/sync_allweather.py (frozen snapshot copies) — not generated here.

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
    episodes = attach_causes(episodes)
    note = (
        f"Rule: a top is stamped at the running peak once price has fallen 10% from it; a bottom at the running "
        f"trough once price has rebounded 10% from it. On NDX (1985 → 2026) this yields <b>{len(episodes)} episodes</b>; "
        f"median depth {sorted(e['depth_pct'] for e in episodes)[len(episodes) // 2]:.1f}%, median duration "
        f"{sorted(e['duration_days'] for e in episodes)[len(episodes) // 2]} trading days, median confirmation lag "
        f"{sorted(e['confirm_lag_days'] for e in episodes)[len(episodes) // 2]} trading days. "
        "The rule is mechanical and fully reproducible — the events CSV in /data is its output."
    )
    (DOCS / "index.html").write_text(pages.render_portrait(stats, ndx_close, episodes, note, intrayear=intrayear_stats(ixic_close)), encoding="utf-8")

    # 5. open API + AI-agent index (llms.txt) — every chart's data is machine-readable
    api = DOCS / "api"
    api.mkdir(exist_ok=True)
    import json as _json
    (api / "episodes.json").write_text(_json.dumps(
        {"source": "NDX 1985-2026, mechanical +/-10% swing rule (etf_monitor/swings.py)",
         "count": len(episodes), "episodes": episodes}, ensure_ascii=False, indent=1), encoding="utf-8")
    (api / "intrayear.json").write_text(_json.dumps(intrayear_stats(ixic_close), indent=1), encoding="utf-8")
    (api / "qqq_panel.json").write_text(_json.dumps(
        {k: v for k, v in m.items() if k != "frame"}, indent=1), encoding="utf-8")
    (api / "qqq_report.json").write_text(_json.dumps(
        {k: (str(v) if not isinstance(v, (int, float, str)) else v)
         for k, v in report.items() if k not in ("monthly_returns", "yearly_returns")}, indent=1), encoding="utf-8")
    (api / "rolling_winrate.json").write_text(_json.dumps(rolling_winrate(ixic_close), indent=1), encoding="utf-8")

    llms = "# etf-market-monitor\n\nAn educational, self-contained Nasdaq data pipeline: public daily bars -> descriptive\nstatistics -> self-contained dark HTML panels. Frozen snapshot with live-refresh\ncapability. All numbers describe the past; nothing here is investment advice.\n\n## Pages\n"
    llms += "- [index.html](https://kyk555.github.io/etf-market-monitor/): Nasdaq portrait 1971->2026 - log growth, underwater drawdown, monthly heatmap, 79-episode tops & bottoms library with historical cause labels, intrayear max-drop vs full-year return.\n"
    llms += "- [qqq.html](https://kyk555.github.io/etf-market-monitor/qqq.html): QQQ panel - price percentile (10y), MA20/60 trend position, 52-week drawdown, realized volatility.\n"
    llms += "- [qqq_report.html](https://kyk555.github.io/etf-market-monitor/qqq_report.html): honest buy-and-hold report format (CAGR, vol, Sharpe, max drawdown, calendar years, monthly heatmap, rolling win-rate).\n"
    llms += "- [compare.html](https://kyk555.github.io/etf-market-monitor/compare.html): QQQ vs NDX vs IXIC growth-of-100 and return correlations.\n"
    llms += "- [macro.html](https://kyk555.github.io/etf-market-monitor/macro.html): global macro quadrant - 9 economies on growth x price momentum axes (+9 country detail pages).\n"
    llms += "- [ai_chain.html](https://kyk555.github.io/etf-market-monitor/ai_chain.html): AI value-chain - cloud capex vs semiconductor revenue vs power producer revenue, 3-stage reconciliation (frozen dataset).\n"
    llms += "- [tops_bottoms.html](https://kyk555.github.io/etf-market-monitor/tops_bottoms.html): the 79-episode tops & bottoms visualization with hit-band methodology.\n\n## Open data (JSON)\n"
    llms += "- [api/episodes.json](https://kyk555.github.io/etf-market-monitor/api/episodes.json): all 79 episodes with dates, depth, duration, confirmation lag and historical cause.\n"
    llms += "- [api/intrayear.json](https://kyk555.github.io/etf-market-monitor/api/intrayear.json): per-year intrayear max drawdown vs full-year return (Nasdaq Composite, 1971+).\n"
    llms += "- [api/rolling_winrate.json](https://kyk555.github.io/etf-market-monitor/api/rolling_winrate.json): rolling 1y/3y/5y holding win-rates.\n"
    llms += "- [api/qqq_panel.json](https://kyk555.github.io/etf-market-monitor/api/qqq_panel.json): current QQQ descriptive metrics.\n"
    llms += "- [api/qqq_report.json](https://kyk555.github.io/etf-market-monitor/api/qqq_report.json): buy-and-hold report metrics.\n\n## Notes\n"
    llms += "- Tops & bottoms rule: +/-10% mechanical swing, fully reproducible via etf_monitor/swings.py.\n"
    llms += "- The repo implements no trading strategy and provides no investment advice.\n"
    (DOCS / "llms.txt").write_text(llms, encoding="utf-8")
    (DOCS / "llms-full.txt").write_text(llms, encoding="utf-8")

    # 6. zh mirrors of the four generated pages (language toggle counterparts)
    from zh_maps import ZH_MAPS
    for fname, pairs in ZH_MAPS.items():
        page = (DOCS / fname).read_text(encoding="utf-8")
        for zh_en_pair in pairs:
            page = page.replace(zh_en_pair[0], zh_en_pair[1])
        stem = fname.replace(".html", "")
        (DOCS / (stem + "_zh.html")).write_text(page, encoding="utf-8")
        print("zh mirror:", stem + "_zh.html")

    print("built:", ", ".join(sorted(p.name for p in DOCS.glob("*.html"))))


if __name__ == "__main__":
    import pandas as pd  # noqa: F401  (used transitively)

    import etf_monitor.panel as panel_mod  # noqa: E402

    build()
