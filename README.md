# ETF Market Monitor

An **educational, self-contained ETF data pipeline**:
fetch public daily bars → compute descriptive metrics → render a single-file dark HTML panel.

> Every number this pipeline produces is a **description of the past** — price percentile,
> trend position, distance from highs. It is not a prediction, a trading signal, or
> investment advice. See [Disclaimer](#disclaimer).

![QQQ panel sample](output/QQQ_panel.png)

## What it does

```
public bars (yfinance / akshare / local CSV)
        │
        ▼
 etf_monitor.metrics   descriptive stats only:
 │                     price percentile (10y), MA20/MA60 trend position,
 │                     52-week drawdown, realized vol, trailing returns
 ▼
 etf_monitor.panel     one self-contained HTML file — inline SVG + inline CSS,
                       zero external assets, works offline
```

- **Fetch** — `yfinance` for US-listed ETFs, `akshare` for China-listed ETFs; bars cached
  as local CSV so reruns are offline-friendly.
- **Metrics** — deliberately descriptive. No entry/exit rules, no signals, no backtests here.
- **Panel** — the output is a single HTML file you can open, mail, or drop on any static host.

## Quickstart

```bash
pip install pandas numpy

# run on the bundled QQQ sample data (no network needed)
python run.py --demo

# or fetch fresh bars
pip install yfinance          # US ETFs
python run.py --ticker QQQ --source yfinance

pip install akshare           # China-listed ETFs
python run.py --ticker 510300 --source akshare

# or feed your own CSV (date,open,high,low,close,volume)
python run.py --csv path/to/bars.csv --ticker SPY
```

Output lands in `output/<SYMBOL>_panel.html`.

## Repository layout

```
etf_monitor/fetch.py     bars from public sources, CSV cache
etf_monitor/metrics.py   descriptive statistics
etf_monitor/panel.py     single-file dark HTML report
run.py                   CLI entry point
data/sample_qqq.csv      bundled QQQ daily bars (2015 →, public data)
tests/                   pandas-only smoke tests
```

## 设计取舍（中文）

- **只做描述，不做预测**：分位、趋势位置、回撤都是对已发生行情的描述；这个仓库刻意
  不含任何买卖规则、信号或回测——那类内容涉及投资建议边界，教育工具不碰。
- **面板零外链**：单个 HTML 文件内联 SVG 与 CSS，断网可开，方便存档与分发。
- **缓存优先**：拉过的行情落 CSV，重跑不重复请求，对免费数据源友好。
- 报告版式遵循固定的深色六色板，多次运行输出一致。

## Disclaimer

This project is for **education and research only**. It is built from public price data,
does not include any trading strategy, and nothing it outputs constitutes investment
advice or a recommendation to buy or sell any security. Do your own research.

## License

[MIT](LICENSE)
