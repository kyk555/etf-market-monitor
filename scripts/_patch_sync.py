# -*- coding: utf-8 -*-
"""One-shot patch: sync_allweather.py — EN companions + language switch banners."""
import json
import re

p = 'scripts/sync_allweather.py'
src = open(p, encoding='utf-8').read()

marker = '    # leftover check: no personal mapping, no broken internal links should remain'
assert marker in src, 'marker missing'

addition = '''    # ---- English companions (same data, English UI) + language switch banners ----
    import json as _json
    econ_en = {"美国": "United States", "中国": "China", "欧元区": "Eurozone", "日本": "Japan",
               "英国": "United Kingdom", "印度": "India", "印尼": "Indonesia", "巴西": "Brazil", "俄罗斯": "Russia"}

    def build_macro_en(html_src: str):
        m = re.search(r"var QD = (\\{.*?\\});\\n", html_src, re.S)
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
                pts.append({"economy": econ_en.get(econ_cn, econ_cn), "quadrant": quad_en.get(quad_cn, quad_cn),
                            "scores": scores, "date": date, "value": d.get("value"),
                            "size": round(float(d.get("symbolSize", 20)), 1),
                            "color": d.get("itemStyle", {}).get("color", "#ffa726"),
                            "label": econ_en.get(econ_cn, econ_cn)})
        if not pts:
            return None
        return {"points": pts, "latest": latest}

    def render_macro_en(bundle: dict) -> str:
        pts = bundle["points"]
        from collections import Counter
        qc = Counter(p["quadrant"] for p in pts)
        top_quad, top_n = qc.most_common(1)[0]
        l1 = {p["economy"]: p for p in pts if p["economy"] in ("United States", "China", "Eurozone")}
        l1_txt = " · ".join(f"{e} {p_['quadrant']} ({p_['scores']})" for e, p_ in l1.items())
        opt = {
            "backgroundColor": "transparent", "animation": False,
            "grid": {"left": 60, "right": 30, "top": 20, "bottom": 30},
            "xAxis": {"type": "value", "min": -1.2, "max": 1.2, "name": "growth momentum →",
                      "nameTextStyle": {"color": "#8b929c"}, "axisLabel": {"color": "#8b929c"},
                      "splitLine": {"lineStyle": {"color": "#2a2e35"}}},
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
                             "label": {"show": False}}},
        }
        chart_html = _init("bubble-en", opt, 460)
        cards = ""
        for k, v, s in [
            ("Economies scored", str(len(pts)) + " / 9", "all scored this month"),
            ("Most common quadrant", top_quad, str(top_n) + " of " + str(len(pts)) + " (" + str(round(top_n / len(pts) * 100)) + "%) — no full sync"),
            ("L1 three", "US · CN · EU", l1_txt),
            ("Latest data month", bundle["latest"], "monthly indicators, own-lag aligned"),
        ]:
            cards += ('<div class="card"><div class="k">' + k + '</div><div class="v">' + v
                      + '</div><div class="s">' + s + "</div></div>")
        ld = _jsonld({"@context": "https://schema.org", "@type": "Dataset",
                      "name": "Global macro quadrant — 9 economies on growth x price momentum axes",
                      "description": "English overview of the growth x price momentum quadrant for 9 economies. Full dashboard with country detail pages available in Chinese.",
                      "url": "https://kyk555.github.io/etf-market-monitor/macro_en.html",
                      "license": "https://creativecommons.org/licenses/by/4.0/"})
        macro_cn_src = (docs / "macro.html").read_text(encoding="utf-8")
        css_m = re.search(r"<style>(.*?)</style>", macro_cn_src, re.S)
        css_txt = css_m.group(1) if css_m else ""
        head = ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">' + ECHARTS_TAG + ld
                + "<title>Global macro quadrant — 9 economies</title><style>" + css_txt + "</style></head><body>")
        body = ('<div style="max-width:1180px;margin:0 auto;padding:8px 36px 0;font-family:system-ui,sans-serif;'
                'font-size:12.5px;color:#8b929c">Frozen snapshot — data through the page\'s own latest release '
                '(build 2026-12-19). Pipeline refreshes live in production; public demo ships at a fixed cutoff. '
                'Part of <a href="https://github.com/kyk555/etf-market-monitor" style="color:#fab219">etf-market-monitor</a>'
                ' · educational · not investment advice.</div>'
                '<div style="max-width:1180px;margin:0 auto;padding:10px 36px;font-family:system-ui,sans-serif">'
                '<div class="brand" style="display:flex;justify-content:space-between;border-bottom:1px solid #2a2e35;'
                'padding-bottom:14px"><div class="b" style="color:#fab219;font-weight:700;letter-spacing:2px">ETF MARKET MONITOR</div>'
                '<nav style="font-size:12.5px"><a href="macro.html" style="color:#8b929c;text-decoration:none">中文完整版（full dashboard）</a></nav></div>'
                '<h1 style="color:#eef0f3;font-size:26px;margin:18px 0 6px">Global macro quadrant — 9 economies</h1>'
                '<div class="asof" style="color:#8b929c;font-size:13px;margin-bottom:18px">growth momentum × price momentum · '
                'each score = where today\\'s marginal change sits in its own 10-year history · latest data month: '
                + bundle["latest"] + '</div>'
                '<div class="summary" style="background:#1d2026;border-left:3px solid #fab219;padding:12px 16px;'
                'margin:14px 0;color:#d6d9de;font-size:13.5px;line-height:1.8">'
                + str(len(pts)) + " scorable economies this month — most common quadrant: <b style='color:#fab219'>"
                + top_quad + "</b> (" + str(top_n) + " of " + str(len(pts)) + " = "
                + str(round(top_n / len(pts) * 100)) + "%) — no full sync across economies.<br>The L1 three: "
                + l1_txt + ".</div>"
                + chart_html
                + '<h2 style="color:#eef0f3;font-size:16px;margin:26px 0 8px">How to read it</h2>'
                + '<div class="method">Each bubble is one economy this month: horizontal = <b>growth momentum</b> score, '
                'vertical = <b>price momentum</b> score — both are trailing 10-year percentiles of each indicator\\'s own '
                'marginal change (−1 low, 0 median, +1 high). Bubble size = GDP weight. Quadrant switches need '
                '2 consecutive months. Dashed trails show where each economy came from over the past 6 months.</div>'
                + '<h2 style="color:#eef0f3;font-size:16px;margin:26px 0 8px">Quadrants</h2>'
                + '<div class="method">growth&gt;0 &amp; price&gt;0 = <b>expansion</b> (reflation/overheat) · growth≤0 &amp; '
                'price&gt;0 = <b>stagflation pressure</b> · growth≤0 &amp; price≤0 = <b>contraction</b> · growth&gt;0 &amp; '
                'price≤0 = <b>recovery</b> (goldilocks).</div>'
                + '<h2 style="color:#eef0f3;font-size:16px;margin:26px 0 8px">Go deeper</h2>'
                + '<div class="method">The full interactive dashboard — 9 country detail pages (per-indicator tables, '
                'quadrant trajectories, policy calendars, warning center) — is one click away in Chinese: '
                '<a href="macro.html">全球宏观象限（中文完整版）</a>. Same data, same methodology.</div>'
                + '<div style="max-width:1180px;margin:20px auto 30px;padding:14px 36px;border-top:1px solid #2a2e35;'
                'font-size:12px;color:#565d66;line-height:1.7">Frozen educational snapshot built from public official '
                'statistics (Eurostat, World Bank WDI, FRED, ONS, BCB, Rosstat and others). Describes the past; implements '
                'no strategy; not investment advice. Part of github.com/kyk555/etf-market-monitor.</div></body></html>')
        return head + body

    macro_en_page = render_macro_en(build_macro_en((docs / "macro.html").read_text(encoding="utf-8")) or {"points": [], "latest": ""})
    if macro_en_page:
        (docs / "macro_en.html").write_text(macro_en_page, encoding="utf-8")
        print("macro_en.html built (EN companion)")

    banners = {
        "macro.html": 'English overview (EN) → <a href="macro_en.html" style="color:#fab219">macro_en.html</a>',
        "ai_chain.html": 'English overview (EN) → <a href="ai_chain_en.html" style="color:#fab219">ai_chain_en.html</a>',
        "tops_bottoms.html": 'English version → <a href="index.html" style="color:#fab219">Nasdaq portrait (index.html)</a>',
    }
    for cn_name, note in banners.items():
        pg = docs / cn_name
        s2 = pg.read_text(encoding="utf-8")
        if "macro_en.html" in s2 or "ai_chain_en.html" in s2 or "Nasdaq portrait (index.html)" in s2:
            continue
        bar = ('<div style="max-width:1180px;margin:0 auto;padding:6px 36px 0;font-family:system-ui,sans-serif;'
               'font-size:12.5px">' + note + '</div>')
        s2 = re.sub(r"(<body[^>]*>)", "\\1" + bar, s2, count=1)
        pg.write_text(s2, encoding="utf-8")
        print(cn_name, "switch banner added")

'''
addition = addition.replace("import json as _json\n    ", "")
addition = addition.replace("_json.loads(", "json.loads(")
addition = addition.replace("_json.dumps(obj, ensure_ascii=False)", "json.dumps(obj, ensure_ascii=False)")

src = src.replace(marker, addition + marker, 1)

# sync 顶部补 import json / re 已有 re
if "import json" not in src.split("def ")[0]:
    src = src.replace("import re\n", "import re\nimport json\n", 1)

open(p, 'w', encoding='utf-8').write(src)
print('sync script patched OK')
