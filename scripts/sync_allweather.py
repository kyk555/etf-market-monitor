#!/usr/bin/env python
"""Copy the production macro-quadrant / AI value-chain / tops-bottoms pages from the
private research repo into docs/, with sanitization and link rewriting.

- renames pages to English slugs, rewrites all internal hrefs/src by a fixed map
- rewrites the shared echarts path (pages reference relative ../echarts.min.js)
- strips the personal position-mapping section from the macro hub
- strips the perfect-timing upper-bound section from the tops & bottoms page
- injects a frozen-snapshot banner and a footer disclaimer on every page

    python scripts/sync_allweather.py [--allweather D:/code/allweather]
"""

from __future__ import annotations

import argparse
import re
import json
from pathlib import Path

FILES = {
    "全球宏观象限.html": "macro.html",
    "全球宏观象限_中国.html": "macro_cn.html",
    "全球宏观象限_俄罗斯.html": "macro_ru.html",
    "全球宏观象限_印尼.html": "macro_id.html",
    "全球宏观象限_印度.html": "macro_in.html",
    "全球宏观象限_巴西.html": "macro_br.html",
    "全球宏观象限_日本.html": "macro_jp.html",
    "全球宏观象限_欧元区.html": "macro_eu.html",
    "全球宏观象限_美国.html": "macro_us.html",
    "全球宏观象限_英国.html": "macro_uk.html",
    "AI产业链.html": "ai_chain.html",
    "AI现金流.html": "ai_cashflow.html",
    "AI电力.html": "ai_power.html",
    "半导体链现金流.html": "ai_semis.html",
    "AI估值.html": "ai_valuation.html",
}

# tops & bottoms visualization lives in a different subtree (shared event library)
SPECIAL = {
    "07_台账/共享事件库/纳指顶底/输出/可视化.html": "tops_bottoms.html",
}

# whole-section strips: the perfect-timing upper-bound numbers read as performance advertising
STRIP_SECTIONS = {
    "tops_bottoms.html": [r"<h2>4 如果每次都抓准顶底.*?(?=<h2>5 怎么算的)"],
}

LINK_MAP = {
    **{k: v for k, v in FILES.items()},
    "../echarts.min.js": "echarts.min.js",
    "../../../../05_呈现/echarts.min.js": "echarts.min.js",
}

FROZEN_NOTE = (
    '<div style="max-width:1180px;margin:0 auto;padding:8px 36px 0;font-family:system-ui,sans-serif;'
    'font-size:12.5px;color:#8b929c">Frozen snapshot — data through the page\'s own latest release date '
    '(build 2026-12-19). The collection pipeline refreshes live in production; this public demo ships at a '
    'fixed cutoff. Part of <a href="https://github.com/kyk555/etf-market-monitor" style="color:#fab219">'
    'etf-market-monitor</a> · educational, descriptive only · not investment advice.</div>'
)


def sanitize(name: str, src: str) -> str:
    # 0) whole-section strips
    for pat in STRIP_SECTIONS.get(name, []):
        src = re.sub(pat, "", src, flags=re.S)

    # 1) strip the personal position-mapping section (macro hub): heading to next section
    m = re.search(r"<h2 id=\"s5\">[^<]*持仓映射.*?(?=<h2 id=\"s6\">)", src, flags=re.S)
    if m:
        src = src[: m.start()] + src[m.end():]
    # the in-page TOC still links to the stripped section — remove the link too
    src = re.sub(r'<a href="#s5">[^<]*持仓映射[^<]*</a>', "", src)

    # 2) rewrite links and the echarts path by the fixed map (longest keys first)
    for old in sorted(LINK_MAP, key=len, reverse=True):
        src = src.replace(f'href="{old}"', f'href="{LINK_MAP[old]}"')
        src = src.replace(f'src="{old}"', f'src="{LINK_MAP[old]}"')
        src = src.replace(f'"{old}"', f'"{LINK_MAP[old]}"')

    # 3) frozen banner right after <body ...>
    src = re.sub(r"(<body[^>]*>)", r"\1" + FROZEN_NOTE, src, count=1)

    # 4) footer disclaimer before </body>
    footer = (
        '<div style="max-width:1180px;margin:20px auto 30px;padding:14px 36px;border-top:1px solid #2a2e35;'
        'font-family:system-ui,sans-serif;font-size:12px;color:#565d66;line-height:1.7">'
        'Frozen educational snapshot of a private research dashboard. Built from public official statistics and '
        'public SEC filings; describes only what has already happened; implements no trading strategy; '
        'not investment advice. Source: github.com/kyk555/etf-market-monitor.</div></body>'
    )
    src = src.replace("</body>", footer, 1)
    return src


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--allweather", default="D:/code/allweather")
    args = ap.parse_args()

    aw_root = Path(args.allweather)
    src_dir = aw_root / "05_呈现" / "观察面板"
    echarts = aw_root / "05_呈现" / "echarts.min.js"
    docs = Path(__file__).resolve().parent.parent / "docs"
    docs.mkdir(exist_ok=True)

    # shared echarts bundle (Apache-2.0, distributed with the pages)
    (docs / "echarts.min.js").write_bytes(echarts.read_bytes())

    jobs = [(src_dir / s, d) for s, d in FILES.items()] + [
        (aw_root / rel, d) for rel, d in SPECIAL.items()
    ]
    for src_path, dst_name in jobs:
        src = src_path.read_text(encoding="utf-8")
        out = sanitize(dst_name, src)
        (docs / dst_name).write_text(out, encoding="utf-8")
        print(f"{src_path.name} -> {dst_name} ({len(out) // 1024} KB)")

    # ---- English companions + language switch banners (en_companions.py) ----
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).resolve().parent))
    from en_companions import run as en_run

    en_run(docs, aw_root)

    # ---- final pass: site nav on every synced/companion page (runs last) ----
    import sys as _sys2
    _sys2.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from etf_monitor.panel import nav as site_nav

    _NAV_PAGES = {
        "macro.html": "zh", "macro_en.html": "en", "ai_chain.html": "zh", "ai_chain_en.html": "en",
        "tops_bottoms.html": "zh", "tops_bottoms_en.html": "en",
        "macro_us.html": "zh", "macro_cn.html": "zh", "macro_jp.html": "zh", "macro_eu.html": "zh",
        "macro_uk.html": "zh", "macro_ru.html": "zh", "macro_in.html": "zh", "macro_id.html": "zh",
        "macro_br.html": "zh", "ai_cashflow.html": "zh", "ai_power.html": "zh",
        "ai_semis.html": "zh", "ai_valuation.html": "zh",
    }
    nav_bar_cache = {}
    for fname, lang in _NAV_PAGES.items():
        pg = docs / fname
        if not pg.exists():
            continue
        s2 = pg.read_text(encoding="utf-8")
        nav_bar = site_nav(fname if lang == "en" else fname)  # nav() keys off filename for lang
        if '<nav id="sitenav"' in s2:
            s2 = re.sub(r'<nav id="sitenav".*?</nav>', nav_bar, s2, count=1, flags=re.S)
        else:
            s2 = re.sub(r"(<body[^>]*>)", r"" + nav_bar, s2, count=1)
        pg.write_text(s2, encoding="utf-8")
        print("nav:", fname)

    # leftover check: no personal mapping, no broken internal links should remain
    leftover = []
    for dst_name in list(FILES.values()) + list(SPECIAL.values()):
        out = (docs / dst_name).read_text(encoding="utf-8")
        if "持仓映射" in out:
            leftover.append(dst_name + ":持仓映射")
        for bad in ["每日总览", "品种技术分析", "品种驱动象限", "顶底监控", "宏观监控.html", "国家队"]:
            if f"{bad}.html" in out:
                leftover.append(dst_name + ":" + bad)
    print("leftover checks:", leftover or "clean")


if __name__ == "__main__":
    main()
