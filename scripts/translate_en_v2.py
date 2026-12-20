# -*- coding: utf-8 -*-
"""EN 页生成管线 v2：脚本感知翻译。

修复两个线上 bug：
1. 国别详情页 EN 图表全灭 —— 旧管线的「硬清零」把 JS 中文标识符/数据键削成空串（var  = ...、QD['']）；
2. macro_en.html 内容与中文版不对齐 —— 旧版是残缺的重组页。

v2 做法：从 CN 页重新生成；HTML 文本走 dict；<script> 块结构化处理
（QD JSON 键改名 + 值翻译 + 标识符映射，未映射 CJK 直通并上报，不再硬清零）；
node --check 语法门禁。
"""
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from macro_en_dict import TRANSLATIONS

DOCS = Path(__file__).resolve().parent.parent / "docs"

PAGE_MAP = {
    "macro.html": "macro_en.html",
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

# 脚本标识符与数据键映射（长词优先）
IDENT = [
    ("全球宏观象限_状态表", "global_macro_quadrant_status"),
    ("图表库没加载出来（05_呈现/echarts.min.js），这页要留在仓库目录里打开。", "Chart library failed to load (echarts.min.js missing)."),
    ("增长动量", "Growth momentum"),
    ("价格动量", "Price momentum"),
    ("气泡名义", "bubble_nominal"),
    ("气泡PPP", "bubble_ppp"),
    ("气泡", "bubble_"),
    ("泡", "bub"),
    ("最新说明", "latest_note"),
    ("当前口径", "currentBasis"),
    ("扩散", "diffusion"),
    ("画图", "drawChart"),
    ("图们", "charts"),
    ("轨迹", "trail"),
    ("历史", "hist"),
]
KEY_MAP = {
    "气泡名义": "bubble_nominal", "气泡PPP": "bubble_ppp", "扩散": "diffusion",
    "链接": "links", "CSV": "csv", "最新说明": "latest_note",
    "轨迹": "trail", "历史": "hist",
}
# 短语补丁（dict 之外的确定性翻译；JSON 值与可见文本通用）
PHRASES = [
    ("增长动量（← 弱  强 →）", "Growth momentum (weak ← strong →)"),
    ("价格动量（↓ 弱  强 ↑）", "Price momentum (weak ↓ strong ↑)"),
    ("扩张（再通胀/过热）", "Expansion (reflation / overheat)"),
    ("复苏（金发姑娘/复苏）", "Recovery (goldilocks)"),
    ("滞胀压力（滞胀）", "Stagflation pressure"),
    ("收缩（衰退/通缩）", "Contraction (recession / deflation)"),
    ("国家数占比", "Share of economies"),
    ("名义GDP加权", "Nominal GDP weighted"),
    ("PPP加权", "PPP weighted"),
    ("占比（%）", "Share (%)"),
    ("主要触发", "Key triggers"),
    ("数据月份", "Data month"),
    ("经济体", "Economy"),
    ("置信度", "Confidence"),
    ("层级", "Tier"),
    ("PPP权重", "PPP weight"),
    ("名义权重", "nominal weight"),
    ("数据月份", "Data month"),
    ("不构成投资建议", "not investment advice"),
    ("不是交易建议", "not trading advice"),
    ("仅供研究监控", "for research & monitoring only"),
    ("强", "strong"),
    ("弱", "weak"),
    ("十亿", "bln"),
    ("同比", "YoY"),
    ("得分", "score"),
    ("个月", "M"),
    ("增长", "Growth"),
    ("价格", "Price"),
    ("收缩", "Contraction"),
    ("复苏", "Recovery"),
    ("扩张", "Expansion"),
    ("滞胀压力", "Stagflation pressure"),
    ("｜", " | "),
    ("（", " ("),
    ("）", ")"),
    ("，", ", "),
]

# 杂交词修复（dict 半匹配遗留）与高频 UI 标签
UI = [
    ("quarterly调", "quarterly (SA) "),
    ("monthly度", "monthly"),
    ("每monthly", "every month"),
    ("quarterly度", "quarterly"),
    ("不进两Axis score", "excluded from both axis scores"),
    ("两个列都看", "show both columns"),
    ("为各自近十年中位", "0 = own 10-year median"),
    ("近 10 年动量中位", "own 10-year momentum median"),
    ("以上说明", "above 50 indicates"),
    ("低于", "below"),
    ("取反", "inverted"),
    ("越低越strong", "lower is stronger"),
    ("越高越strong", "higher is stronger"),
    ("比一年前同quarterly", "vs the same quarter a year ago"),
    ("比一年前同monthly", "vs the same month a year ago"),
    ("比一年前涨多少", "vs a year ago"),
    ("比一年前多多少", "vs a year ago"),
    ("比一年前", "vs a year ago"),
    ("比去年同期", "vs the same period last year"),
    ("偏离和score", "deviation sum & score"),
    ("偏离是原始差值", "deviation is the raw diff"),
    ("是可比的分位刻度。", "is the comparable percentile scale."),
    ("单位随", "unit follows "),
    ("同轴分项平均", "average of same-axis sub-indicators"),
    ("每个分项先算", "each sub-indicator first computes "),
    ("再换成近 10 年分位", "then converted to a 10-year percentile "),
    ("轴使用", "axis uses "),
    ("口径", "basis"),
    ("下面三国明细只作展示, 不重复计入扩散度。", "the three country rows below are display-only, not double-counted in diffusion."),
    ("国别明细", "Country detail"),
    ("德法意保留", "DE/FR/IT kept"),
    ("该Economy当前没有触发预警。", "No alerts triggered for this economy currently."),
    ("暂无", "none"),
    ("迁移持续", "migration held for"),
    ("已确认换格", "regime change confirmed"),
    ("同向迁移", "moving in the same direction"),
    ("按Quadrant模板的含义", "What the quadrant template implies"),
    ("当前Phase", "Current phase"),
    ("确认Phase", "Confirmed phase"),
    ("数据Confidence", "Data confidence"),
    ("相对占优资产", "Favored assets"),
    ("受压资产", "Pressured assets"),
    ("这是Quadrant模板的机械对应, not trading advice", "this is the quadrant template's mechanical mapping, not trading advice"),
    ("第三层单一信号不单独触发持仓判断。", "third-layer single signals never trigger position decisions on their own."),
    ("按近期动量延长的Direction", "direction extrapolated from recent momentum"),
    ("这不是预测。", "This is not a forecast."),
    ("过去", "Past"),
    ("未来", "Next"),
    ("迁移", "migration"),
    ("高股息红利", "high-dividend"),
    ("周期股", "cyclical stocks"),
    ("现金短债", "cash & short bonds"),
    ("长债", "long bonds"),
    ("成长股", "growth stocks"),
    ("新兴市场", "EM"),
    ("美元", "USD"),
    ("黄金震荡", "gold range-bound"),
    ("商品", "commodities"),
    ("股票", "stocks"),
    ("黄金", "gold"),
    ("能源", "energy"),
    ("现金", "cash"),
    ("预警与", "Alerts & "),
    ("预警", "Alerts"),
    ("政策 / 市场", "Policy / Markets"),
    ("数据Source", "Data sources"),
    ("数据日期", "Data date"),
    ("数据日期", "Data date"),
    ("置信说明", "Confidence note"),
    ("数据缺失不填", "missing data not filled as "),
    ("数据更新日", "Data as of"),
    ("会在状态列标明。", "flagged in the status column."),
    ("数据源与更新脚本同总览页。", "data sources and update scripts same as the overview page."),
    ("生成", "Generated by"),
    ("分项明细", "Sub-indicator detail"),
    ("最新值", "Latest"),
    ("分项", "Sub-indicator"),
    ("均值", "average"),
    ("持平", "flat"),
    ("轴", "Axis"),
    ("德国", "Germany"),
    ("法国", "France"),
    ("意大利", "Italy"),
    ("国家", "Country"),
    ("上限", "upper"),
    ("下限", "lower"),
    ("加息", "hike"),
    ("联邦基金目标利率", "Fed funds target rate"),
    ("目标利率历次变动表", "target-rate change history"),
    ("美联储官网", "Federal Reserve"),
    ("美联储关注的核心", "the Fed's core "),
    ("美联储", "Fed"),
    ("物价指数YoY", "deflator YoY"),
    ("剔除食品和能源的", "ex food & energy "),
    ("剔除能源、食品、酒精和烟草的", "ex energy, food, alcohol & tobacco "),
    ("居民消费品Price比一年前涨多少", "consumer price vs a year ago"),
    ("零售销售额比一年前涨多少", "retail sales vs a year ago"),
    ("工业产出指数比一年前涨多少", "industrial output vs a year ago"),
    ("实体经济从金融体系拿到的钱比一年前多多少", "money the real economy raises from the financial system vs a year ago"),
    ("企业和居民手里的活钱比一年前多多少", "M1 (active money) vs a year ago"),
    ("年初到当monthly全社会用电量比去年同期多多少", "electricity consumption YTD vs the same period last year"),
    ("工业品出厂Price比一年前涨多少", "factory-gate price vs a year ago"),
    ("美元兑人民币中间价", "USD/CNY central parity"),
    ("央行中间价_日频", "PBoC parity daily"),
    ("美元兑日元", "USD/JPY"),
    ("美元兑India卢比", "USD/INR"),
    ("美元兑雷亚尔", "USD/BRL"),
    ("欧元兑美元", "EUR/USD"),
    ("英镑兑美元", "GBP/USD"),
    ("美元指数 DXY", "Dollar index DXY"),
    ("美元指数_DXY_日频", "DXY daily"),
    ("国债名义收益率曲线_日频", "govt nominal yield curve daily"),
    ("国债实际收益率曲线_日频", "govt real yield curve daily"),
    ("中债国债收益率曲线_日频", "ChinaBond yield curve daily"),
    ("供应管理协会制造业问卷", "ISM manufacturing survey"),
    ("国家统计局制造业采购经理指数", "NBS manufacturing PMI"),
    ("实体经济", "real economy"),
    ("除生鲜食品的", "ex fresh food "),
    ("央行常用核心口径", "BoJ's core basis"),
    ("协调消费Price指数YoY", "HICP YoY"),
    ("欧盟委员会经济景气指数", "European Commission ESI"),
    ("基本经济活动产出指数", "output by basic economic activity index"),
    ("工业生产指数", "industrial production index"),
    ("生产指数", "production index"),
    ("官方通胀", "official inflation "),
    ("央行经济活动指数", "central bank activity index"),
    ("工业产出指数YoY", "industrial production YoY"),
    ("工业产出", "industrial output"),
    ("央行口径的monthly度通胀YoY", "central-bank monthly inflation YoY"),
    ("央行关键利率", "key rate"),
    ("央行银行利率", "Bank Rate"),
    ("央行数据库", "Bank of England database"),
    ("存款便利利率", "deposit facility rate"),
    ("欧洲央行存款便利利率", "ECB deposit facility rate"),
    ("20 国口径工业产出", "EA20-basis industrial output"),
    ("16 岁以上", "16+ "),
    ("调Unemployment", "unemployment"),
    ("调YoY", " YoY"),
    ("银行", "bank"),
    ("央行", "central bank"),
    ("贷款市场报价利率", "LPR"),
    ("数据说明", "build manifest"),
    ("名义", "Nominal"),
    ("模板的含义", "what the quadrant template implies"),
    ("模板的机械对应", "mechanical mapping"),
    ("每个点是一", "each dot is one month"),
    ("最多", "at most"),
    ("最近", "latest"),
    ("没有触发", "no triggered"),
    ("不重复计入扩散度。", "not double-counted in diffusion."),
    ("下面三国明细只作展示", "the three country rows below are display-only"),
    ("流动性", "liquidity"),
    ("日元", "JPY"),
    ("年初到当", "YTD to "),
    ("年国债收益率", "-year treasury yield"),
    ("年美债收益率", "-year Treasury yield"),
    ("新订单", "new orders"),
    ("日报价", "quote"),
    ("平均", "average"),
    ("新增岗位的近", "monthly payrolls change over "),
    ("居民消费品", "consumer prices"),
    ("度值放", "values placed at"),
    ("大点是最新", "the largest dot is the latest"),
    ("展示项", "display-only"),
    ("年分位", "-year percentile"),
    ("按近期动量延长的", "extrapolated from recent momentum: "),
    ("价值", "value"),
    ("周期", "cyclical"),
    ("千人", "k"),
    ("政策", "Policy"),
    ("数据", "data"),
    ("指数", "index"),
    ("多多少", " vs a year ago"),
    ("以总体", "headline"),
    ("居民消费品", "consumer prices"),
    ("实际利率", "real yield"),
    ("度通胀", "inflation"),
    ("度工业", "industrial"),
    ("展开", "expanded"),
    ("世界", "World"),
    ("宏观", "Macro"),
    ("观察面板", "observation panel"),
    ("缺失值不填", "missing values not filled as "),
    ("起每", "since every "),
    ("不进两", "excluded from both "),
    ("偏离和", "deviation sum"),
    ("偏离趋势", "deviation trend"),
    ("全球宏观", "Global Macro"),
    ("动量历史", "momentum history"),
    ("3M变化", "3M change"),
    ("变化", "change"),
    ("制造业", "manufacturing"),
    ("代理", "proxy"),
    ("全国", "national"),
    ("信用债", "credit bonds"),
    ("关键利率", "key rate"),
    ("卢比", "rupee"),
    ("来自", "from"),
    ("法意合计。", "FR+IT combined."),
    ("世界银行", "World Bank"),
    ("工业生产", "industrial production"),
    ("全社会用电量", "total electricity consumption"),
    ("工业品出厂", "factory-gate"),
    ("实体经济", "real economy"),
    ("供应管理协会", "ISM survey"),
    ("国家统计局", "NBS"),
    ("协调消费", "harmonised consumer"),
    ("经济景气指数", "economic sentiment index"),
    ("基本经济活动产出指数", "basic economic activity output index"),
    ("生产指数", "production index"),
    ("目标利率", "target rate"),
    ("贷款市场报价利率", "LPR"),
    ("中间价", "central parity"),
    ("剔除", "ex "),
    ("越低越", "the lower, the "),
    ("越高越", "the higher, the "),
    ("扰动", "noise"),
    ("返回全球宏观", "← Back to Global Macro "),
    ("国别详情", "Country detail"),
    ("数据截至", "Data as of"),
    ("处在", "is in"),
    ("较 3 M前", "vs 3M ago: "),
    ("较", "vs "),
    ("前", " ago"),
    ("纳指画像", "QQQ Portrait"),
    ("面板", "Panel"),
    ("诚实报告", "Honest Report"),
    ("家族对比", "Family Compare"),
    ("宏观Quadrant", "Macro Quadrant"),
    ("链", "Chain"),
    ("顶底库", "Tops & Bottoms"),
    ("国际镜像", "international mirrors"),
    ("已接入。", " wired in."),
    ("无解, 按", "no free source, falls back to "),
    ("兜底", "fallback"),
    ("各年取自当年口径的发布值", "each year uses the release-basis value of that year"),
    ("旧期官网已删档", "older releases delisted from the official site"),
    ("快照回填", "Wayback snapshot backfill"),
    ("随最新期滚动修订", "rolling revisions since"),
    ("停更或无", "discontinued or missing "),
    ("故不用。", "so not used."),
    ("但早年值不随最新期修订", "early years are not restated to the latest vintage"),
    ("吃官方修订", "official revisions"),
    ("官方", "official"),
    ("镜像", "mirror"),
    ("qqq_zh.html", "qqq.html"),
    ("compare_zh.html", "compare.html"),
    ("qqq_report_zh.html", "qqq_report.html"),
    ("index_zh.html", "index.html"),
]

def flex_apply(src: str, pairs) -> str:
    for zh, en in sorted(pairs, key=lambda x: -len(x[0])):
        pat = r"\s+".join(re.escape(part) for part in zh.split(" "))
        src = re.sub(pat, en, src, flags=re.S)
    return src

def translate_value(v: str) -> str:
    """JSON 字符串值：dict + 短语补丁（最长优先）→ 直通（残留 CJK 上报，不再删除）"""
    return flex_apply(v, list(TRANSLATIONS) + PHRASES + UI)

def walk_json(o, leftover):
    """递归翻译 JSON：字符串值走 translate_value；对象键走 dict/补丁（不改结构）"""
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            nk = translate_value(k) if re.search(r"[\u4e00-\u9fff]", k) else k
            out[nk] = walk_json(v, leftover)
        return out
    if isinstance(o, list):
        return [walk_json(v, leftover) for v in o]
    if isinstance(o, str) and re.search(r"[\u4e00-\u9fff]", o):
        t = translate_value(o)
        if re.search(r"[\u4e00-\u9fff]", t):
            leftover.add(t)
        return t
    return o

def fix_script(body: str, leftover):
    """内联脚本：QD JSON 结构化重写 + 标识符映射"""
    m = re.search(r"var QD = (\{[\s\S]*?\});", body)
    if m:
        qd = json.loads(m.group(1))
        renamed = {}
        for k, v in qd.items():
            nk = KEY_MAP.get(k, translate_value(k) if re.search(r"[\u4e00-\u9fff]", k) else k)
            renamed[nk] = walk_json(v, leftover)
        body = body.replace(m.group(0), "var QD = " + json.dumps(renamed, ensure_ascii=False) + ";")
    for zh, en in IDENT:
        body = body.replace(zh, en)
    body = body.replace("= '名义';", "= 'nominal';")
    return body

def split_scripts(html: str):
    """切成 [文本段, 脚本段(含完整标签), 文本段, ...]，ld+json 原样保留"""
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
    src_path = DOCS / cn_name
    src = src_path.read_text(encoding="utf-8")
    leftover = set()
    out = []
    for kind, seg in split_scripts(src):
        if kind == "s":
            out.append(fix_script(seg, leftover))
        else:
            out.append(seg)
    src = "".join(out)

    # 1) 可见文本 dict（此时脚本已处理完，dict 只作用在 HTML 文本上）
    parts = split_scripts(src)
    src = "".join(
        seg if kind == "s" else flex_apply(seg, TRANSLATIONS + PHRASES + UI)
        for kind, seg in parts
    )

    # 2) 链接与路径重写
    src = src.replace('href="全球宏观象限.html"', 'href="macro_en.html"')
    for iso in ["us", "cn", "jp", "eu", "uk", "ru", "in", "id", "br"]:
        src = src.replace('href="macro_%s.html"' % iso, 'href="macro_%s_en.html"' % iso)
    src = src.replace('"../../../../05_呈现/echarts.min.js"', '"echarts.min.js"')
    src = src.replace("'../../../../05_呈现/echarts.min.js'", "'echarts.min.js'")
    src = src.replace("05_呈现/echarts.min.js", "echarts.min.js")
    src = src.replace('data-w="名义"', 'data-w="nominal"')

    # 3.5) 内部路径与构建元数据脱敏
    src = re.sub(r"<code>[^<]*[\u4e00-\u9fff][^<]*</code>", "<code>allweather pipeline</code>", src)
    src = re.sub(
        r"<p>Data files:[\s\S]*?</p>",
        "<p>Data files: macro dataset CSVs inside the allweather pipeline data directory · "
        "update script and page script: allweather pipeline.</p>",
        src,
        count=1,
    )

    # 3) 语言属性 + 冻结横幅
    src = src.replace('lang="zh-CN"', 'lang="en"', 1)
    banner = (
        '<div style="max-width:1180px;margin:0 auto;padding:8px 36px 0;font-family:system-ui,sans-serif;'
        'font-size:12.5px;color:#8b929c">Frozen snapshot — build 2026-12-20. Pipeline refreshes live in '
        'production; public demo ships at a fixed cutoff. Part of <a href="https://github.com/kyk555/etf-market-monitor" '
        'style="color:#fab219">etf-market-monitor</a> · educational · not investment advice. '
        '<a href="' + cn_name + '" style="color:#fab219">中文版</a></div>'
    )
    src = re.sub(r"(<body[^>]*>)", r"\1" + banner, src, count=1)

    # 4) 站内组合导航指向中文镜像的对齐（与 v1.1 中文镜像页互链保持一致）
    src = src.replace('href="index.html"', 'href="index.html"')

    (DOCS / en_name).write_text(src, encoding="utf-8")

    # 5) node --check 语法门禁
    scripts = re.findall(r"<script(?![^>]*\bsrc=)([^>]*)>([\s\S]*?)</script>", src)
    gate = "no-inline-js"
    for attrs, body in scripts:
        if "ld+json" in attrs or len(body.strip()) < 10:
            continue
        js = DOCS.parent / "scripts" / "_gate_tmp.js"
        js.write_text(body, encoding="utf-8")
        p = subprocess.run(["node", "--check", str(js)], capture_output=True, text=True, shell=True)
        gate = "PASS" if p.returncode == 0 else "FAIL: " + (p.stderr or p.stdout).strip().splitlines()[0][:120]
        break
    cjk = re.findall(r"[\u4e00-\u9fff]{2,}", src)
    print("%-18s gate=%-6s CJK runs=%d %s" % (en_name, gate, len(cjk), ("| " + ",".join(sorted(set(cjk))[:8])) if cjk else ""))
    leftovers[en_name] = leftover

# 汇报 JSON 里未映射的残留（供 dict 扩充）
print("\n--- passthrough leftovers ---")
for en_name, lv in leftovers.items():
    if lv:
        print(en_name, "->", sorted(lv)[:10])
print("done")
