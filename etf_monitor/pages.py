"""Full-page renderers — definitive version.

Pages: honest report (echarts heatmap + rolling win-rate), Nasdaq portrait
(log growth / underwater / monthly heatmap / episodes with markArea / intrayear
scatter — all interactive), family comparison. Every page carries JSON-LD and
ships with the bundled echarts.min.js (zero external assets).
"""

from __future__ import annotations

import html
import json as _json

import numpy as np
import pandas as pd

from etf_monitor.panel import _CSS, ACCENT, BG, CARD, LINE, MUTED, STRONG, TEXT, nav

ECHARTS_TAG = '<script src="echarts.min.js"></script>'


def _init(id_name: str, opt, height: int = 420) -> str:
    """Mount an ECharts instance on a sized div after window load."""
    return (
        f'<div id="{id_name}" class="echart" style="width:100%;height:{height}px"></div>'
        + f"<script>window.addEventListener('load',function(){{var el=document.getElementById('{id_name}');"
        + "var ch=echarts.init(el);ch.setOption(" + _json.dumps(opt)
        + ");window.addEventListener('resize',function(){ch.resize();});});</script>"
    )


def _jsonld(obj) -> str:
    return '<script type="application/ld+json">' + _json.dumps(obj, ensure_ascii=False) + "</script>"


def _yearly_table(yearly: pd.Series) -> str:
    rows = "".join(
        f'<tr><td>{getattr(y, "year", y)}</td>'
        f'<td style="color:{"#7ee787" if v >= 0 else "#e57373"}">{v * 100:+.1f}%</td></tr>'
        for y, v in yearly.items()
    )
    return f'<table class="mini"><tr><th>Year</th><th>Return</th></tr>{rows}</table>'


def _ech_heatmap(table: pd.DataFrame, height: int = 460, vmin: float = -12, vmax: float = 12, gid: str = "heatmap") -> str:
    """Year x month returns heatmap (interactive tooltip + color scale)."""
    months = list(range(1, 13))
    years = [int(y) for y in table.index]
    data = []
    for yi, year in enumerate(years):
        for mi, month in enumerate(months):
            v = table.loc[year].get(month, float("nan"))
            if v == v:
                data.append([mi, yi, round(float(v), 1)])
    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 56, "right": 70, "top": 10, "bottom": 30},
        "tooltip": {"backgroundColor": "#1d2026", "borderColor": "#2a2e35", "textStyle": {"color": "#d6d9de"}},
        "xAxis": {"type": "category", "data": [str(m) for m in months], "axisLabel": {"color": "#8b929c"}},
        "yAxis": {"type": "category", "data": [str(y) for y in years], "axisLabel": {"color": "#8b929c"}},
        "visualMap": {"min": vmin, "max": vmax, "calculable": True, "orient": "vertical",
                      "right": 8, "top": "center", "textStyle": {"color": "#8b929c"},
                      "inRange": {"color": ["#3d5a80", "#1d2026", "#fab219"]}},
        "series": [{"type": "heatmap", "data": data,
                    "label": {"show": len(data) < 800, "color": "#d6d9de", "fontSize": 10},
                    "itemStyle": {"borderColor": "#141a2b", "borderWidth": 1}}],
    }
    return _init(gid, opt, height)


def _ech_log_growth(close: pd.Series, gid: str = "loggrowth") -> str:
    s = close.dropna()
    dates = [str(i.date()) for i in s.index]
    values = [round(float(v), 2) for v in s.values]
    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 70, "right": 30, "top": 20, "bottom": 40},
        "tooltip": {"trigger": "axis", "backgroundColor": "#1d2026", "borderColor": "#2a2e35",
                    "textStyle": {"color": "#d6d9de"}},
        "xAxis": {"type": "category", "data": dates, "axisLabel": {"color": "#8b929c", "interval": 500}},
        "yAxis": {"type": "log", "min": 1, "axisLabel": {"color": "#8b929c"},
                  "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "series": [{"name": "Composite", "type": "line", "data": values,
                    "showSymbol": False, "lineStyle": {"width": 1.8, "color": LINE}}],
    }
    return _init(gid, opt, 360)


def _ech_underwater(dd: pd.Series, gid: str = "underwater") -> str:
    s = dd.dropna()
    dates = [str(i.date()) for i in s.index]
    values = [round(float(v) * 100, 2) for v in s.values]
    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 56, "right": 30, "top": 16, "bottom": 40},
        "tooltip": {"trigger": "axis", "backgroundColor": "#1d2026", "borderColor": "#2a2e35",
                    "textStyle": {"color": "#d6d9de"}},
        "xAxis": {"type": "category", "data": dates, "axisLabel": {"color": "#8b929c", "interval": 500}},
        "yAxis": {"type": "value", "max": 0, "axisLabel": {"color": "#8b929c", "formatter": "{value}%"},
                  "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "series": [{"name": "Drawdown", "type": "line", "data": values, "showSymbol": False,
                    "lineStyle": {"width": 1.2, "color": "#e57373"},
                    "areaStyle": {"color": "rgba(229,115,115,0.25)"}}],
    }
    return _init(gid, opt, 240)


def _ech_episodes(ndx: pd.DataFrame, episodes: list[dict], gid: str = "episodes") -> str:
    """NDX line with per-episode markArea shading by depth (dates = day precision)."""
    dates = [str(pd.Timestamp(d).date()) for d in ndx["date"]]
    values = [round(float(v), 2) for v in ndx["close"]]
    areas = []
    for ep in episodes:
        depth = abs(ep["depth_pct"])
        alpha = min(0.9, 0.3 + depth / 50 * 0.5)
        areas.append([
            {"xAxis": str(pd.Timestamp(ep["top_date"]).date()),
             "itemStyle": {"color": f"rgba(229,115,115,{alpha:.2f})"}},
            {"xAxis": str(pd.Timestamp(ep["bottom_date"]).date())},
        ])
    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 64, "right": 24, "top": 20, "bottom": 36},
        "tooltip": {"trigger": "axis", "backgroundColor": "#1d2026", "borderColor": "#2a2e35",
                    "textStyle": {"color": "#d6d9de"}},
        "xAxis": {"type": "category", "data": dates, "axisLabel": {"color": "#8b929c", "interval": 700},
                  "boundaryGap": False},
        "yAxis": {"type": "value", "scale": True, "axisLabel": {"color": "#8b929c"},
                  "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "series": [{"name": "NDX", "type": "line", "data": values, "showSymbol": False,
                    "lineStyle": {"width": 1.4, "color": LINE},
                    "markArea": {"silent": True, "data": areas}}],
    }
    return _init(gid, opt, 420)


def _ech_scatter_intrayear(rows: list, gid: str = "intrayear") -> str:
    """Scatter: x = full-year return %, y = intrayear max drawdown % (one dot per year)."""
    pts = [[r["year_return_pct"], r["intrayear_dd_pct"], r["year"]] for r in rows]
    avg_dd = round(sum(r[1] for r in pts) / max(1, len(pts)), 1)
    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 56, "right": 24, "top": 20, "bottom": 52},
        "tooltip": {"backgroundColor": "#1d2026", "borderColor": "#2a2e35", "textStyle": {"color": "#d6d9de"}},
        "xAxis": {"type": "value", "name": "full-year return %", "nameTextStyle": {"color": "#8b929c"},
                  "nameLocation": "middle", "nameGap": 30, "axisLabel": {"color": "#8b929c"},
                  "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "yAxis": {"type": "value", "name": "intrayear max drop %", "nameTextStyle": {"color": "#8b929c"},
                  "axisLabel": {"color": "#8b929c"}, "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "series": [{"type": "scatter", "data": pts, "symbolSize": 9,
                    "itemStyle": {"color": "#7ea6d9", "opacity": 0.75},
                    "markLine": {"silent": True, "symbol": "none",
                                 "data": [{"yAxis": avg_dd,
                                           "lineStyle": {"color": "#fab219", "type": "dashed"},
                                           "label": {"color": "#fab219", "formatter": "avg intrayear drop"}},
                                          {"xAxis": 0, "lineStyle": {"color": "#2a2e35"}}]}},
                   ],
    }
    return _init(gid, opt, 380)


def _ech_compare(growth: pd.DataFrame, colors: list[str], gid: str = "cmp") -> str:
    names = list(growth.columns)
    dates = [str(d.date()) for d in growth.index]
    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 56, "right": 24, "top": 40, "bottom": 52},
        "legend": {"top": 4, "textStyle": {"color": "#d6d9de"}, "data": names},
        "tooltip": {"trigger": "axis", "backgroundColor": "#1d2026", "borderColor": "#2a2e35",
                    "textStyle": {"color": "#d6d9de"}},
        "dataZoom": [{"type": "inside"}, {"type": "slider", "height": 16, "bottom": 8}],
        "xAxis": {"type": "category", "data": dates, "axisLabel": {"color": "#8b929c", "interval": 120}},
        "yAxis": {"type": "value", "scale": True, "axisLabel": {"color": "#8b929c"},
                  "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "color": colors,
        "series": [{"name": n, "type": "line", "data": [round(float(v), 2) for v in growth[n]],
                    "showSymbol": False, "lineStyle": {"width": 1.6}} for n in names],
    }
    return _init(gid, opt, 380)


def render_report(symbol: str, report: dict, rolling: list | None = None) -> str:
    """Honest buy-and-hold report — the deliverable FORMAT demo (no strategy logic)."""
    r = report

    def card(k, v, s=""):
        return f'<div class="card"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{s}</div></div>'

    cards = "".join(
        [
            card("Total return", f'<b>{r["total_return_pct"]:+.1f}%</b>', f'{r["start"]} → {r["end"]} ({r["years"]}y)'),
            card("CAGR", f'{r["cagr_pct"]:+.2f}%', "compound annual growth rate"),
            card("Ann. volatility", f'{r["ann_vol_pct"]:.1f}%', "realized, daily → annualized"),
            card("Sharpe (rf=0)", f'{r["sharpe"]:.2f}', "CAGR / ann. volatility"),
            card("Max drawdown", f'{r["max_dd_pct"]:.1f}%', f'worst day {r["max_dd_date"]}'),
            card("Best / worst year", f'{r["best_year_pct"]:+.1f}% / {r["worst_year_pct"]:+.1f}%',
                 f'positive months {r["positive_months_pct"]}%'),
        ]
    )
    rolling_cards = "".join(
        f'<div class="card"><div class="k">Rolling {r_["window_years"]}-year holding</div>'
        f'<div class="v">{r_["positive_pct"]}%<span style="color:{MUTED};font-size:14px"> positive</span></div>'
        f'<div class="s">{r_["windows"]} overlapping windows · avg {r_["avg_return_pct"]:+.1f}% · worst {r_["worst_return_pct"]:+.1f}%</div></div>'
        for r_ in (rolling or [])
    )
    ld = _jsonld({"@context": "https://schema.org", "@type": "Article",
                  "name": f"Honest buy-and-hold report format — {symbol}",
                  "description": "Report format demo for client-supplied strategies: total return, CAGR, volatility, Sharpe, max drawdown, calendar years, monthly heatmap, rolling win-rates. No strategy logic included.",
                  "url": "https://kyk555.github.io/etf-market-monitor/qqq_report.html",
                  "license": "https://creativecommons.org/licenses/by/4.0/"})
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">{ECHARTS_TAG}{ld}
<title>Honest report — {html.escape(symbol)} buy &amp; hold</title><style>{_CSS}
table.mini {{ border-collapse:collapse; font-size:12.5px; }}
table.mini th, table.mini td {{ padding:3px 12px; text-align:left; border-bottom:1px solid #2a2e35; }}
table.mini th {{ color:{MUTED}; font-weight:500; font-size:11.5px; }}
h2 {{ color:{STRONG}; font-size:16px; margin:28px 0 8px; }}
.two {{ display:flex; gap:24px; flex-wrap:wrap; align-items:flex-start; }}
.method {{ background:{CARD}; border:1px solid #2a2e35; border-left:3px solid {ACCENT}; border-radius:8px; padding:12px 16px; color:{MUTED}; font-size:12.5px; line-height:1.7; }}
</style></head>
<body><div class="wrap">
<div class="brand"><div class="b">ETF MARKET MONITOR</div>{nav("qqq_report.html")}<div class="t">honest report format · buy &amp; hold demo · no strategy logic</div></div>
<h1>Honest report — {html.escape(symbol)} buy &amp; hold</h1>
<div class="asof">One position, held for the entire sample. This page demonstrates the <b>report format</b> that client-supplied strategies are delivered in — it contains no strategy logic of its own.</div>
<div class="cards">{cards}</div>
{rolling_cards}
<h2>Calendar-year returns</h2>
<div class="two"><div>{_yearly_table(r["yearly_returns"])}</div>
<div><div class="method" style="max-width:420px">A client's own strategy would replace the fixed position with their rules; every statistic here is computed the same way and reported with the same negative space — worst years, deepest drawdowns, Sharpe, positive-month share.</div></div></div>
<h2>Monthly returns (%) — hover for values</h2>
{_ech_heatmap(r["monthly_returns"], 480, -12, 12, "heat-report")}
<div class="disc">Educational demonstration from public price data. Buy-and-hold is not a recommendation; past performance — real or backtested — does not predict future results. Nothing here is investment advice.</div>
</div></body></html>"""


def render_portrait(stats: dict, ndx: pd.DataFrame, episodes: list[dict], swings_note: str,
                    intrayear: dict | None = None) -> str:
    """The Nasdaq portrait — everything interactive, negative space included."""
    s = stats
    by = " / ".join(f"{y}: <b>{v:+.1f}%</b>" for y, v in s["best_years"])
    wy = " / ".join(f"{y}: <b>{v:+.1f}%</b>" for y, v in s["worst_years"])
    deep = sorted(episodes, key=lambda e: e["depth_pct"])[:10]
    deep_rows = "".join(
        f'<tr><td>{e["top_date"]}</td><td>{e["bottom_date"]}</td><td style="color:#e57373">{e["depth_pct"]:.1f}%</td>'
        f'<td>{e["duration_days"]}</td><td>{e["confirm_lag_days"]}</td>'
        f'<td style="color:{MUTED}">{e.get("cause", "")}</td></tr>'
        for e in deep
    )
    top_days = "".join(
        f'<tr><td>{idx.date()}</td><td style="color:{"#7ee787" if v >= 0 else "#e57373"}">{v:+.1f}%</td></tr>'
        for idx, v in s["extreme_days"]["pct"].items()
    )
    depths = [abs(e["depth_pct"]) for e in episodes]
    bins = [(0, 12.5), (12.5, 20), (20, 30), (30, 50), (50, 100)]
    labels = ["<12.5%", "12.5-20%", "20-30%", "30-50%", ">50%"]
    max_cnt = max(sum(1 for d in depths if a <= d < b) for a, b in bins)
    bars = "".join(
        f'<div class="hrow"><span class="hl">{lab}</span><div class="hbar" style="width:{cnt / max_cnt * 220:.0f}px"></div>'
        f'<span class="hv">{cnt}</span></div>'
        for (a, b), lab, cnt in [(ab, lab, sum(1 for d in depths if ab[0] <= d < ab[1])) for ab, lab in zip(bins, labels)]
    )
    iy = intrayear or {"avg_intrayear_dd_pct": 0, "positive_years_pct": 0, "avg_year_return_pct": 0, "rows": []}
    ld = _jsonld({"@context": "https://schema.org", "@type": "Dataset",
                  "name": "Nasdaq portrait 1971-2026 — growth, drawdowns, 79 tops & bottoms episodes",
                  "description": "Educational descriptive statistics of the Nasdaq Composite and NDX: log growth, underwater drawdown, monthly return heatmap, mechanical tops & bottoms episode library with historical causes, intrayear max drop vs full-year return.",
                  "url": "https://kyk555.github.io/etf-market-monitor/",
                  "license": "https://creativecommons.org/licenses/by/4.0/",
                  "creator": {"@type": "Person", "name": "kyk555"}})
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">{ECHARTS_TAG}{ld}
<title>Nasdaq portrait — 1971 → today</title><style>{_CSS}
table.evt {{ border-collapse:collapse; font-size:12.5px; }}
table.evt th, table.evt td {{ padding:4px 10px; text-align:left; border-bottom:1px solid #2a2e35; font-variant-numeric:tabular-nums; }}
table.evt th {{ color:{MUTED}; font-weight:500; font-size:11.5px; }}
.hrow {{ display:flex; align-items:center; margin:5px 0; }}
.hl {{ color:{MUTED}; width:80px; font-size:12px; }}
.hbar {{ background:{ACCENT}; height:14px; border-radius:3px; }}
.hv {{ color:{MUTED}; font-size:12px; margin-left:8px; }}
h2 {{ color:{STRONG}; font-size:16px; margin:30px 0 8px; }}
.method {{ background:{CARD}; border:1px solid #2a2e35; border-left:3px solid {ACCENT}; border-radius:8px; padding:12px 16px; color:{MUTED}; font-size:12.5px; line-height:1.7; }}
</style></head>
<body><div class="wrap">
<div class="brand"><div class="b">ETF MARKET MONITOR</div>{nav("index.html")}<div class="t">nasdaq portrait · public data · educational</div></div>
<h1>Nasdaq portrait, 1971 → today</h1>
<div class="asof">{s["growth_multiple"]:,.0f}× over {s["years_span"]} years · every number below is a description of the past</div>
<div class="cards">
<div class="card"><div class="k">CAGR since {s["start"]}</div><div class="v"><b>{s["cagr_pct"]:+.2f}%</b></div><div class="s">over {s["years_span"]} years</div></div>
<div class="card"><div class="k">Max drawdown</div><div class="v" style="color:#e57373">{s["max_drawdown_pct"]:.1f}%</div><div class="s">{s["max_drawdown_date"]} · recovery {s["recovery_years"] if s["recovery_years"] else "not yet"}y</div></div>
<div class="card"><div class="k">Best years</div><div class="v" style="font-size:15px;line-height:1.5">{by}</div></div>
<div class="card"><div class="k">Worst years</div><div class="v" style="font-size:15px;line-height:1.5;color:#e57373">{wy}</div></div>
<div class="card"><div class="k">Positive months</div><div class="v">{s["positive_months_pct"]}%</div><div class="s">NDX, since 1985 · heatmap below</div></div>
</div>
<h2>Growth of the index (log scale) — hover any point</h2>
<div class="chart">{_ech_log_growth(s["growth_series"])}</div>
<h2>Drawdown underwater — full history</h2>
<div class="chart">{_ech_underwater(s["dd_series"])}</div>
<h2>Monthly returns heatmap — NDX % (since 1985)</h2>
{_ech_heatmap(s["monthly_table"], 560, -12, 12, "heat-portrait")}
<h2>Tops &amp; bottoms — {len(episodes)} mechanical episodes</h2>
<div class="method">{swings_note}</div>
<div class="chart" style="margin-top:14px"><h2 style="margin-top:0">NDX with decline spans shaded by depth (hover the line)</h2>{_ech_episodes(ndx, episodes)}</div>
<div class="three" style="margin-top:18px">
<div><h2 style="margin-top:0">Episode depth distribution</h2>{bars}</div>
<div><h2 style="margin-top:0">10 deepest episodes</h2><table class="evt"><tr><th>Top</th><th>Bottom</th><th>Depth</th><th>Days</th><th>Confirm lag</th><th>Cause</th></tr>{deep_rows}</table></div>
<div><h2 style="margin-top:0">10 largest single-day moves</h2><table class="evt"><tr><th>Date</th><th>IXIC daily %</th></tr>{top_days}</table>
<div class="method" style="margin-top:12px">Full episode list: <b>data/ndx_tops_bottoms_1985_2026.csv</b> — reproducible with <b>etf_monitor/swings.py</b> (±10% rule). Machine-readable: <b>api/episodes.json</b>.</div></div>
</div>
<h2>Inside every year — the drop you always get vs the year you usually keep</h2>
<div class="cards">
<div class="card"><div class="k">Average intrayear max drop</div><div class="v" style="color:#e57373">{iy["avg_intrayear_dd_pct"]:.1f}%</div><div class="s">Nasdaq Composite, every year since 1971</div></div>
<div class="card"><div class="k">Years ending positive</div><div class="v">{iy["positive_years_pct"]}%</div><div class="s">average year still returns {iy["avg_year_return_pct"]:+.1f}%</div></div>
</div>
<div class="chart">{_ech_scatter_intrayear(iy["rows"])}</div>
<div class="method">Each dot is one calendar year: how deep it fell inside the year (vertical) versus how the year finished (horizontal). The dashed line is the average intrayear drop — the drop always comes; the positive finish is what usually survives it.</div>
<h2>When these numbers mislead</h2>
<div class="method">Every episode above was stamped <b>after</b> the fact: a top only exists once price has already fallen 10%, and the median confirmation lag is 9 trading days. Reading the table as "buy after bottoms" is exactly the trap — the map is drawn in hindsight. The single-day extremes include both crashes and rebounds; on any given day the distribution is unknowable. Nothing here is a signal.</div>
<div class="disc">Educational tool built from public price data (Nasdaq Composite from 1971, NDX from 1985). It describes the past and implements no trading strategy. Not investment advice.</div>
</div></body></html>"""


def render_compare(name_to_df: dict[str, pd.DataFrame]) -> str:
    """Family comparison — interactive growth-of-100 + correlation table."""
    from etf_monitor import compare as cmp_mod

    wide = cmp_mod.align_closes(name_to_df)
    corr = cmp_mod.correlation_matrix(wide, window_days=756)
    growth = cmp_mod.growth_of_100(wide)

    colors = ["#7ea6d9", "#fab219", "#7ee787", "#c792ea"]
    header = "<tr><th></th>" + "".join(f"<th>{c}</th>" for c in corr.columns) + "</tr>"
    body = ""
    for rname in corr.index:
        cells = ""
        for cname in corr.columns:
            v = corr.loc[rname, cname]
            a = (v + 1) / 2 * 0.75 + 0.05
            cells += f'<td style="background:rgba(250,178,25,{a:.2f});color:{"#101216" if a > 0.45 else TEXT}">{v:.2f}</td>'
        body += f'<tr><th style="color:{MUTED}">{rname}</th>{cells}</tr>'
    ld = _jsonld({"@context": "https://schema.org", "@type": "Article",
                  "name": "Growth of 100 — QQQ vs NDX vs IXIC (2015→)",
                  "description": "Descriptive comparison of the Nasdaq-100 ETF and the two indexes it derives from: rebased growth and daily-return correlations.",
                  "url": "https://kyk555.github.io/etf-market-monitor/compare.html",
                  "license": "https://creativecommons.org/licenses/by/4.0/"})
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">{ECHARTS_TAG}{ld}
<title>Growth of 100 — Nasdaq family</title><style>{_CSS}
table.corr {{ border-collapse:collapse; font-size:13px; }}
table.corr th, table.corr td {{ padding:6px 14px; text-align:center; border-radius:4px; font-variant-numeric:tabular-nums; }}
table.corr th {{ color:{MUTED}; font-weight:500; }}
h2 {{ color:{STRONG}; font-size:16px; margin:28px 0 8px; }}
</style></head>
<body><div class="wrap">
<div class="brand"><div class="b">ETF MARKET MONITOR</div>{nav("compare.html")}<div class="t">nasdaq family · descriptive comparison</div></div>
<h1>Growth of 100 — QQQ, NDX, IXIC (2015 →)</h1>
<div class="asof">the ETF and the two indexes it derives from · rebased to 100 at the first common date · interactive zoom</div>
<div class="chart">{_ech_compare(growth, colors)}</div>
<h2>Correlation of daily returns (last ~3 years)</h2>
<table class="corr">{header}{body}</table>
<div class="disc">Descriptive only — the ETF tracks its index; differences come from fees, sampling and methodology. Not investment advice.</div>
</div></body></html>"""
