# ETF Market Monitor

[![ci](https://github.com/kyk555/etf-market-monitor/actions/workflows/ci.yml/badge.svg)](https://github.com/kyk555/etf-market-monitor/actions/workflows/ci.yml)
[![data](https://img.shields.io/badge/data-frozen%20snapshot%20%C2%B7%20live--refresh%20capable-f59e0b)](#scope--freshness)
[![license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**One pipeline, six living pages**: fetch public market data → descriptive statistics →
self-contained dark HTML — including a **55-year Nasdaq portrait** with a mechanical
79-episode tops & bottoms library, an honest buy-and-hold report format, and a
growth × price macro quadrant, and a full AI value-chain reconciliation. The repo ships a **frozen snapshot with live-refresh capability** — the pipeline updates in production; the public demo ships at a fixed cutoff.

**Live demo →** [**kyk555.github.io/etf-market-monitor**](https://kyk555.github.io/etf-market-monitor/)
(portrait · QQQ panel · honest report · comparison · macro quadrant · AI value-chain)

![Nasdaq portrait — log growth, underwater drawdown, extremes](output/hero.png)

> Every number this pipeline produces is a **description of the past** — price percentile,
> trend position, drawdown, historical episodes. It is not a prediction, a trading signal, or
> investment advice. See [Disclaimer](#disclaimer).

## What's inside

### Nasdaq portrait (`docs/index.html`)

- **55 years of growth** on a log axis (Nasdaq Composite, 1971 → today)
- headline extremes with equal weight on both sides: +10.53% CAGR, but also a
  **-77.9% max drawdown** that took 12.3 years to recover
- a full **monthly returns heatmap** (NDX, 1985 → today)
- a **tops & bottoms episode library**: a ±10% mechanical swing rule cuts 79
  historical episodes — depth distribution, ten deepest episodes with confirmation
  lag honestly disclosed, ten largest single-day moves
- a "when these numbers mislead" section: every episode is stamped *after* the fact

### Honest report (`docs/qqq_report.html`)
![Honest report](output/report.png)

The **report format** that client-supplied strategies are delivered in, demonstrated
on a fixed buy-and-hold position: total return, CAGR, volatility, Sharpe, max drawdown,
calendar-year table, monthly heatmap. No strategy logic is included by design.

### Macro quadrant (`docs/macro.html`)

Growth momentum × price momentum for one economy (United States sample, public
official statistics: Census retail sales, BEA core PCE, Fed G.17 industrial production).
Each indicator's marginal change is scored as a trailing 10-year percentile; the
quadrant needs 2 consecutive months to switch. The page shows a 5-year trajectory
through all four regimes — and a "when this page misleads" section.

### AI value-chain hub (`docs/ai_chain.html`)

The **full compiled dataset, frozen snapshot** (data through 2026-09-30): 4 cloud
buyers' capex (2008 →), 10 semiconductor suppliers' revenue and 4 independent power
producers (2020 →) — three stages reconciled on calendar quarters, every row traced
to its XBRL item and filing date. Companies report on different fiscal calendars;
low-coverage quarters are dropped per stage. Fresh updates are part of the delivered
service, not the public page.

### Single-ticker panel & family comparison
QQQ metrics panel (price percentile, MA20/60 trend position, 52-week drawdown,
realized volatility) and a QQQ/NDX/IXIC growth-of-100 comparison with return
correlations.

### Research notes (`research/notes/`)
Concept-level notes on portfolio-construction frameworks — e.g.
[tiered position sizing](research/notes/tiered-sizing-note.md): public literature and
honest-evaluation requirements only; no parameters, no results, no signals.

## Architecture

```
public bars (yfinance / akshare / local CSV)
        │
        ├─ etf_monitor.metrics    price percentile, MA trend position, drawdown, vol
        ├─ etf_monitor.backtest   honest buy-and-hold report format (no strategies)
        ├─ etf_monitor.swings     ±10% mechanical tops & bottoms (reproducible)
        ├─ etf_monitor.extremes   long-run portrait stats (best/worst years, recovery)
        ├─ etf_monitor.compare    alignment, correlation, growth-of-100
        ▼
etf_monitor.panel / pages   self-contained dark HTML — inline SVG + CSS, zero assets
```

## Quickstart

```bash
pip install pandas numpy

# single panel + honest report on the bundled QQQ sample (offline)
python run.py --demo --report

# or fetch fresh bars
pip install yfinance          # US ETFs
python run.py --ticker QQQ --source yfinance --report

pip install akshare           # China-listed ETFs
python run.py --ticker 510300 --source akshare

# rebuild the full demo site into docs/ (GitHub Pages)
python scripts/build_pages.py
```

## Repository layout

```
etf_monitor/fetch.py      bars from public sources, CSV cache
etf_monitor/metrics.py    descriptive statistics
etf_monitor/backtest.py   honest buy-and-hold report (fixed position, no rules)
etf_monitor/swings.py     ±10% mechanical top/bottom detection
etf_monitor/extremes.py   long-run portrait statistics
etf_monitor/compare.py    cross-series alignment, correlation, rebasing
etf_monitor/panel.py      single-ticker dark HTML panel
etf_monitor/pages.py      full-page renderers (report / portrait / comparison / macro / ai-chain)
etf_monitor/macro.py      momentum-deviation quadrant scoring (educational)
scripts/build_pages.py    rebuilds docs/ for GitHub Pages
scripts/update_data.py    live-refresh capability (manual dispatch; demo ships frozen)
data/                     bundled samples: QQQ (1999+), NDX (1985+), IXIC (1971+),
                          ndx_tops_bottoms_1985_2026.csv (79-episode library),
                          sample_macro_us.csv (US official statistics),
                          ai_chain/ (full compiled dataset: 4 hyperscalers 2008+,
                          10 semis + 4 IPPs 2020+, XBRL-traceable)
research/notes/           concept-level research notes (no parameters, no results)
tests/                    pandas-only smoke tests
docs/                     pre-built demo site (GitHub Pages root)
```

## 设计取舍（中文）

- **只做描述，不做预测**：分位、趋势、回撤、历史顶底事件都是对已发生行情的描述；
  仓库刻意不含任何买卖规则、信号或策略回测——策略类回测报告是收费工程交付物，
  以「客户自备策略逻辑、私下交付」的形态存在，不进公开仓库。
- **顶底事件库可复核**：±10% 机械规则 + 确认滞后如实披露（中位 9 个交易日），
  79 段事件完全可由 `swings.py` 复现；页面自带「什么时候这些数字会骗你」一节。
- **面板零外链**：单个 HTML 内联 SVG 与 CSS，断网可开；GitHub Pages 直接托管。
- **诚实报表**：回测报告格式以买入持有演示呈现——负空间（最差年份、最深回撤）与
  亮点同权重展示。

## Disclaimer

This project is for **education and research only**. It is built from public price data,
describes only what has already happened, and implements no trading strategy. Nothing
here constitutes investment advice, a trading signal, or a recommendation to buy or sell
any security. Do your own research.

## License

[MIT](LICENSE)
