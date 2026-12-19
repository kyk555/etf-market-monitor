"""Full-page renderers: honest report, Nasdaq portrait, family comparison.

Reuses the base palette from panel.py; every page stays self-contained
(inline SVG + inline CSS, zero external assets).
"""

from __future__ import annotations

import html

import numpy as np
import pandas as pd

from etf_monitor.panel import _CSS, ACCENT, BG, CARD, LINE, MUTED, STRONG, TEXT


def _heatmap(table: pd.DataFrame) -> str:
    """Year x month returns heatmap as an HTML table."""

    def cell(v):
        if v != v:
            return '<td style="color:#3a4048">·</td>'
        alpha = min(1.0, abs(v) / 12.0) * 0.75 + 0.08
        color = f"rgba(250,178,25,{alpha:.2f})" if v >= 0 else f"rgba(126,166,217,{alpha:.2f})"
        tcolor = "#101216" if alpha > 0.45 else TEXT
        return f'<td style="background:{color};color:{tcolor}">{v:+.1f}</td>'

    header = '<tr><th></th>' + "".join(f"<th>{m}</th>" for m in range(1, 13)) + "<th>Year</th></tr>"
    rows = []
    for year, row in table.iterrows():
        cells = "".join(cell(row.get(m, float("nan"))) for m in range(1, 13))
        ysum = row.sum() if row.notna().any() else float("nan")
        rows.append(f'<tr><th>{year}</th>{cells}<td style="color:{MUTED}">{ysum:+.1f}</td></tr>')
    return f'<table class="heat">{header}{"".join(rows)}</table>'


def _yearly_table(yearly: pd.Series) -> str:
    rows = "".join(
        f'<tr><td>{getattr(y, "year", y)}</td>'
        f'<td style="color:{"#7ee787" if v >= 0 else "#e57373"}">{v * 100:+.1f}%</td></tr>'
        for y, v in yearly.items()
    )
    return f'<table class="mini"><tr><th>Year</th><th>Return</th></tr>{rows}</table>'


def render_report(symbol: str, report: dict) -> str:
    """Honest buy-and-hold report — the deliverable FORMAT demo.

    The position is fixed buy-and-hold; no timing rules are included by design.
    """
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
            card(
                "Best / worst year",
                f'{r["best_year_pct"]:+.1f}% / {r["worst_year_pct"]:+.1f}%',
                f'positive months {r["positive_months_pct"]}%',
            ),
        ]
    )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Honest report — {html.escape(symbol)} buy &amp; hold</title><style>{_CSS}
table.heat {{ border-collapse:collapse; font-size:11px; margin-top:10px; }}
table.heat th, table.heat td {{ padding:3px 6px; text-align:center; border-radius:3px; font-variant-numeric:tabular-nums; }}
table.heat th {{ color:{MUTED}; font-weight:500; }}
table.mini {{ border-collapse:collapse; font-size:12.5px; }}
table.mini th, table.mini td {{ padding:3px 12px; text-align:left; border-bottom:1px solid #2a2e35; }}
table.mini th {{ color:{MUTED}; font-weight:500; font-size:11.5px; }}
.two {{ display:flex; gap:24px; flex-wrap:wrap; }}
h2 {{ color:{STRONG}; font-size:16px; margin:28px 0 8px; }}
.method {{ background:{CARD}; border:1px solid #2a2e35; border-left:3px solid {ACCENT}; border-radius:8px; padding:12px 16px; color:{MUTED}; font-size:12.5px; line-height:1.7; }}
</style></head>
<body><div class="wrap">
<div class="brand"><div class="b">ETF MARKET MONITOR</div><div class="t">honest report format · buy &amp; hold demo · no strategy logic</div></div>
<h1>Honest report — {html.escape(symbol)} buy &amp; hold</h1>
<div class="asof">One position, held for the entire sample. This page demonstrates the <b>report format</b> that client-supplied strategies are delivered in — it contains no strategy logic of its own.</div>
<div class="cards">{cards}</div>
<h2>Calendar-year returns</h2>
<div class="two"><div>{_yearly_table(r["yearly_returns"])}</div>
<div><div class="method" style="max-width:420px">A client's own strategy would replace the fixed position with their rules; every statistic here is computed the same way and reported with the same negative space — worst years, deepest drawdowns, Sharpe, positive-month share.</div></div></div>
<h2>Monthly returns (%)</h2>
{_heatmap(r["monthly_returns"])}
<div class="disc">Educational demonstration from public price data. Buy-and-hold is not a recommendation; past performance — real or backtested — does not predict future results. Nothing here is investment advice.</div>
</div></body></html>"""


def _svg_log_growth(close: pd.Series, color: str = LINE) -> str:
    """Long-run growth on a log axis (decimated for path size)."""
    s = close.dropna()
    values = s.values[::5]
    w, h = 1100, 340
    lo, hi = float(np.log10(values.min())) - 0.02, float(np.log10(values.max())) + 0.02
    pts = []
    for i, v in enumerate(values):
        x = i / (len(values) - 1) * (w - 20) + 10
        y = h - 30 - (np.log10(v) - lo) / (hi - lo) * (h - 50)
        pts.append(f"{x:.1f},{y:.1f}")
    decades = [10**k for k in range(int(np.floor(lo)), int(np.ceil(hi)) + 1)]
    grid = "".join(
        f'<line x1="10" y1="{h - 30 - (np.log10(dv) - lo) / (hi - lo) * (h - 50):.1f}" x2="{w - 10}" '
        f'y2="{h - 30 - (np.log10(dv) - lo) / (hi - lo) * (h - 50):.1f}" stroke="#2a2e35" stroke-width="1"/>'
        f'<text x="{w - 10}" y="{h - 26 - (np.log10(dv) - lo) / (hi - lo) * (h - 50):.1f}" fill="{MUTED}" '
        f'font-size="11" text-anchor="end">{dv:,.0f}</text>'
        for dv in decades
    )
    d0, d1 = str(s.index[0].date()), str(s.index[-1].date())
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}" role="img" aria-label="log growth chart">{grid}'
        f'<polyline fill="none" stroke="{color}" stroke-width="2" points="{" ".join(pts)}"/>'
        f'<text x="10" y="{h - 8}" fill="{MUTED}" font-size="11">{d0}</text>'
        f'<text x="{w - 10}" y="{h - 8}" fill="{MUTED}" font-size="11" text-anchor="end">{d1} (log scale)</text></svg>'
    )


def _svg_underwater(dd: pd.Series) -> str:
    """Drawdown underwater chart (area below zero)."""
    values = dd.values[::5]
    w, h = 1100, 200
    lo = min(values) * 1.05
    pts = [
        f"{i / (len(values) - 1) * (w - 20) + 10:.1f},{min(h - 10, 10 + (v / lo) * (h - 20)):.1f}"
        for i, v in enumerate(values)
    ]
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}" role="img" aria-label="drawdown underwater chart">'
        f'<polygon fill="rgba(229,115,115,0.25)" stroke="#e57373" stroke-width="1.5" '
        f'points="10,10 {" ".join(pts)} {w - 10},10"/>'
        f'<line x1="10" y1="10" x2="{w - 10}" y2="10" stroke="{MUTED}" stroke-width="1" stroke-dasharray="4 3"/>'
        f'<text x="{w - 10}" y="26" fill="{MUTED}" font-size="11" text-anchor="end">0</text></svg>'
    )


def _svg_episodes(ndx: pd.DataFrame, episodes: list[dict]) -> str:
    """NDX close with shaded top-to-bottom spans colored by depth."""
    closes = ndx["close"].astype(float).tolist()
    dates = pd.to_datetime(ndx["date"])
    w, h = 1100, 320
    lo, hi = min(closes) * 0.95, max(closes) * 1.02
    t0, t1 = dates.iloc[0], dates.iloc[-1]

    def xy(date, price):
        x = (pd.Timestamp(date) - t0) / (t1 - t0) * (w - 20) + 10
        y = h - 30 - (price - lo) / (hi - lo) * (h - 50)
        return x, y

    rects = []
    for ep in episodes:
        x0, _ = xy(ep["top_date"], ep["top_price"])
        x1, _ = xy(ep["bottom_date"], ep["bottom_price"])
        depth = abs(ep["depth_pct"])
        alpha = min(0.85, 0.12 + depth / 50 * 0.55)
        rects.append(
            f'<rect x="{x0:.1f}" y="10" width="{max(1.5, x1 - x0):.1f}" height="{h - 40}" '
            f'fill="rgba(229,115,115,{alpha:.2f})"/>'
        )
    pts = " ".join(f"{xy(d, p)[0]:.1f},{xy(d, p)[1]:.1f}" for d, p in zip(dates, closes))
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}" role="img" aria-label="NDX with drawdown episodes">'
        f'{"".join(rects)}<polyline fill="none" stroke="{LINE}" stroke-width="1.6" points="{pts}"/>'
        f'<text x="10" y="{h - 8}" fill="{MUTED}" font-size="11">{t0.date()}</text>'
        f'<text x="{w - 10}" y="{h - 8}" fill="{MUTED}" font-size="11" text-anchor="end">{t1.date()}</text></svg>'
    )


def render_portrait(stats: dict, ndx: pd.DataFrame, episodes: list[dict], swings_note: str) -> str:
    """The Nasdaq portrait — long-run growth, extremes, monthly heatmap, tops & bottoms."""
    s = stats
    by = " / ".join(f"{y}: <b>{v:+.1f}%</b>" for y, v in s["best_years"])
    wy = " / ".join(f"{y}: <b>{v:+.1f}%</b>" for y, v in s["worst_years"])
    deep = sorted(episodes, key=lambda e: e["depth_pct"])[:10]
    deep_rows = "".join(
        f'<tr><td>{e["top_date"]}</td><td>{e["bottom_date"]}</td><td style="color:#e57373">{e["depth_pct"]:.1f}%</td>'
        f'<td>{e["duration_days"]}</td><td>{e["confirm_lag_days"]}</td></tr>'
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
    bars = []
    for (a, b), lab in zip(bins, labels):
        cnt = sum(1 for d in depths if a <= d < b)
        wpx = cnt / max_cnt * 220
        bars.append(
            f'<div class="hrow"><span class="hl">{lab}</span><div class="hbar" style="width:{wpx:.0f}px"></div>'
            f'<span class="hv">{cnt}</span></div>'
        )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Nasdaq portrait — 1971 → today</title><style>{_CSS}
table.evt {{ border-collapse:collapse; font-size:12.5px; }}
table.evt th, table.evt td {{ padding:4px 10px; text-align:left; border-bottom:1px solid #2a2e35; font-variant-numeric:tabular-nums; }}
table.evt th {{ color:{MUTED}; font-weight:500; font-size:11.5px; }}
table.heat {{ border-collapse:collapse; font-size:11px; margin-top:10px; }}
table.heat th, table.heat td {{ padding:3px 6px; text-align:center; border-radius:3px; font-variant-numeric:tabular-nums; }}
table.heat th {{ color:{MUTED}; font-weight:500; }}
.hrow {{ display:flex; align-items:center; margin:5px 0; }}
.hl {{ color:{MUTED}; width:80px; font-size:12px; }}
.hbar {{ background:{ACCENT}; height:14px; border-radius:3px; }}
.hv {{ color:{MUTED}; font-size:12px; margin-left:8px; }}
h2 {{ color:{STRONG}; font-size:16px; margin:30px 0 8px; }}
.method {{ background:{CARD}; border:1px solid #2a2e35; border-left:3px solid {ACCENT}; border-radius:8px; padding:12px 16px; color:{MUTED}; font-size:12.5px; line-height:1.7; }}
.three {{ display:flex; gap:24px; flex-wrap:wrap; }}
</style></head>
<body><div class="wrap">
<div class="brand"><div class="b">ETF MARKET MONITOR</div><div class="t">nasdaq portrait · public data · educational</div></div>
<h1>Nasdaq portrait, 1971 → today</h1>
<div class="asof">{s["growth_multiple"]:,.0f}× over {s["years_span"]} years · every number below is a description of the past</div>
<div class="cards">
<div class="card"><div class="k">CAGR since {s["start"]}</div><div class="v"><b>{s["cagr_pct"]:+.2f}%</b></div><div class="s">over {s["years_span"]} years</div></div>
<div class="card"><div class="k">Max drawdown</div><div class="v" style="color:#e57373">{s["max_drawdown_pct"]:.1f}%</div><div class="s">{s["max_drawdown_date"]} · recovery {s["recovery_years"] if s["recovery_years"] else "not yet"}y</div></div>
<div class="card"><div class="k">Best years</div><div class="v" style="font-size:15px;line-height:1.5">{by}</div></div>
<div class="card"><div class="k">Worst years</div><div class="v" style="font-size:15px;line-height:1.5;color:#e57373">{wy}</div></div>
<div class="card"><div class="k">Positive months</div><div class="v">{s["positive_months_pct"]}%</div><div class="s">NDX, since 1985 · heatmap below</div></div>
</div>
<h2>Growth of the index (log scale)</h2>
<div class="chart">{_svg_log_growth(s["growth_series"])}</div>
<h2>Drawdown underwater — full history</h2>
<div class="chart">{_svg_underwater(s["dd_series"])}</div>
<h2>Monthly returns heatmap — NDX % (since 1985)</h2>
{_heatmap(s["monthly_table"])}
<h2>Tops &amp; bottoms — {len(episodes)} mechanical episodes</h2>
<div class="method">{swings_note}</div>
<div class="chart" style="margin-top:14px"><h2 style="margin-top:0">NDX with decline spans shaded by depth</h2>{_svg_episodes(ndx, episodes)}</div>
<div class="three" style="margin-top:18px">
<div><h2 style="margin-top:0">Episode depth distribution</h2>{"".join(bars)}</div>
<div><h2 style="margin-top:0">10 deepest episodes</h2><table class="evt"><tr><th>Top</th><th>Bottom</th><th>Depth</th><th>Days</th><th>Confirm lag</th></tr>{deep_rows}</table></div>
<div><h2 style="margin-top:0">10 largest single-day moves</h2><table class="evt"><tr><th>Date</th><th>IXIC daily %</th></tr>{top_days}</table>
<div class="method" style="margin-top:12px">Full episode list: <b>data/ndx_tops_bottoms_1985_2026.csv</b> — reproducible with <b>etf_monitor/swings.py</b> (±10% rule).</div></div>
</div>
<h2>When these numbers mislead</h2>
<div class="method">Every episode above was stamped <b>after</b> the fact: a top only exists once price has already fallen 10%, and the median confirmation lag is 9 trading days. Reading the table as "buy after bottoms" is exactly the trap — the map is drawn in hindsight. The single-day extremes include both crashes and rebounds; on any given day the distribution is unknowable. Nothing here is a signal.</div>
<div class="disc">Educational tool built from public price data (Nasdaq Composite from 1971, NDX from 1985). It describes the past and implements no trading strategy. Not investment advice.</div>
</div></body></html>"""


def render_compare(name_to_df: dict[str, pd.DataFrame]) -> str:
    """Small multi-series page: growth of 100 + correlation of daily returns."""
    from etf_monitor import compare as cmp_mod

    wide = cmp_mod.align_closes(name_to_df)
    corr = cmp_mod.correlation_matrix(wide, window_days=756)
    growth = cmp_mod.growth_of_100(wide)

    colors = ["#7ea6d9", "#fab219", "#7ee787", "#c792ea"]
    w, h = 1100, 320
    hi = float(growth.max().max()) * 1.05
    lines = []
    for i, name in enumerate(growth.columns):
        vals = growth[name].values[::5]
        pts = " ".join(
            f"{j / (len(vals) - 1) * (w - 20) + 10:.1f},{h - 30 - min(v, hi) / hi * (h - 50):.1f}"
            for j, v in enumerate(vals)
        )
        lines.append(f'<polyline fill="none" stroke="{colors[i % len(colors)]}" stroke-width="1.8" points="{pts}"/>')
    legend = "".join(
        f'<span style="color:{colors[i % len(colors)]}">■</span> <span style="color:{TEXT};margin-right:14px">{n}</span>'
        for i, n in enumerate(growth.columns)
    )
    header = "<tr><th></th>" + "".join(f"<th>{c}</th>" for c in corr.columns) + "</tr>"
    body = ""
    for rname in corr.index:
        cells = ""
        for cname in corr.columns:
            v = corr.loc[rname, cname]
            a = (v + 1) / 2 * 0.75 + 0.05
            cells += f'<td style="background:rgba(250,178,25,{a:.2f});color:{"#101216" if a > 0.45 else TEXT}">{v:.2f}</td>'
        body += f'<tr><th style="color:{MUTED}">{rname}</th>{cells}</tr>'
    d0, d1 = str(growth.index[0].date()), str(growth.index[-1].date())
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Growth of 100 — Nasdaq family</title><style>{_CSS}
table.corr {{ border-collapse:collapse; font-size:13px; }}
table.corr th, table.corr td {{ padding:6px 14px; text-align:center; border-radius:4px; font-variant-numeric:tabular-nums; }}
table.corr th {{ color:{MUTED}; font-weight:500; }}
h2 {{ color:{STRONG}; font-size:16px; margin:28px 0 8px; }}
</style></head>
<body><div class="wrap">
<div class="brand"><div class="b">ETF MARKET MONITOR</div><div class="t">nasdaq family · descriptive comparison</div></div>
<h1>Growth of 100 — QQQ, NDX, IXIC (2015 →)</h1>
<div class="asof">the ETF and the two indexes it derives from · rebased to 100 at the first common date</div>
<div class="chart"><svg viewBox="0 0 {w} {h}" width="100%" height="{h}">{"".join(lines)}
<text x="10" y="{h - 8}" fill="{MUTED}" font-size="11">{d0}</text>
<text x="{w - 10}" y="{h - 8}" fill="{MUTED}" font-size="11" text-anchor="end">{d1}</text></svg>
<div class="legend">{legend}</div></div>
<h2>Correlation of daily returns (last ~3 years)</h2>
<table class="corr">{header}{body}</table>
<div class="disc">Descriptive only — the ETF tracks its index; differences come from fees, sampling and methodology. Not investment advice.</div>
</div></body></html>"""
