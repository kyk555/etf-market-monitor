"""Render a self-contained dark-theme HTML panel.

Zero external assets: the price chart is inline SVG, styles are inline CSS.
Palette follows a fixed dark scheme so every run looks identical.
"""

from __future__ import annotations

import html
from pathlib import Path

BG, CARD, TEXT, MUTED, STRONG, ACCENT = "#16181c", "#1d2026", "#d6d9de", "#8b929c", "#eef0f3", "#fab219"
LINE = "#7ea6d9"

NAV_LINKS = [
    ("index.html", "Nasdaq portrait"),
    ("qqq.html", "QQQ panel"),
    ("qqq_report.html", "Honest report"),
    ("compare.html", "Comparison"),
    ("macro.html", "Macro quadrant"),
    ("ai_chain.html", "AI chain"),
    ("tops_bottoms.html", "Swings library"),
]


def nav(current_key: str) -> str:
    """Site navigation for the brandbar; current page highlighted."""
    items = []
    for key, label in NAV_LINKS:
        if key == current_key:
            items.append(f'<a href="{key}" style="color:{ACCENT};font-weight:700;text-decoration:none">{label}</a>')
        else:
            items.append(f'<a href="{key}" style="color:{MUTED};text-decoration:none">{label}</a>')
    return f'<nav style="display:flex;gap:18px;font-size:12.5px;align-items:center;flex-wrap:wrap">{"".join(items)}</nav>'

_CSS = f"""
body {{ margin:0; background:{BG}; color:{TEXT}; font-family:'Segoe UI',system-ui,sans-serif; }}
.wrap {{ max-width:1180px; margin:0 auto; padding:28px 36px 40px; }}
.brand {{ display:flex; justify-content:space-between; border-bottom:1px solid #2a2e35; padding-bottom:14px; }}
.brand .b {{ color:{ACCENT}; font-weight:700; letter-spacing:2px; }}
.brand .t {{ color:{MUTED}; font-size:12px; }}
h1 {{ color:{STRONG}; font-size:30px; margin:26px 0 4px; }}
.asof {{ color:{MUTED}; font-size:13px; margin-bottom:22px; }}
.cards {{ display:flex; gap:14px; flex-wrap:wrap; margin-bottom:24px; }}
.card {{ background:{CARD}; border:1px solid #2a2e35; border-radius:10px; padding:14px 18px; min-width:150px; }}
.card .k {{ color:{MUTED}; font-size:12px; margin-bottom:6px; }}
.card .v {{ color:{STRONG}; font-size:22px; font-variant-numeric:tabular-nums; }}
.card .s {{ color:{MUTED}; font-size:11.5px; margin-top:4px; }}
.card .v b {{ color:{ACCENT}; }}
.chart {{ background:{CARD}; border:1px solid #2a2e35; border-radius:12px; padding:18px; }}
.chart h2 {{ color:{STRONG}; font-size:15px; margin:0 0 10px; }}
.legend {{ color:{MUTED}; font-size:11.5px; margin-top:8px; }}
.disc {{ color:{MUTED}; font-size:12px; margin-top:26px; line-height:1.7; }}
.bar-wrap {{ background:#101216; border-radius:6px; height:14px; position:relative; margin-top:6px; }}
.bar-mark {{ position:absolute; top:-3px; width:3px; height:20px; background:{ACCENT}; border-radius:2px; }}
"""


def _svg_price(frame, days: int = 500) -> str:
    """Inline SVG line chart of the last `days` closes with MA20/MA60 overlays."""
    tail = frame.tail(days)
    closes = tail["close"].astype(float).tolist()
    ma20 = tail["ma20"].tolist()
    ma60 = tail["ma60"].tolist()
    w, h = 1100, 320
    lo, hi = min(closes) * 0.98, max(closes) * 1.02

    def pts(values):
        out = []
        for i, v in enumerate(values):
            if v is None or (isinstance(v, float) and v != v):
                continue
            x = i / (len(values) - 1) * (w - 20) + 10
            y = h - 30 - (v - lo) / (hi - lo) * (h - 50)
            out.append(f"{x:.1f},{y:.1f}")
        return " ".join(out)

    def poly(points, color, dash="", width=1.6):
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        return f'<polyline fill="none" stroke="{color}" stroke-width="{width}"{dash_attr} points="{points}"/>'

    dates = tail["date"].tolist()
    label_start, label_end = html.escape(str(dates[0])), html.escape(str(dates[-1]))
    svg = (
        f'<svg viewBox="0 0 {w} {h}" width="100%" height="{h}" role="img" aria-label="price chart">'
        f'<text x="10" y="18" fill="{MUTED}" font-size="11">{label_start}</text>'
        f'<text x="{w - 10}" y="18" fill="{MUTED}" font-size="11" text-anchor="end">{label_end}</text>'
        + poly(pts(closes), LINE, width=2)
        + poly(pts(ma20), ACCENT, dash="4 3")
        + poly(pts(ma60), "#8b929c", dash="4 3")
        + "</svg>"
    )
    return svg




def _echarts_price(frame, symbol: str) -> str:
    """Interactive ECharts price chart (close + MA20 + MA60, zoom + tooltip)."""
    import json as _json
    tail = frame.tail(750)
    dates = [str(d) for d in tail["date"]]
    closes = [round(float(v), 2) for v in tail["close"]]
    ma20 = [round(float(v), 2) if v == v else None for v in tail["ma20"]]
    ma60 = [round(float(v), 2) if v == v else None for v in tail["ma60"]]
    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 64, "right": 24, "top": 36, "bottom": 56},
        "legend": {"top": 4, "textStyle": {"color": "#d6d9de"}},
        "tooltip": {"trigger": "axis", "backgroundColor": "#1d2026", "borderColor": "#2a2e35",
                    "textStyle": {"color": "#d6d9de"}},
        "dataZoom": [{"type": "inside", "start": 0, "end": 100}, {"type": "slider", "height": 18, "bottom": 8}],
        "xAxis": {"type": "category", "data": dates, "axisLabel": {"color": "#8b929c"}},
        "yAxis": {"type": "value", "scale": True, "axisLabel": {"color": "#8b929c"},
                  "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "color": ["#7ea6d9", "#fab219", "#8b929c"],
        "series": [
            {"name": "Close", "type": "line", "data": closes, "showSymbol": False, "lineStyle": {"width": 1.8}},
            {"name": "MA20", "type": "line", "data": ma20, "showSymbol": False, "lineStyle": {"width": 1.2}},
            {"name": "MA60", "type": "line", "data": ma60, "showSymbol": False, "lineStyle": {"width": 1.2}},
        ],
    }
    return ('<div id="pricechart" class="echart" style="width:100%;height:420px"></div>'
            + "<script>window.addEventListener('load',function(){var el=document.getElementById('pricechart');"
            + "var ch=echarts.init(el);ch.setOption(" + _json.dumps(opt)
            + ");window.addEventListener('resize',function(){ch.resize();});});</script>")


def render_html(symbol: str, metrics: dict) -> str:
    """Build the full panel HTML string."""
    m = metrics
    trend = "above" if m["above_ma20"] else "below"
    trend60 = "above" if m["above_ma60"] else "below"

    def card(k, v, s=""):
        return f'<div class="card"><div class="k">{k}</div><div class="v">{v}</div><div class="s">{s}</div></div>'

    cards = "".join(
        [
            card("Last close", f'<b>{m["last_close"]:.2f}</b>', f"as of {m['as_of']}"),
            card(
                "Price percentile (10y)",
                f'{m["price_percentile"]}<span style="color:{MUTED};font-size:14px"> /100</span>',
                "where today sits in its own history",
            ),
            card(
                "Trend position",
                f'<b>{trend}</b> MA20 · {trend60} MA60',
                f"MA20 {m['ma20']} / MA60 {m['ma60']}",
            ),
            card("From 52w high", f'{m["drawdown_52w_pct"]:+.1f}%', "negative = below the high"),
            card("Ann. volatility", f'{m["ann_vol_pct"]:.1f}%', "realized, 252d"),
            card(
                "Trailing returns",
                f'{m["ret_21d_pct"]:+.1f}% / {m["ret_63d_pct"]:+.1f}% / {m["ret_252d_pct"]:+.1f}%',
                "1m / 3m / 12m",
            ),
        ]
    )

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<script src="echarts.min.js"></script>
<title>ETF Market Monitor — {html.escape(symbol)}</title><style>{_CSS}</style></head>
<body><div class="wrap">
<div class="brand"><div class="b">ETF MARKET MONITOR</div>{nav("qqq.html")}<div class="t">educational pipeline · public price data · self-contained HTML</div></div>
<h1>{html.escape(symbol)}</h1>
<div class="asof">{m["rows"]} daily bars · generated by etf_monitor {"" }</div>
<div class="cards">{cards}</div>
<div class="chart"><h2>Close, MA20, MA60 — interactive (zoom + hover)</h2>{_echarts_price(m["frame"], symbol) }</div>
<script src="echarts.min.js"></script>
<div class="disc">Educational tool built from public price data. Every number above is a description of the past —
it is not a prediction, a trading signal, or investment advice. Nothing here recommends buying or selling any security.</div>
</div></body></html>"""


def write_panel(symbol: str, metrics: dict, out_path: str | Path) -> Path:
    """Render and write the panel; returns the written path."""
    path = Path(out_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_html(symbol, metrics), encoding="utf-8")
    return path
