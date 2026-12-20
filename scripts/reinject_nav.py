# -*- coding: utf-8 -*-
"""只重注入全站导航（不触碰页面内容）——panel.py SECTIONS 改动后运行。"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from etf_monitor.panel import nav as site_nav

docs = ROOT / "docs"
NAV_PAGES = [
    "macro.html", "macro_en.html", "ai_chain.html", "ai_chain_en.html",
    "tops_bottoms.html", "tops_bottoms_en.html",
    "macro_us.html", "macro_cn.html", "macro_jp.html", "macro_eu.html",
    "macro_uk.html", "macro_ru.html", "macro_in.html", "macro_id.html",
    "macro_br.html", "ai_cashflow.html", "ai_power.html",
    "ai_semis.html", "ai_valuation.html",
]

for fname in NAV_PAGES:
    pg = docs / fname
    if not pg.exists():
        print("skip", fname)
        continue
    s2 = pg.read_text(encoding="utf-8")
    nav_bar = site_nav(fname)
    if '<nav id="sitenav"' in s2:
        s2 = re.sub(r'<nav id="sitenav".*?</nav>', nav_bar, s2, count=1, flags=re.S)
    else:
        s2 = re.sub(r"(<body[^>]*>)", r"\1" + nav_bar, s2, count=1)
    pg.write_text(s2, encoding="utf-8")
    print("nav:", fname)
print("done")
