# -*- coding: utf-8 -*-
"""One-shot patch: pages.py — intrayear scatter + cause column + rolling cards + JSON-LD."""
import json as J

p = 'etf_monitor/pages.py'
src = open(p, encoding='utf-8').read()

# 1) scatter helper + JSON-LD helper appended at end
helpers = '''

def _ech_scatter_intrayear(rows: list) -> str:
    """Scatter: x = full-year return %, y = intrayear max drawdown % (one point per year)."""
    import json as _json
    pts = [[r["year"], r["year_return_pct"], r["intrayear_dd_pct"]] for r in rows]
    avg_dd = round(sum(r[2] for r in pts) / max(1, len(pts)), 1)
    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 56, "right": 24, "top": 20, "bottom": 46},
        "tooltip": {"formatter": lambda: ""},
        "xAxis": {"type": "value", "name": "full-year return %", "nameTextStyle": {"color": "#8b929c"},
                  "axisLabel": {"color": "#8b929c"}, "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "yAxis": {"type": "value", "name": "intrayear max drop %", "nameTextStyle": {"color": "#8b929c"},
                  "axisLabel": {"color": "#8b929c"}, "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "series": [{"type": "scatter", "data": pts, "symbolSize": 9,
                    "itemStyle": {"color": "#7ea6d9", "opacity": 0.75},
                    "markLine": {"silent": True, "symbol": "none",
                                 "data": [{"yAxis": avg_dd, "lineStyle": {"color": "#fab219", "type": "dashed"}},
                                          {"xAxis": 0, "lineStyle": {"color": "#2a2e35"}}],
                                 "label": {"color": "#fab219", "formatter": ""}}}],
    }
    opt["tooltip"].pop("formatter")
    opt["series"][0]["markLine"]["label"].pop("formatter")
    return _init("intrayear", opt, 380)


def _jsonld(obj) -> str:
    import json as _json
    return '<script type="application/ld+json">' + _json.dumps(obj, ensure_ascii=False) + "</script>"
'''
if '_ech_scatter_intrayear' not in src:
    src += helpers

# 2) render_portrait 签名 + 年内跌幅小节 + 成因列
old = 'def render_portrait(stats: dict, ndx: pd.DataFrame, episodes: list[dict], swings_note: str) -> str:'
new = 'def render_portrait(stats: dict, ndx: pd.DataFrame, episodes: list[dict], swings_note: str, intrayear: dict | None = None) -> str:'
assert old in src
src = src.replace(old, new)

old = '''    top_days = "".join('''
new = '''    deep_rows = "".join(
        f'<tr><td>{e["top_date"]}</td><td>{e["bottom_date"]}</td><td style="color:#e57373">{e["depth_pct"]:.1f}%</td>'
        f'<td>{e["duration_days"]}</td><td>{e["confirm_lag_days"]}</td><td style="color:{MUTED}">{e.get("cause", "")}</td></tr>'
        for e in deep
    )
    top_days = "".join('''
assert old in src
src = src.replace(old, new)

old = '''<table class="evt"><tr><th>Top</th><th>Bottom</th><th>Depth</th><th>Days</th><th>Confirm lag</th></tr>{deep_rows}</table>'''
new = '''<table class="evt"><tr><th>Top</th><th>Bottom</th><th>Depth</th><th>Days</th><th>Confirm lag</th><th>Cause</th></tr>{deep_rows}</table>'''
assert old in src
src = src.replace(old, new)

# 年内跌幅小节插在 "When these numbers mislead" 之前
old = '<h2>When these numbers mislead</h2>'
new = '''<h2>Inside every year — the drop you always get vs the year you usually keep</h2>
<div class="cards">
<div class="card"><div class="k">Average intrayear max drop</div><div class="v" style="color:#e57373">{intrayear["avg_intrayear_dd_pct"]:.1f}%</div><div class="s">Nasdaq Composite, every year since 1971</div></div>
<div class="card"><div class="k">Years ending positive</div><div class="v">{intrayear["positive_years_pct"]}%</div><div class="s">average year still returns {intrayear["avg_year_return_pct"]:+.1f}%</div></div>
</div>
<div class="chart">{_ech_scatter_intrayear(intrayear["rows"])}</div>
<div class="method">Each dot is one calendar year: how deep it fell inside the year (vertical) versus how the year finished (horizontal). The dashed line is the average intrayear drop — the drop always comes; the positive finish is what usually survives it.</div>
<h2>When these numbers mislead</h2>'''
assert old in src
src = src.replace(old, new, 1)

# JSON-LD 注入 portrait（head 末尾）
old = '<script src="echarts.min.js"></script></head>'
new = ('<script src="echarts.min.js"></script>'
       + J.dumps({"@context": "https://schema.org", "@type": "Dataset",
                  "name": "Nasdaq portrait 1971-2026 — growth, drawdowns, 79 tops & bottoms episodes",
                  "description": "Educational descriptive statistics of the Nasdaq Composite and NDX: log growth, underwater drawdown, monthly return heatmap, mechanical tops & bottoms episode library with historical causes, intrayear max drop vs full-year return.",
                  "url": "https://kyk555.github.io/etf-market-monitor/",
                  "license": "https://creativecommons.org/licenses/by/4.0/",
                  "creator": {"@type": "Person", "name": "kyk555"}})
       + '</head>')
assert old in src
src = src.replace(old, new, 1)

# 3) render_report 加滚动胜率卡（report 参数带 rolling——由 build 传入；签名加 kw）
old = 'def render_report(symbol: str, report: dict) -> str:'
new = 'def render_report(symbol: str, report: dict, rolling: list | None = None) -> str:'
assert old in src
src = src.replace(old, new)
old = '''<h2>Calendar-year returns</h2>'''
new = '''{"".join(
    f'<div class="card"><div class="k">Rolling {r["window_years"]}-year holding</div>'
    f'<div class="v">{r["positive_pct"]}%<span style="color:#8b929c;font-size:14px"> positive</span></div>'
    f'<div class="s">{r["windows"]} overlapping windows · avg {r["avg_return_pct"]:+.1f}% · worst {r["worst_return_pct"]:+.1f}%</div></div>'
    for r in (rolling or []))}
<h2>Calendar-year returns</h2>'''
assert old in src
src = src.replace(old, new, 1)

# report JSON-LD
old = '<script src="echarts.min.js"></script></head>'
new = ('<script src="echarts.min.js"></script>'
       + J.dumps({"@context": "https://schema.org", "@type": "Article",
                  "name": "Honest buy-and-hold report format — QQQ",
                  "description": "Report format demo for client-supplied strategies: total return, CAGR, volatility, Sharpe, max drawdown, calendar years, monthly heatmap, rolling win-rates. No strategy logic included.",
                  "url": "https://kyk555.github.io/etf-market-monitor/qqq_report.html",
                  "license": "https://creativecommons.org/licenses/by/4.0/"})
       + '</head>')
assert old in src
src = src.replace(old, new, 1)

open(p, 'w', encoding='utf-8').write(src)
print('pages.py patched OK')
