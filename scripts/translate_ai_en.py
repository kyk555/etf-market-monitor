# -*- coding: utf-8 -*-
"""AI 家族五页 EN 照搬生成管线（v2 脚本感知模式复用）。
从 CN 页全量翻译：正文走 PROSE 精确条目，脚本走标识符映射+字符串翻译，
导航整体替换为 panel EN 导航（toggle 指回 CN 页），node --check 门禁。"""
import io
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from macro_en_dict import TRANSLATIONS
from ai_en_dict import PROSE

DOCS = Path(__file__).resolve().parent.parent / "docs"

PAGE_MAP = {
    "ai_chain.html": "ai_chain_en.html",
    "ai_power.html": "ai_power_en.html",
    "ai_semis.html": "ai_semis_en.html",
    "ai_valuation.html": "ai_valuation_en.html",
    "ai_cashflow.html": "ai_cashflow_en.html",
}
CN_OF = {en: cn for cn, en in PAGE_MAP.items()}

IDENT = [
    ("画1", "draw1"), ("画2", "draw2"), ("画3", "draw3"), ("画4", "draw4"),
    ("画5", "draw5"), ("画6", "draw6"), ("画7", "draw7"), ("画", "draw"),
]
PHRASES = [
    ("十亿美元", "$ bn"),
    ("同比", "YoY"),
    ("最新季", "latest quarter"),
    ("最近四季", "last four quarters"),
    ("最近 8 季", "last 8 quarters"),
    ("最近 20 季", "last 20 quarters"),
    ("毛利率", "gross margin"),
    ("存货天数", "inventory days"),
    ("应收天数", "receivable days"),
    ("存货", "inventory"),
    ("应收", "receivables"),
    ("净利", "net income"),
    ("转化率", "conversion"),
    ("增量", "increment"),
    ("对账", "reconciliation"),
    ("上游", "upstream"),
    ("中游", "midstream"),
    ("下游", "downstream"),
    ("云厂", "cloud vendors"),
    ("半导体", "semiconductors"),
    ("电力", "power"),
    ("数据中心", "data centers"),
    ("剪刀差", "scissors gap"),
    ("融资缺口", "funding gap"),
    ("购电协议", "power purchase agreement"),
    ("独立发电商", "independent power producer"),
    ("滚动", "rolling"),
    ("季度", "quarter"),
    ("口径", "basis"),
    ("明细", "detail"),
]
ALL_PAIRS = sorted(PROSE + list(TRANSLATIONS) + PHRASES, key=lambda x: -len(x[0]))

# 终修补丁：第一轮翻译后残留的杂交句，按当前文本精确回写（最长优先）
PATCH = [
    ("latest quarter FCF 率 -15.1%（TTM +9.1%）；负值 = in-quarter投资超过经营现金流，得靠发债 / 融资租赁 / 吃存量现金（AI现金流页：2026-09 为样本内首次转负）",
     "latest-quarter FCF ratio -15.1% (TTM +9.1%); negative = in-quarter spend exceeded operating cashflow — funded by debt / finance leases / drawing down cash (AI cashflow page: 2026-09 is the first negative in-sample)"),
    ("Midstream · Semiconductors营收（TTM）", "Midstream · semis revenue (TTM)"),
    ("段 1 reconciliation：云 Capex ÷ 半营收", "Stage 1 reconciliation: cloud capex ÷ semis revenue"),
    ("段 2 规模：电营收 ÷ 半营收", "Stage 2 scale: power revenue ÷ semis revenue"),
    ("本页是总览，不做detail计算；所有数字都能回溯到三份数据层（SEC XBRL）与三张detail页。",
     "This page is the overview — no detailed calculations; every number traces back to the three data layers (SEC XBRL) and the three detail pages."),
    ("云Capex YoY", "Cloud capex YoY"),
    ("半Revenue YoY", "Semis rev YoY"),
    ("电Revenue YoY", "Power rev YoY"),
    ("图 1 · 4 家合计营收（柱，$ bn）与YoY（线，%）", "Fig 1 · 4-name combined revenue (bars, $ bn) & YoY (line, %)"),
    ("CEG 缺 2026Q3（四项全缺，该quarterly合计只有 3 家）；TLN 只有 2023-09 起（2022 破产重组、前后不可比）、缺 2026Q1 NI；CEG 2021-2022 早期是分拆 Carve-out basis。",
     "CEG missing 2026Q3 (all four items — only 3 names that quarter); TLN only from 2023-09 (2022 bankruptcy restructuring — not comparable across), missing 2026Q1 NI; CEG early 2021-2022 is carve-out basis."),
    ("<1 的Quarter：2026Q2、2026Q3。", "Sub-1 quarters: 2026Q2 and 2026Q3."),
    ("Quarter值来自 XBRL 累计差分、按「最晚 filed」取数，Company重述会让历史值变；Upstream verified 四quarterly和 vs 财年（0 处不符），但不保证以后不修。",
     "Quarterly values come from XBRL cumulative differencing, taking the latest filing; company restatements rewrite history; upstream verified 76 four-quarter-sum vs fiscal-year pairs (0 mismatches) — no guarantee against future revisions."),
    ("power(小)", "power (small)"),
    ("Company主业实际收回来的现金（卖订阅、卖云、卖货收到的，扣掉付给员工、供应商的）。比「net income润」实在：net income润会扣掉一笔并不花现金的折旧。",
     "Cash the core business actually collects (subscriptions, cloud, retail receipts minus payments to staff and suppliers). More real than net income, which deducts a non-cash depreciation charge."),
    ("：OCF / Capex 是四家集团的合并basis，含广告、电商、软件等非 AI 业务；Capex 也含非 AI 用途（土地、办公楼），不能直接当成 AI 支出。",
     ": OCF / capex are the four groups' consolidated figures including ads, e-commerce and software — non-AI businesses; capex also covers non-AI uses (land, offices) — not directly AI spend."),
    ("单quarterly会有quarterly节性", "single quarters are seasonal"),
    ("：日历 Q4 通常是 OCF / Capex 双高quarterly，别拿单quarterly外推；看last four quarters合计更稳。",
     ": calendar Q4 is usually high on both OCF and capex — don't extrapolate a single quarter; last four quarters summed is steadier."),
    ("高 Capex 的账单在后面", "The capex bill comes later"),
    ("：今天的 Capex 会变成未来 2~4 年的折旧摊销、压低利润率；MicrosoftQuarter D&amp;A 缺失（自定义标签），折旧节奏看不全。",
     ": today's capex becomes 2-4 years of depreciation pressing margins; Microsoft quarterly D&A is missing (custom tag) so the depreciation pace is incomplete."),
    ("缺口持续 → 依赖债市", "A persistent gap → debt markets"),
    ("：Scissors gap继续为负就得发债、加融资租赁或Contraction回购；New finance leases不在 Capex 里，真实资金需求比表内 Capex 更大。",
     ": if the scissors gap stays negative, debt, finance leases or buyback pauses follow; new finance leases bypass the capex line — the real funding need is bigger than book capex."),
    ("YoY有基数陷阱", "YoY has base traps"),
    ("：2025-09 的 OCF YoY +37.6%、Capex YoY +65.3%，抬高了今年同quarterly的基数；单quarterlyYoY容易被基数放大或缩小。",
     ": 2025-09's OCF YoY +37.6% and capex YoY +65.3% inflated this year's base; single-quarter YoY gets amplified or shrunk by bases."),
    ("样本缺口", "Sample gaps"),
    ("：RPO 只有Microsoft / Alphabet有（Amazon 2020-06 停更、Meta 不披露）；租赁新增 Meta 缺——不要拿两家推四家。",
     ": RPO only Microsoft/Alphabet (Amazon stopped 2020-06, Meta does not disclose); new leases missing for Meta — don't extrapolate 4 names from 2."),
    ("柱 = 调整后operating cashflow (OCF)与capital expenditure (capex)；线 = FCF（OCF − Capex）。Quarter值为累计差分的还原，见 说明.md。",
     "Bars = adjusted operating cashflow (OCF) & capital expenditure (capex); line = FCF (OCF − capex). Quarterly values restored from cumulative differencing — see notes.md."),
    ("图 2 · YoYScissors gap：OCF YoY − Capex YoY（百分点）", "Fig 2 · YoY scissors gap: OCF YoY − capex YoY (pp)"),
    ("正值", "Positive"),
    ("经营现金流跑得比资本开支快（自我造血能力改善）", "operating cashflow outpacing capex (self-funding improving)"),
    ("资本开支跑得更快（缺口扩大）。", "capex outpacing it (the gap widening)."),
    ("basis：四家都齐的Quarter才计入（39 个Quarter有完整数据）。", "Basis: only quarters with all four names count (39 complete quarters)."),
    ("latest quarter为 2026-09-30（各Company披露日不同，详见Quarter表「披露日」列）。",
     "Latest quarter is 2026-09-30 (filing dates differ by company — see the disclosure-date column in the quarter table)."),
    ("upstream年度已核对", "upstream verified annually"),
    ("（四quarterly和 vs 财年 0 处不符）。", "(four-quarter-sum vs fiscal-year: 0 mismatches)."),
    ("D&amp;A：MSFT Quarter缺（自定义标签）；GOOGL 仅 2023 起、RPO：MSFT/GOOGL 可用；AMZN 停 2020-06；META 不披露。",
     "D&A: MSFT quarterly missing (custom tag); GOOGL from 2023 only; RPO available for MSFT/GOOGL; AMZN stopped 2020-06; META does not disclose."),
    ("是集团basis，云分部不单独披露", "are group-level figures — the cloud segment is not broken out"),
    ("用途，不能直接当", "uses — not directly "),
    ("本页不含", "not on this page"),
    ("扩产 = 对 AI 需求的表态（正负是the norm，只看Direction）", "expansion = their stance on AI demand (either sign is normal; read direction only)"),
    ("（<1 = 利润压在inventory/receivables）", " (below 1 = profit parked in inventory/receivables)"),
    ("半营收", "semis revenue"),
    ("电营收", "power revenue"),
    ("盯法", "Watch"),
    ("当前读数", "Current read"),
    ("状态", "Status"),
    ("四quarterly和", "four-quarter sums"),
    ("指引", "guidance"),
    ("本页不含", "not on this page"),
    ("未接。", "not wired."),
    ("百分点", "pp"),
    ("缺 2026Q3", "missing 2026Q3"),
    ("与三张", " and the three "),
    ("-detail", " detail"),
    ("图 4 · 存货天数 与 应收天数（天）· 最近 20 季", "Fig 4 · Inventory days & receivable days · last 20 quarters"),
    ("段", "Stage"),
    ("缺", "missing"),
    ("只有", "only "),
    ("图", "Fig"),
    ("年", "-year"),
    ("和", " & "),
    ("前瞻 PE", "Forward PE"),
    ("年度中位前瞻", "annual median forward"),
    ("四大厂合计", "Big-4 combined"),
    ("负值", "negative"),
    ("截至", "as of"),
    ("数据源", "Data source"),
    ("自定义标签", "custom tag"),
    ("Downstream · Power营收（TTM）", "Downstream · Power revenue (TTM)"),
    ("semiconductors营收", "semis revenue"),
    ("power营收", "power revenue"),
    ("cloud vendorsCapex", "cloud capex"),
    ("含非 AI 用途（土地、办公楼），不能直接当成 AI 支出。", "non-AI uses (land, offices) — not directly AI spend."),
    ("度中位", "median "),
    ("与", " & "),
    ("表", "table"),
    ("仅", "only from "),
    ("起", "onward"),
    ("停", "stopped"),
    ("营收", " revenue"),
    ("天", " days"),
    ("不在 XBRL", "absent from XBRL"),
    ("不披露。", "does not disclose."),
    ("可用", "available"),
    ("投入。", "spend."),
]

def flex_apply(src: str, pairs) -> str:
    for zh, en in pairs:
        pat = r"\s+".join(re.escape(part) for part in zh.split(" "))
        src = re.sub(pat, en, src, flags=re.S)
    return src

def translate_script(body: str, leftover):
    for zh, en in IDENT:
        body = body.replace(zh, en)
    t = flex_apply(body, ALL_PAIRS)
    for run in re.findall(r"[\u4e00-\u9fff]{2,}", t):
        leftover.add(run)
    return t

def split_scripts(html: str):
    parts, last = [], 0
    for m in re.finditer(r"<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)</script>", html):
        parts.append(("t", html[last:m.start()]))
        if "ld+json" in m.group(1):
            parts.append(("t", m.group(0)))
        else:
            parts.append(("s", m.group(0)))
        last = m.end()
    parts.append(("t", html[last:]))
    return parts

leftovers = {}
for cn_name, en_name in PAGE_MAP.items():
    src = (DOCS / cn_name).read_text(encoding="utf-8")
    leftover = set()
    # 1) 脚本块：标识符映射 + 字符串翻译
    parts = []
    for kind, seg in split_scripts(src):
        parts.append((kind, translate_script(seg, leftover) if kind == "s" else seg))
    src = "".join(seg for _, seg in parts)
    # 2) 可见文本：PROSE + dict + 短语
    parts = split_scripts(src)
    src = "".join(seg if kind == "s" else flex_apply(seg, ALL_PAIRS) for kind, seg in parts)
    # 3) 链接改写：CN 互链 → EN 版
    src = src.replace('href="ai_power.html"', 'href="ai_power_en.html"')
    src = src.replace('href="ai_semis.html"', 'href="ai_semis_en.html"')
    src = src.replace('href="ai_valuation.html"', 'href="ai_valuation_en.html"')
    src = src.replace('href="ai_cashflow.html"', 'href="ai_cashflow_en.html"')
    src = src.replace('href="ai_chain.html"', 'href="ai_chain_en.html"')
    src = src.replace('href="macro.html"', 'href="macro_en.html"')
    src = src.replace('"../../../../05_呈现/echarts.min.js"', '"echarts.min.js"')
    src = src.replace("'../../../../05_呈现/echarts.min.js'", "'echarts.min.js'")
    # 4) 导航：整体替换为 EN nav，toggle 指回 CN 页
    sys.path.insert(0, str(DOCS.parent))
    from etf_monitor.panel import nav as site_nav
    nav_bar = site_nav(en_name)
    nav_bar = re.sub(r'(<a href=")[^"]*(" style="color:#fab219;border:1px solid)', r"\1" + cn_name + r"\2", nav_bar, count=1)
    if '<nav id="sitenav"' in src:
        src = re.sub(r'<nav id="sitenav".*?</nav>', nav_bar, src, count=1, flags=re.S)
    else:
        src = re.sub(r"(<body[^>]*>)", r"\1" + nav_bar, src, count=1)
    # 5) 语言属性 + 冻结横幅 + 内部路径脱敏
    src = src.replace('lang="zh-CN"', 'lang="en"', 1)
    banner = (
        '<div style="max-width:1180px;margin:0 auto;padding:8px 36px 0;font-family:system-ui,sans-serif;'
        'font-size:12.5px;color:#8b929c">Frozen snapshot — build 2026-12-20. Pipeline refreshes live in '
        'production; this public demo ships at a fixed cutoff. Part of <a href="https://github.com/kyk555/etf-market-monitor" '
        'style="color:#fab219">etf-market-monitor</a> · educational · not investment advice. '
        '<a href="' + cn_name + '" style="color:#fab219">中文版</a></div>'
    )
    src = re.sub(r"(<body[^>]*>)", r"\1" + banner, src, count=1)
    src = re.sub(r"<code>[^<]*[\u4e00-\u9fff][^<]*</code>", "<code>allweather pipeline</code>", src)
    src = re.sub(r"<p>Data files:[\s\S]*?</p>",
                 "<p>Data files: macro dataset CSVs inside the allweather pipeline data directory.</p>", src, count=1)
    # 6) 终修补丁（杂交句精确回写）
    src = flex_apply(src, PATCH)

    (DOCS / en_name).write_text(src, encoding="utf-8")

    # 6) node --check 门禁
    gate = "no-inline-js"
    for attrs, body in re.findall(r"<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)</script>", src):
        if "ld+json" in attrs or len(body.strip()) < 10:
            continue
        js = DOCS.parent / "scripts" / "_gate_tmp.js"
        js.write_text(body, encoding="utf-8")
        p = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True, shell=True)
        gate = "PASS" if p.returncode == 0 else "FAIL: " + (p.stderr or p.stdout).strip().splitlines()[0][:120]
        break
    cjk = re.findall(r"[\u4e00-\u9fff]{2,}", src)
    print("%-20s gate=%-6s CJK runs=%d %s" % (en_name, gate, len(cjk), ("| " + ",".join(sorted(set(cjk))[:10])) if cjk else ""))
    leftovers[en_name] = sorted(leftover)

print("\n--- passthrough leftovers ---")
for en_name, lv in leftovers.items():
    if lv:
        print(en_name, "->", lv[:12])
print("done")
