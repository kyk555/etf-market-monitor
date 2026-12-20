# -*- coding: utf-8 -*-
"""Translate the 9 macro country detail pages to English using the macro_en_dict,
plus per-page fixes. Writes macro_<iso>_en.html next to the Chinese versions."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from macro_en_dict import TRANSLATIONS

docs = Path(__file__).resolve().parent.parent / "docs"
pairs = sorted(TRANSLATIONS, key=lambda x: -len(x[0]))

PAGE_MAP = {
    "macro_us.html": "macro_us_en.html",
    "macro_cn.html": "macro_cn_en.html",
    "macro_jp.html": "macro_jp_en.html",
    "macro_eu.html": "macro_eu_en.html",
    "macro_uk.html": "macro_uk_en.html",
    "macro_ru.html": "macro_ru_en.html",
    "macro_in.html": "macro_in_en.html",
    "macro_id.html": "macro_id_en.html",
    "macro_br.html": "macro_br_en.html",
}

# per-page extra fixes (country-specific strings the shared dict misses)
EXTRA = {
    "macro_us_en.html": [],
}

def flex_apply(src: str, pairs) -> str:
    for zh, en in pairs:
        pat = r"\s+".join(re.escape(part) for part in zh.split(" "))
        src = re.sub(pat, en, src, flags=re.S)
    return src

for cn_name, en_name in PAGE_MAP.items():
    src_path = docs / cn_name
    if not src_path.exists():
        print("skip", cn_name)
        continue
    src = src_path.read_text(encoding="utf-8")

    # 1) shared dictionary, whitespace-tolerant
    src = flex_apply(src, pairs)

    # 2) link rewrites: back to EN hub; echarts path
    src = src.replace('href="全球宏观象限.html"', 'href="macro_en.html"')
    src = src.replace('"../../../../05_呈现/echarts.min.js"', '"echarts.min.js"')
    src = src.replace("'../../../../05_呈现/echarts.min.js'", "'echarts.min.js'")

    # 3) strip a second possible position-mapping leftover
    m = re.search(r"<h2 id=\"s5\">[^<]*持仓映射.*?(?=<h2 id=\"s6\">)", src, flags=re.S)
    if m:
        src = src[: m.start()] + src[m.end():]
    src = re.sub(r'<a href="#s5">[^<]*持仓映射[^<]*</a>', "", src)

    # 4) frozen banner + footer (reuse the sync style)
    banner = (
        '<div style="max-width:1180px;margin:0 auto;padding:8px 36px 0;font-family:system-ui,sans-serif;'
        'font-size:12.5px;color:#8b929c">Frozen snapshot — build 2026-12-19. Pipeline refreshes live in '
        'production; public demo ships at a fixed cutoff. Part of <a href="https://github.com/kyk555/etf-market-monitor" '
        'style="color:#fab219">etf-market-monitor</a> · educational · not investment advice. '
        '<a href="' + cn_name + '" style="color:#fab219">中文版</a></div>'
    )
    src = re.sub(r"(<body[^>]*>)", r"\1" + banner, src, count=1)

    (docs / en_name).write_text(src, encoding="utf-8")
    cjk = re.findall(r"[\u4e00-\u9fff]{2,}", src)
    from collections import Counter
    top = Counter(cjk).most_common(6)
    print(f"{cn_name} -> {en_name}: {len(cjk)} CJK runs left | top: {top}")

print("done")
