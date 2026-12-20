# -*- coding: utf-8 -*-
"""English companion pages for the Chinese production dashboards.

Builds macro_en.html and ai_chain_en.html from the same frozen data the Chinese
pages embed, with English UI. Called by scripts/sync_allweather.py.
"""

from __future__ import annotations

import json as _json
import re
from collections import Counter
from pathlib import Path

import pandas as pd

ECHARTS_TAG = '<script src="echarts.min.js"></script>'
FROZEN_NOTE = ("Frozen snapshot — pipeline refreshes live in production; public demo ships at a fixed cutoff. "
               "Part of <a href=\"https://github.com/kyk555/etf-market-monitor\" style=\"color:#fab219\">etf-market-monitor</a>"
               " · educational · not investment advice.")

ECON_EN = {"美国": "United States", "中国": "China", "欧元区": "Eurozone", "日本": "Japan",
           "英国": "United Kingdom", "印度": "India", "印尼": "Indonesia", "巴西": "Brazil", "俄罗斯": "Russia"}
QUAD_EN = {"扩张": "Expansion", "滞胀压力": "Stagflation pressure", "收缩": "Contraction", "复苏": "Recovery"}


def _init(id_name, opt, height=460):
    return (f'<div id="{id_name}" class="echart" style="width:100%;height:{height}px"></div>'
            + f"<script>window.addEventListener('load',function(){{var el=document.getElementById('{id_name}');"
            + "var ch=echarts.init(el);ch.setOption(" + _json.dumps(opt)
            + ");window.addEventListener('resize',function(){ch.resize();});});</script>")


def _jsonld(obj):
    return '<script type="application/ld+json">' + _json.dumps(obj, ensure_ascii=False) + "</script>"


def _topbar(note_en, cn_link_label, cn_link):
    return ('<div style="max-width:1180px;margin:0 auto;padding:8px 36px 0;font-family:system-ui,sans-serif;'
            'font-size:12.5px;color:#8b929c">' + FROZEN_NOTE + "</div>"
            + '<div style="max-width:1180px;margin:0 auto;padding:10px 36px;font-family:system-ui,sans-serif">'
            + '<div class="brand" style="display:flex;justify-content:space-between;border-bottom:1px solid #2a2e35;padding-bottom:14px">'
            + '<div class="b" style="color:#fab219;font-weight:700;letter-spacing:2px">ETF MARKET MONITOR</div>'
            + '<nav style="font-size:12.5px"><a href="' + cn_link + '" style="color:#8b929c;text-decoration:none">'
            + cn_link_label + "</a></nav></div>")


def _footer():
    return ('<div style="max-width:1180px;margin:20px auto 30px;padding:14px 36px;border-top:1px solid #2a2e35;'
            'font-family:system-ui,sans-serif;font-size:12px;color:#565d66;line-height:1.7">'
            'Frozen educational snapshot built from public official statistics and public SEC filings. Describes the '
            'past; implements no strategy; not investment advice. Part of github.com/kyk555/etf-market-monitor.</div>')


def _h1(text):
    return ('<h1 style="color:#eef0f3;font-size:26px;margin:18px 0 6px;font-family:system-ui,sans-serif">' + text + "</h1>")


def _h2(text):
    return ('<h2 style="color:#eef0f3;font-size:16px;margin:26px 0 8px;font-family:system-ui,sans-serif">' + text + "</h2>")


def _method(text):
    return ('<div class="method" style="background:#1d2026;border:1px solid #2a2e35;border-left:3px solid #fab219;'
            'border-radius:8px;padding:12px 16px;color:#8b929c;font-size:12.5px;line-height:1.7">' + text + "</div>")


def _card(k, v, s):
    return ('<div class="card"><div class="k">' + k + '</div><div class="v">' + v + '</div><div class="s">' + s + "</div></div>")


def _arrow(v):
    return "▲" if v >= 0 else "▼"


# ---------------------------------------------------------------- macro EN
def build_macro_en(macro_cn_html: str):
    m = re.search(r"var QD = (\{.*?\});\n", macro_cn_html, re.S)
    if not m:
        return None
    qd = _json.loads(m.group(1))
    pts = []
    latest = ""
    for s in qd.get("气泡名义", {}).get("series", []):
        for d in s.get("data", []):
            nm = d.get("name", "")
            parts = nm.split("｜")
            if len(parts) < 3:
                continue
            econ_cn = parts[0].strip()
            quad_cn = parts[1].strip()
            scores = parts[2].strip()
            date = parts[3].strip() if len(parts) > 3 else ""
            if date:
                latest = date
            scores_en = scores.replace("增长", "growth").replace("价格", "price")
            pts.append({"economy": ECON_EN.get(econ_cn, econ_cn), "quadrant": QUAD_EN.get(quad_cn, quad_cn),
                        "scores": scores_en, "date": date, "value": d.get("value"),
                        "size": round(float(d.get("symbolSize", 20)), 1),
                        "color": d.get("itemStyle", {}).get("color", "#ffa726"),
                        "label": ECON_EN.get(econ_cn, econ_cn)})
    if not pts:
        return None
    return {"points": pts, "latest": latest}


def render_macro_en(bundle: dict) -> str:
    pts = bundle["points"]
    qc = Counter(p["quadrant"] for p in pts)
    top_quad, top_n = qc.most_common(1)[0]
    l1 = {p["economy"]: p for p in pts if p["economy"] in ("United States", "China", "Eurozone")}
    l1_txt = " · ".join(f"{e} {p_['quadrant']} ({p_['scores']})" for e, p_ in l1.items())

    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 60, "right": 30, "top": 20, "bottom": 30},
        "xAxis": {"type": "value", "min": -1.2, "max": 1.2, "name": "growth momentum →",
                  "nameTextStyle": {"color": "#8b929c"}, "nameLocation": "middle", "nameGap": 26,
                  "axisLabel": {"color": "#8b929c"}, "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "yAxis": {"type": "value", "min": -1.2, "max": 1.2, "name": "price momentum ↑",
                  "nameTextStyle": {"color": "#8b929c"}, "axisLabel": {"color": "#8b929c"},
                  "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "series": [{"type": "scatter", "data": [
            {"name": p["economy"], "value": p["value"], "symbolSize": max(16, p["size"] * 0.55),
             "itemStyle": {"color": p["color"], "borderColor": "#f2f5fa", "borderWidth": 1.2, "opacity": 0.9},
             "label": {"show": True, "formatter": p["label"], "position": "top", "color": "#f2f5fa",
                       "fontSize": 11, "fontWeight": 600}}
            for p in pts],
            "markLine": {"silent": True, "symbol": "none",
                         "data": [{"xAxis": 0, "lineStyle": {"color": "#2a2e35"}},
                                  {"yAxis": 0, "lineStyle": {"color": "#2a2e35"}}],
                 "label": {"show": False}}}],
        }
    chart = _init("bubble-en", opt, 460)
    econ_file = {"United States": "macro_us_en.html", "China": "macro_cn_en.html",
                 "Eurozone": "macro_eu_en.html", "Japan": "macro_jp_en.html",
                 "United Kingdom": "macro_uk_en.html", "Russia": "macro_ru_en.html",
                 "India": "macro_in_en.html", "Indonesia": "macro_id_en.html",
                 "Brazil": "macro_br_en.html"}
    chart += ("<script>window.addEventListener('load',function(){"
              "var c=echarts.getInstanceByDom(document.getElementById('bubble-en'));"
              "if(c)c.on('click',function(p){var m=" + _json.dumps(econ_file) + ";"
              "if(m[p.name])location.href=m[p.name];});});</script>")

    cards = "".join([
        _card("Economies scored", f"{len(pts)} / 9", "all scored this month"),
        _card("Most common quadrant", top_quad, f"{top_n} of {len(pts)} ({round(top_n / len(pts) * 100)}%) — no full sync"),
        _card("L1 three", "US · CN · EU", l1_txt),
        _card("Latest data month", bundle["latest"], "monthly indicators, own-lag aligned"),
    ])
    ld = _jsonld({"@context": "https://schema.org", "@type": "Dataset",
                  "name": "Global macro quadrant — 9 economies on growth x price momentum axes",
                  "description": "English overview of the growth x price momentum quadrant for 9 economies (US, China, Eurozone, Japan, UK, India, Indonesia, Brazil, Russia). Full interactive dashboard with country detail pages available in Chinese.",
                  "url": "https://kyk555.github.io/etf-market-monitor/macro_en.html",
                  "license": "https://creativecommons.org/licenses/by/4.0/"})

    import sys as _s
    _s.path.insert(0, str(Path(__file__).resolve().parent))
    macro_cn_src = Path("docs/macro.html").read_text(encoding="utf-8")
    css_m = re.search(r"<style>(.*?)</style>", macro_cn_src, re.S)
    css_txt = css_m.group(1) if css_m else ""

    head = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">' + ECHARTS_TAG + ld
            + "<title>Global macro quadrant — 9 economies</title><style>" + css_txt + "</style></head><body>")
    body = (_topbar("English overview of the global macro quadrant — the full interactive dashboard (9 country detail "
                    "pages, warning center, per-indicator tables) is one click away in Chinese.",
                    "中文完整版（full dashboard）", "macro.html")
            + _h1("Global macro quadrant — 9 economies")
            + ('<div class="asof" style="color:#8b929c;font-size:13px;margin-bottom:18px">growth momentum × price momentum '
               '· each score = where today’s marginal change sits in its own 10-year history · latest data month: '
               + bundle["latest"] + "</div>")
            + ('<div class="summary" style="background:#1d2026;border-left:3px solid #fab219;padding:12px 16px;'
               'margin:14px 0;color:#d6d9de;font-size:13.5px;line-height:1.8">'
               + str(len(pts)) + " scorable economies this month — most common quadrant: <b style='color:#fab219'>"
               + top_quad + "</b> (" + str(top_n) + " of " + str(len(pts)) + " = "
               + str(round(top_n / len(pts) * 100)) + "%) — no full sync across economies.<br>The L1 three: "
               + l1_txt + ".</div>")
            + ('<div class="chart" style="max-width:1180px">' + chart + "</div>")
            + _h2("How to read it")
            + _method("Each bubble is one economy this month: horizontal = <b>growth momentum</b> score, vertical = "
                      "<b>price momentum</b> score — both are trailing 10-year percentiles of each indicator's own marginal "
                      "change (−1 low, 0 median, +1 high). Bubble size = GDP weight. Quadrant switches require 2 consecutive "
                      "months. Dashed trails show where each economy came from over the past 6 months.")
            + _h2("Quadrants")
            + _method("growth&gt;0 &amp; price&gt;0 = <b>expansion</b> (reflation/overheat) · growth≤0 &amp; price&gt;0 = "
                      "<b>stagflation pressure</b> · growth≤0 &amp; price≤0 = <b>contraction</b> · growth&gt;0 &amp; "
                      "price≤0 = <b>recovery</b> (goldilocks).")
            + _h2("Go deeper")
            + _method('The full interactive dashboard — 9 country detail pages (per-indicator tables, quadrant '
                      'trajectories, policy calendars, warning center) — is one click away in Chinese: '
                      '<a href="macro.html">全球宏观象限（中文完整版）</a>. Same data, same methodology.')
            + _footer()
            + "</body></html>")
    page = head + body
    import sys as _s
    _s.path.insert(0, str(Path(__file__).resolve().parent))
    from macro_en_dict import TRANSLATIONS as _MT
    for zh, en in sorted(_MT, key=lambda x: -len(x[0])):
        page = page.replace(zh, en)
    return page


# ------------------------------------------------------------ AI chain EN
def build_ai_chain_en(data_root: Path, docs: Path):
    try:
        cloud = pd.read_csv(data_root / "现金流" / "NDX_四大厂_现金流_季度.csv", encoding="utf-8-sig")
        semi = pd.read_csv(data_root / "半导体现金流" / "NDX_半导体链_季度.csv", encoding="utf-8-sig")
        power = pd.read_csv(data_root / "电力现金流" / "NDX_电力链_季度.csv", encoding="utf-8-sig")
    except Exception as e:  # noqa: BLE001
        print("ai_chain_en: source unavailable", repr(e)[:90])
        return None

    def cq(df):
        d = df.copy()
        d["cq"] = pd.to_datetime(d["期末"]).dt.to_period("Q").astype(str)
        return d

    def agg(df, indicator, min_n):
        s = cq(df[df["指标"] == indicator])
        cnt = s.groupby("cq")["公司"].nunique()
        keep = cnt[cnt >= min_n].index
        s = s[s["cq"].isin(keep)]
        return (s.groupby("cq")["值"].sum().sort_index() / 1e9,
                s.pivot_table(index="cq", columns="公司", values="值", aggfunc="sum").sort_index() / 1e9)

    comp_en = {"微软": "Microsoft", "Meta": "Meta", "亚马逊": "Amazon", "谷歌": "Alphabet",
               "英伟达": "NVIDIA", "博通": "Broadcom", "AMD": "AMD", "应用材料": "Applied Materials",
               "德州仪器": "Texas Instruments", "泛林": "Lam Research", "科磊": "KLA", "美光": "Micron",
               "英特尔": "Intel", "高通": "Qualcomm", "Constellation": "Constellation",
               "NRG Energy": "NRG Energy", "Talen": "Talen", "Vistra": "Vistra"}
    capex, capex_per = agg(cq(cloud), "Capex", 3)
    srev, srev_per = agg(cq(semi), "Rev", 6)
    prev, prev_per = agg(cq(power), "Rev", 2)
    def en_cols(per):
        return per.rename(columns=comp_en)

    capex_per, srev_per, prev_per = en_cols(capex_per), en_cols(srev_per), en_cols(prev_per)

    def yoy(s):
        return (s.iloc[-1] / s.iloc[-5] - 1) * 100

    capex_yoy, srev_yoy, prev_yoy = yoy(capex), yoy(srev), yoy(prev)
    cut = str(max(pd.Period(q, freq="Q").end_time.date()
                  for q in [capex.index[-1], srev.index[-1], prev.index[-1]]))

    common = sorted(set(capex.index) & set(srev.index) & set(prev.index))
    opt = {
        "backgroundColor": "transparent", "animation": False,
        "grid": {"left": 60, "right": 24, "top": 40, "bottom": 50},
        "legend": {"top": 4, "textStyle": {"color": "#d6d9de"}, "data": ["cloud capex", "semis revenue", "power revenue"]},
        "tooltip": {"trigger": "axis", "backgroundColor": "#1d2026", "borderColor": "#2a2e35",
                    "textStyle": {"color": "#d6d9de"}},
        "dataZoom": [{"type": "inside"}, {"type": "slider", "height": 16, "bottom": 8}],
        "xAxis": {"type": "category", "data": common, "axisLabel": {"color": "#8b929c", "interval": 3}},
        "yAxis": {"type": "value", "scale": True, "axisLabel": {"color": "#8b929c"},
                  "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
        "color": ["#fab219", "#7ee787", "#7ea6d9"],
        "series": [
            {"name": "cloud capex", "type": "line", "data": [round(float(v), 1) for v in capex[common].values],
             "showSymbol": False, "lineStyle": {"width": 2}},
            {"name": "semis revenue", "type": "line", "data": [round(float(v), 1) for v in srev[common].values],
             "showSymbol": False, "lineStyle": {"width": 2}},
            {"name": "power revenue", "type": "line", "data": [round(float(v), 1) for v in prev[common].values],
             "showSymbol": False, "lineStyle": {"width": 2}},
        ],
    }
    chart = _init("ai-en", opt, 380)

    def table(per):
        tail = per.tail(4).iloc[::-1]
        head = "<tr><th>quarter</th>" + "".join("<th>" + c + "</th>" for c in per.columns) + "<th>Total</th></tr>"
        rows = ""
        for idx, row in tail.iterrows():
            cells = "".join(("<td>—</td>" if v != v else "<td>" + f"{v:,.1f}" + "</td>") for v in row.values)
            rows += ('<tr><td style="color:#8b929c">' + str(idx) + "</td>" + cells
                     + "<td><b>" + f"{row.sum(skipna=True):,.1f}" + "</b></td></tr>")
        return '<table class="evt">' + head + rows + "</table>"

    cards = (
        _card("Stage 1 · cloud capex", "$" + f"{capex.iloc[-1]:,.0f}" + "B",
              "4 buyers, " + _arrow(capex_yoy) + f" {capex_yoy:+.0f}% YoY · " + capex.index[-1])
        + _card("Stage 2 · semis revenue", "$" + f"{srev.iloc[-1]:,.0f}" + "B",
                "10 suppliers, " + _arrow(srev_yoy) + f" {srev_yoy:+.0f}% YoY · " + srev.index[-1])
        + _card("Stage 3 · power revenue", "$" + f"{prev.iloc[-1]:,.0f}" + "B",
                "4 IPPs, " + _arrow(prev_yoy) + f" {prev_yoy:+.0f}% YoY · " + prev.index[-1])
        + _card("Buyer–seller spread", "<b>" + f"{capex_yoy - srev_yoy:+.0f}" + "pp</b>",
                "capex YoY − semis revenue YoY — the reconciliation gap")
    )
    ld = _jsonld({"@context": "https://schema.org", "@type": "Dataset",
                  "name": "AI value-chain — cloud capex vs semiconductor revenue vs power revenue",
                  "description": "Three-stage reconciliation of the AI value chain from SEC filings: 4 hyperscalers' capex (2008+), 10 semiconductor suppliers' revenue and 4 power producers' revenue (2020+), aligned on calendar quarters, XBRL-traceable. Frozen snapshot.",
                  "url": "https://kyk555.github.io/etf-market-monitor/ai_chain_en.html",
                  "license": "https://creativecommons.org/licenses/by/4.0/"})
    css_txt = Path(docs / "ai_chain.html").read_text(encoding="utf-8").split("<style>")[1].split("</style>")[0]
    head = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">' + ECHARTS_TAG + ld
            + "<title>AI value-chain — capex vs revenue, three stages</title><style>" + css_txt + "</style></head><body>")
    body = (_topbar("English version of the AI value-chain reconciliation — full interactive dashboard "
                    "(per-quarter detail, FCF health checks, valuation context) is one click away in Chinese.",
                    "中文完整版（full dashboard）", "ai_chain.html")
            + _h1("AI value-chain — capex vs revenue, three stages")
            + ('<div class="asof" style="color:#8b929c;font-size:13px;margin-bottom:18px">upstream buyers fund the chain; '
               'midstream suppliers book it; downstream power sells the electricity it draws — do the three stages tell '
               'the same story? · calendar-quarter alignment</div>')
            + '<div class="cards">' + cards + "</div>"
            + _h2("The three stages, quarterly ($B) — interactive zoom")
            + ('<div class="chart">' + chart + "</div>")
            + _h2("Per-company detail (latest 4 quarters)")
            + '<div class="two"><div>' + _method("<b>Stage 1 — cloud buyers' capex</b> (from cash-flow statements)")
            + table(capex_per) + "</div><div>" + _method("<b>Stage 2 — semis revenue</b> / <b>Stage 3 — power revenue</b>")
            + table(srev_per)
            + _h2("Data files &amp; traceability")
            + _method("data/ai_chain/*.csv — every row carries its XBRL item, disclosure date and fiscal period, so any "
                      "number can be traced back to its filing. The full compiled dataset ships frozen; live updates are "
                      "part of the delivered service.") + "</div></div>"
            + _footer() + "</body></html>")
    return head + body


def run(docs: Path, allweather: Path) -> None:
    macro_en = build_macro_en((docs / "macro.html").read_text(encoding="utf-8"))
    if macro_en:
        (docs / "macro_en.html").write_text(render_macro_en(macro_en), encoding="utf-8")
        print("macro_en.html built (EN companion)")

    ai_en = build_ai_chain_en(allweather / "00_基建与数据" / "数据" / "纳指长周期", docs)
    if ai_en:
        (docs / "ai_chain_en.html").write_text(ai_en, encoding="utf-8")
        print("ai_chain_en.html built (EN companion)")

    banners = {
        "macro.html": 'English overview (EN) → <a href="macro_en.html" style="color:#fab219">macro_en.html</a>',
        "ai_chain.html": 'English overview (EN) → <a href="ai_chain_en.html" style="color:#fab219">ai_chain_en.html</a>',
        "tops_bottoms.html": 'English version → <a href="index.html" style="color:#fab219">Nasdaq portrait (index.html)</a>',
    }
    for cn_name, note in banners.items():
        pg = docs / cn_name
        s2 = pg.read_text(encoding="utf-8")
        if any(t in s2 for t in ["macro_en.html", "ai_chain_en.html", "Nasdaq portrait (index.html)"]):
            continue
        bar = ('<div style="max-width:1180px;margin:0 auto;padding:6px 36px 0;font-family:system-ui,sans-serif;'
               'font-size:12.5px">' + note + "</div>")
        s2 = re.sub(r"(<body[^>]*>)", "\\1" + bar, s2, count=1)
        pg.write_text(s2, encoding="utf-8")
        print(cn_name, "switch banner added")
