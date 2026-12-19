# Regime boundary report — when our own strategy met 40 years of index data

> Research note · pre-registered, negative result published as-is. **Rules are withheld**
> (the private package NDX-SIZING-TIERED is described at concept level only). This note
> contains **no parameters, no entry/exit rules, and no signal definitions**. It is a case
> study in honest strategy evaluation — and a boundary map, not a recommendation.

## Background

The author maintains a private tiered position-sizing system for a Nasdaq-100 ETF.
Its exposure machinery has two recovery channels, and — critically — one of them and one
whole defensive route feed on a **structural feature of China-listed QDII ETFs**: the
secondary-market price trades at a measurable **premium/discount to net asset value**
(NAV), driven by quota-constrained cross-border access. That premium series is a real,
observable market state.

Two questions were pre-registered and tested:

1. Does the system's drawdown-compression property survive a **long synthetic拼接
   sample** (ETF since 2013 spliced onto index history before it)? — tested 2026-12-08.
2. Does it survive **40 years of true index data** (1985 → 2026), where no premium
   series exists at all? — tested 2026-12-09 with a pre-registered prediction table
   (P1–P8) written down before the run.

## Results

### Sample 1 — CN-listed QDII ETF, 2013 → 2026 (premium exists)

| metric | strategy | buy-and-hold |
|---|---|---|
| Calmar (across the 2008 crash, spliced sample) | **0.673** | 0.217 |
| statistical significance of drawdown compression | p = 0.0002 | — |

The drawdown-compression property **held**, including across 2008. One honest caveat is
mandatory: a substantial part of the CN-ETF return series reflects **premium expansion**
(≈2.8pp/year in the price-track arm) — a structural feature of the QDII wrapper, not of
the strategy.

### Sample 2 — pure index, 40 years (1985 → 2026, no premium exists)

| arm | ann. return | max drawdown | Calmar | avg exposure |
|---|---|---|---|---|
| full system (11 layers) | +5.34% | −44.5% | 0.101 | 30% |
| volatility-route only | +4.98% | −44.3% | 0.112 | 24% |
| its own constant-exposure control | +5.32% | — | 0.201 | — |
| buy-and-hold | **+12.63%** | −82.9% | 0.152 | 100% |

**The machine does not recognize this world.** Pre-registered predictions: 2 of 7 held.
The failure mechanism was located, not just observed:

- The **recovery side has exactly two doors**: one feeds on the NAV premium, one on a
  volume-ratio + new-high condition. In the index world the premium door is dead for 28
  years and the volume door fires only 8 times — so **after every de-risking, there is no
  path back in**. The system crawls at 23–30% exposure through the entire 1990s bull.
- A defensive branch calibrated on the synthetic splice segment misbehaves when unmasked:
  alone on true index data it fires 1,391 days — a chronic de-risking source.
- Walking-forward check: positive-excess windows are 3 of 20 — precisely the two crash
  windows (1999-2001, 2007-09) plus one flat window. Defense pays in crashes; the rest
  of the time is pure premium.

## What this is

- A **regime-boundary map**: the framework's value proposition is bound to the QDII
  premium structure. Outside that structure it is a slow, losing short. This is a useful,
  honest boundary — and it was found by pre-registration, not by cherry-picking.
- A demonstration of the evaluation discipline this repository stands for: negative
  results archived, mechanisms located, predictions written down before running.

## What this is not

- **Not a performance advertisement.** The private system's results in its native regime
  are not published here.
- **Not a strategy disclosure.** No parameters, thresholds, windows, tier tables or
  signal definitions appear in this note.
- **Not investment advice.** Both samples are hypothetical backtests over public price
  history; neither is a live track record; neither predicts anything.

## Reading list

- [A note on tiered position sizing frameworks](tiered-sizing-note.md) — the concept layer.
- Honest report format demo: [docs/qqq_report.html](https://kyk555.github.io/etf-market-monitor/qqq_report.html)
  — the deliverable shape for client-supplied strategies.
